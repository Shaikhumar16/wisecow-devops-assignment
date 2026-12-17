#!/usr/bin/env python3
"""Check whether an HTTP/HTTPS application returns HTTP 200."""

import argparse
import urllib.error
import urllib.request
from datetime import datetime

def check(url, timeout):
    request = urllib.request.Request(url, headers={"User-Agent": "WisecowHealthCheck/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status == 200, response.status, "HTTP response received"
    except urllib.error.HTTPError as exc:
        return False, exc.code, f"HTTP error: {exc.reason}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, None, str(exc)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url", help="URL, e.g. http://localhost:4499")
    parser.add_argument("--timeout", type=float, default=5)
    parser.add_argument("--log", default="application_health.log")
    args = parser.parse_args()

    up, status, detail = check(args.url, args.timeout)
    state = "UP" if up else "DOWN"
    status_text = f"HTTP {status}" if status is not None else "No HTTP response"
    line = f"{datetime.now().astimezone().isoformat(timespec='seconds')} | {args.url} | {state} | {status_text} | {detail}"
    print(line)
    with open(args.log, "a", encoding="utf-8") as log:
        log.write(line + "\n")
    raise SystemExit(0 if up else 1)

if __name__ == "__main__":
    main()
