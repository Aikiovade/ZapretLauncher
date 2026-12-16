"""Profile checks against public HTTPS endpoints, without cookies or system proxies."""

from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPSConnection
from statistics import median
import json
import ssl
from functools import lru_cache
import time

TARGETS = (
    ("YouTube", "www.youtube.com", "/generate_204", 204),
    ("Discord", "discord.com", "/api/v10/gateway", 200),
    ("Telegram", "telegram.org", "/", 200),
    ("Google", "www.google.com", "/generate_204", 204),
)


@lru_cache(maxsize=1)
def tls_context():
    return ssl.create_default_context()


def probe(target):
    name, host, path, expected = target
    start = time.monotonic()
    conn = HTTPSConnection(host, timeout=4, context=tls_context())
    try:
        conn.request(
            "GET",
            path,
            headers={"User-Agent": "ZapretLauncher/17.6", "Connection": "close"},
        )
        response = conn.getresponse()
        if response.status != expected:
            return name, f"HTTP {response.status}"
        if name == "Discord":
            gateway = json.loads(response.read(4096))
            if not isinstance(gateway, dict) or not str(gateway.get("url")).startswith(
                "wss://gateway.discord.gg"
            ):
                return name, "Unexpected gateway"
        if name == "Telegram" and b"telegram" not in response.read(8192).lower():
            return name, "Unexpected page"
        return name, max(1, round((time.monotonic() - start) * 1000))
    except Exception as exc:
        return name, type(exc).__name__
    finally:
        conn.close()


def measure():
    tls_context()
    with ThreadPoolExecutor(max_workers=len(TARGETS)) as pool:
        return dict(pool.map(probe, TARGETS))


def rank(result):
    times = [value for value in result.values() if type(value) is int and value > 0]
    return (len(times), -median(times) if times else 0)


def scan(backend, root, names, cancelled, publish, check=measure, settle=0.65):
    """Call only from the command worker. No changes to the saved strategy."""
    import os

    best = None
    top = (0, 0)
    for index, name in enumerate(names, 1):
        if cancelled.is_set():
            break
        publish(index, name, None, best)
        result = {}
        try:
            if not backend.start(root, os.path.join(root, name)):
                result = {"error": "start"}
            elif cancelled.wait(settle):
                break
            else:
                result = check()
                if not backend.health_ok():
                    result = {"error": "exited"}
        except Exception as exc:
            result = {"error": str(exc)[:240] or type(exc).__name__}
        finally:
            backend.stop()
        if cancelled.is_set():
            break
        if rank(result) > top:
            best = name
            top = rank(result)
        publish(index, name, result, best)
    return best
