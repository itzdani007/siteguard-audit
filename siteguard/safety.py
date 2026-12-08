import ipaddress
import socket
from urllib.parse import urlsplit, urlunsplit

class UnsafeTarget(ValueError):
    pass

def normalize_and_validate_url(raw_url: str) -> str:
    try:
        p = urlsplit(raw_url.strip())
        if p.scheme.lower() not in {"http", "https"} or not p.hostname:
            raise UnsafeTarget("Only valid HTTP(S) URLs are allowed.")
        if p.username or p.password:
            raise UnsafeTarget("Credentials embedded in URLs are forbidden.")
        if p.port not in (None, 80, 443):
            raise UnsafeTarget("Non-standard ports are disabled.")
        host = p.hostname.rstrip(".").lower()
        if host == "localhost" or host.endswith((".localhost", ".local")):
            raise UnsafeTarget("Local hostnames are forbidden.")
        try:
            ips = {ipaddress.ip_address(host)}
        except ValueError:
            ips = {ipaddress.ip_address(x[4][0]) for x in socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)}
        if not ips or any(not ip.is_global for ip in ips):
            raise UnsafeTarget("Target resolves to a non-public IP address.")
        return urlunsplit((p.scheme.lower(), host, p.path or "/", p.query, ""))
    except (ValueError, socket.gaierror) as e:
        if isinstance(e, UnsafeTarget):
            raise
        raise UnsafeTarget(f"Invalid or unresolvable target: {e}") from e
