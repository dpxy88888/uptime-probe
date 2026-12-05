#!/usr/bin/env python3
"""uptime-probe: check a list of URLs for reachability, status and latency.

Zero dependencies — Python 3 standard library only.

Usage:
    python3 uptime_probe.py urls.txt
    python3 uptime_probe.py --timeout 5 --json urls.txt
    cat urls.txt | python3 uptime_probe.py -
"""
import argparse
import json
import sys
import time
import urllib.request
import urllib.error

USER_AGENT = "uptime-probe/1.1 (+https://github.com/dpxy88888/uptime-probe)"


def check(url: str, timeout: float) -> dict:
    started = time.perf_counter()
    result = {"url": url, "ok": False, "status": None, "ms": None, "final_url": None, "error": None}
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            result["status"] = resp.status
            result["final_url"] = resp.geturl()
            result["ok"] = 200 <= resp.status < 400
            resp.read(1024)
    except urllib.error.HTTPError as e:
        result["status"] = e.code
        result["final_url"] = e.geturl()
        result["ok"] = 200 <= e.code < 400
    except Exception as e:  # DNS, TLS, timeout, refused...
        result["error"] = f"{type(e).__name__}: {e}"
    result["ms"] = round((time.perf_counter() - started) * 1000)
    return result


def load_urls(source: str):
    lines = sys.stdin.read().splitlines() if source == "-" else open(source, encoding="utf-8").read().splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]


def main() -> int:
    ap = argparse.ArgumentParser(description="Check URLs for reachability, status and latency.")
    ap.add_argument("file", help="Text file with one URL per line, or - for stdin")
    ap.add_argument("--timeout", type=float, default=10.0, help="Per-request timeout in seconds (default 10)")
    ap.add_argument("--json", action="store_true", help="Print results as JSON")
    args = ap.parse_args()

    urls = load_urls(args.file)
    if not urls:
        print("No URLs found.", file=sys.stderr)
        return 2

    results = [check(u if "://" in u else "https://" + u, args.timeout) for u in urls]

    if args.json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        for r in results:
            mark = "OK  " if r["ok"] else "FAIL"
            status = r["status"] if r["status"] is not None else "---"
            extra = r["error"] or (f"-> {r['final_url']}" if r["final_url"] and r["final_url"] != r["url"] else "")
            print(f"[{mark}] {status} {r['ms']:>6} ms  {r['url']}  {extra}".rstrip())
        ok = sum(1 for r in results if r["ok"])
        print(f"\n{ok}/{len(results)} reachable")
    return 0 if all(r["ok"] for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
