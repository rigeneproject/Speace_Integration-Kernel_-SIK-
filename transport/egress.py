"""Runtime egress allowlist for the whole Python process (charter §4.0; SIK-I0 runtime probe).

The static probe shows that `sik/` has no network code. This guard covers everything else running in
the same process, including a stray `requests.get()` or `urllib` call in a script. While a guard is
active:

- name resolution (`socket.getaddrinfo`) is allowed only for hosts of registered, non-revoked
  endpoints, so an unregistered name is never even looked up;
- every `socket.connect`, `socket.sendto` and `socket.sendmsg` (audit events, PEP 578) must go to
  an address that the guard resolved for such a host, and that host must *still* be registered
  and not revoked at that moment (revocation takes effect on the next packet, audit F5);
- `socket.gethostbyname` is allowed only for those hosts, and `socket.gethostbyaddr` is refused
  (audit F4). Anything else raises `EgressDenied` before a packet leaves.

Limits, stated in §4.0: native extensions that open sockets without Python's `socket` module, and
child processes, are outside this guard. They need an OS-level control (container network policy,
firewall rule or proxy) if they are ever used.
"""

from __future__ import annotations

import socket
import sys
import threading
from typing import Any, Dict, List, Optional, Set, Tuple
from urllib.parse import urlsplit

DEFAULT_PORTS = {"https": 443, "http": 80, "mqtts": 8883, "mqtt": 1883, "wss": 443, "ws": 80, "tls": 443, "coaps": 5684}


class EgressDenied(PermissionError):
    """A connection or lookup outside the registered endpoints."""


_active: Optional["EgressGuard"] = None
_lock = threading.Lock()
_hook_installed = False
_real_getaddrinfo = socket.getaddrinfo


def _audit(event: str, args: Tuple[Any, ...]) -> None:
    guard = _active
    if guard is None:
        return
    if event == "socket.connect":
        guard._check_connect(args[1])
    elif event in ("socket.sendto", "socket.sendmsg"):
        if args[1] is not None:  # None: a connected socket, already checked at connect
            guard._check_connect(args[1])
    elif event == "socket.gethostbyname":
        guard._check_name(args[0])
    elif event == "socket.gethostbyaddr":
        guard.contact_log.append({"denied": "reverse-lookup", "ip": str(args[0])})
        raise EgressDenied("SIK-I0: reverse lookups are refused under the egress guard")


def _guarded_getaddrinfo(host, port, *args, **kwargs):
    guard = _active
    if guard is None:
        return _real_getaddrinfo(host, port, *args, **kwargs)
    return guard._resolve(host, port, *args, **kwargs)


class EgressGuard:
    """Context manager. `with EgressGuard(kernel.registry, log): ...` confines the process's egress."""

    def __init__(self, registry, contact_log: Optional[List[Dict[str, Any]]] = None):
        self.registry = registry
        self.contact_log = contact_log if contact_log is not None else []
        self._resolved: Dict[Tuple[str, int], str] = {}  # (ip, port) -> registered host it was resolved for

    # ---------------------------------------------------------------- allowlist from the registry
    def allowed_hosts(self) -> Set[Tuple[str, int]]:
        out = set()
        for n in self.registry.nodes():
            if n.status.value == "revoked":
                continue
            parts = urlsplit(n.endpoint)
            if parts.hostname:
                out.add((parts.hostname.lower(), parts.port or DEFAULT_PORTS.get(parts.scheme, 0)))
        return out

    def _resolve(self, host, port, *args, **kwargs):
        name = (host.decode() if isinstance(host, bytes) else str(host or "")).lower()
        try:
            port_n = int(port) if port is not None else 0
        except (TypeError, ValueError):
            port_n = socket.getservbyname(str(port))
        if (name, port_n) not in self.allowed_hosts():
            self.contact_log.append({"denied": "resolve", "host": name, "port": port_n})
            raise EgressDenied(f"SIK-I0: lookup of {name}:{port_n} refused; not a registered endpoint")
        infos = _real_getaddrinfo(host, port, *args, **kwargs)
        for info in infos:
            self._resolved[(info[4][0], port_n)] = name
        return infos

    def _check_name(self, host: Any) -> None:
        name = (host.decode() if isinstance(host, bytes) else str(host or "")).lower()
        if name not in {h for h, _ in self.allowed_hosts()}:
            self.contact_log.append({"denied": "resolve", "host": name})
            raise EgressDenied(f"SIK-I0: lookup of {name} refused; not a registered endpoint")

    def _check_connect(self, address: Any) -> None:
        if not isinstance(address, tuple) or len(address) < 2:
            raise EgressDenied(f"SIK-I0: non-IP socket connect refused under the egress guard ({address!r})")
        key = (str(address[0]), int(address[1]))
        host = self._resolved.get(key)
        if host is None or (host, key[1]) not in self.allowed_hosts():
            self.contact_log.append({"denied": "connect", "ip": key[0], "port": key[1], "host": host})
            raise EgressDenied(f"SIK-I0: connect to {key[0]}:{key[1]} refused; not resolved from a registered, "
                               "non-revoked endpoint")
        self.contact_log.append({"connect": key[0], "port": key[1], "host": host})

    # ---------------------------------------------------------------- activation
    def __enter__(self) -> "EgressGuard":
        global _active, _hook_installed
        with _lock:
            if _active is not None:
                raise RuntimeError("an egress guard is already active")
            if not _hook_installed:  # audit hooks cannot be removed; it is inert while no guard is active
                sys.addaudithook(_audit)
                _hook_installed = True
            socket.getaddrinfo = _guarded_getaddrinfo
            _active = self
        return self

    def __exit__(self, *exc) -> None:
        global _active
        with _lock:
            _active = None
            socket.getaddrinfo = _real_getaddrinfo
