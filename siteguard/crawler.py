from collections import deque
from dataclasses import dataclass
from urllib.parse import urldefrag, urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup

from .models import PageResult
from .safety import UnsafeTarget, normalize_and_validate_url


@dataclass
class CrawlResult:
    pages: list[tuple[PageResult, str, dict, list[str]]]
    blocked_reason: str | None = None


class ScanBlocked(Exception):
    """Raised when the requested target cannot be safely inspected."""


def _looks_like_auth_page(html: str, url: str) -> bool:
    soup = BeautifulSoup(html or "", "html.parser")
    title = soup.title.get_text(" ", strip=True).lower() if soup.title else ""
    auth_terms = ("login", "log in", "sign in", "signin", "authentication", "single sign-on", "sso")
    if any(term in title for term in auth_terms):
        return True
    if soup.select_one('input[type="password"]') is not None:
        return True
    path = urlsplit(url).path.lower().rstrip("/")
    return path.endswith(("/login", "/signin", "/sign-in", "/sso"))


async def crawl(start_url: str, max_pages: int = 8) -> CrawlResult:
    start_url = normalize_and_validate_url(start_url)
    origin_host = (urlsplit(start_url).hostname or "").lower()
    queue, visited, pages = deque([start_url]), set(), []

    async with httpx.AsyncClient(
        follow_redirects=False,
        timeout=httpx.Timeout(8, connect=4),
        limits=httpx.Limits(max_connections=3),
        headers={"User-Agent": "SiteGuardAudit/0.2"},
    ) as client:
        while queue and len(visited) < max_pages:
            url = queue.popleft()
            if url in visited:
                continue
            visited.add(url)

            try:
                current, response = url, None
                for redirect_count in range(5):
                    response = await client.get(current)
                    if not response.is_redirect:
                        break

                    location = response.headers.get("location")
                    if not location:
                        return CrawlResult(
                            pages,
                            "The target returned a redirect without a Location header.",
                        )

                    next_url = urljoin(current, location)
                    next_host = (urlsplit(next_url).hostname or "").lower()
                    if next_host != origin_host:
                        return CrawlResult(
                            pages,
                            "The target redirected to a different host. The external destination was not scanned.",
                        )

                    if redirect_count == 4:
                        return CrawlResult(pages, "The target exceeded the redirect limit.")

                    current = normalize_and_validate_url(next_url)

                if response is None:
                    continue

                if response.status_code in {401, 403}:
                    return CrawlResult(
                        pages,
                        f"The target returned HTTP {response.status_code}; authentication or access permission is required.",
                    )

                content_type = response.headers.get("content-type", "")
                if "html" not in content_type.lower():
                    continue

                body = response.text[:1_000_000]
                if _looks_like_auth_page(body, current):
                    return CrawlResult(
                        pages,
                        "The target returned an authentication or login page instead of the requested website.",
                    )

                soup = BeautifulSoup(body, "html.parser")
                title = soup.title.get_text(" ", strip=True) if soup.title else None
                links = []
                for anchor in soup.find_all("a", href=True):
                    candidate = urldefrag(urljoin(current, anchor["href"]))[0]
                    if (urlsplit(candidate).hostname or "").lower() == origin_host:
                        try:
                            links.append(normalize_and_validate_url(candidate))
                        except UnsafeTarget:
                            continue

                pages.append(
                    (
                        PageResult(
                            url=current,
                            status_code=response.status_code,
                            content_type=content_type,
                            title=title,
                            links_found=len(links),
                        ),
                        body,
                        dict(response.headers),
                        links,
                    )
                )

                for link in links:
                    if (
                        link not in visited
                        and link not in queue
                        and len(visited) + len(queue) < max_pages * 3
                    ):
                        queue.append(link)

            except (httpx.HTTPError, UnsafeTarget, UnicodeError):
                continue

    return CrawlResult(pages)
