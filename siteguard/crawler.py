from collections import deque
from urllib.parse import urljoin, urlsplit, urldefrag
import httpx
from bs4 import BeautifulSoup
from .models import PageResult
from .safety import normalize_and_validate_url, UnsafeTarget

async def crawl(start_url: str, max_pages: int = 8):
    start_url = normalize_and_validate_url(start_url)
    origin = urlsplit(start_url).netloc
    queue, visited, pages = deque([start_url]), set(), []
    async with httpx.AsyncClient(follow_redirects=False, timeout=httpx.Timeout(8, connect=4), limits=httpx.Limits(max_connections=3), headers={"User-Agent":"SiteGuardAudit/0.1"}) as client:
        while queue and len(visited) < max_pages:
            url = queue.popleft()
            if url in visited: continue
            visited.add(url)
            try:
                current, response = url, None
                for _ in range(4):
                    normalize_and_validate_url(current)
                    response = await client.get(current)
                    if not response.is_redirect: break
                    loc = response.headers.get("location")
                    if not loc: break
                    current = urljoin(current, loc)
                if response is None: continue
                ctype = response.headers.get("content-type", "")
                body = response.text[:1_000_000] if "html" in ctype.lower() else ""
                soup = BeautifulSoup(body, "html.parser")
                title = soup.title.get_text(" ", strip=True) if soup.title else None
                links = []
                for a in soup.find_all("a", href=True):
                    candidate = urldefrag(urljoin(current, a["href"]))[0]
                    if urlsplit(candidate).netloc == origin:
                        try: links.append(normalize_and_validate_url(candidate))
                        except UnsafeTarget: pass
                pages.append((PageResult(url=current, status_code=response.status_code, content_type=ctype, title=title, links_found=len(links)), body, dict(response.headers), links))
                for link in links:
                    if link not in visited and link not in queue and len(visited)+len(queue) < max_pages*3: queue.append(link)
            except (httpx.HTTPError, UnsafeTarget, UnicodeError):
                continue
    return pages
