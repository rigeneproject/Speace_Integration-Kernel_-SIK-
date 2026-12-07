"""Read-only HTTPS client for public catalogues, gated by the SIK registry (SIK-I0, SIK-I9).

Every request first passes `registry.check_url`, redirects are refused unless they stay under
the same registered endpoint, responses are size-capped, and requests to one host are spaced
out. Each contact is appended to `contact_log` so a run can show exactly what it touched.
"""

from __future__ import annotations

import json
import time
import urllib.request
from typing import Any, Callable, Dict, List, Optional
from urllib.parse import urlsplit

USER_AGENT = "SIK-discovery/0.1 (catalogue reader; read-only)"


class _SameEndpointRedirects(urllib.request.HTTPRedirectHandler):
    def __init__(self, check: Callable[[str], Any]):
        self._check = check

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        self._check(newurl)  # raises RegistryError if the redirect leaves the registered endpoint
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class CatalogFetcher:
    def __init__(self, registry, contact_log: Optional[List[Dict[str, Any]]] = None,
                 max_bytes: int = 4_000_000, min_interval_s: float = 2.0, timeout_s: float = 20.0,
                 clock: Callable[[], float] = time.monotonic, sleep: Callable[[float], None] = time.sleep):
        self.registry = registry
        self.contact_log = contact_log if contact_log is not None else []
        self.max_bytes = max_bytes
        self.min_interval_s = min_interval_s
        self.timeout_s = timeout_s
        self._clock, self._sleep = clock, sleep
        self._last: Dict[str, float] = {}

    def __call__(self, url: str) -> Any:
        return self.get_json(url)

    def get_json(self, url: str) -> Any:
        node = self.registry.check_url(url)  # before any socket is opened
        host = urlsplit(url).hostname or ""
        wait = self._last.get(host, -1e9) + self.min_interval_s - self._clock()
        if wait > 0:
            self._sleep(wait)
        self._last[host] = self._clock()
        opener = urllib.request.build_opener(_SameEndpointRedirects(self.registry.check_url))
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        with opener.open(req, timeout=self.timeout_s) as resp:
            body = resp.read(self.max_bytes + 1)
        if len(body) > self.max_bytes:
            raise ValueError(f"response from {host} exceeds {self.max_bytes} bytes")
        self.contact_log.append({"url": url, "node_id": node.node_id, "bytes": len(body)})
        return json.loads(body.decode("utf-8"))
