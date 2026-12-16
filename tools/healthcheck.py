#!/usr/bin/env python3
"""Перевіряє /health і повертає код завершення для скриптів і CI."""

import argparse
import sys
from urllib.parse import urlsplit
from urllib.request import urlopen

TIMEOUT_SECONDS = 3


def main() -> int:
    parser = argparse.ArgumentParser(description="Перевірка доступності «Афіші подій»")
    parser.add_argument("url", help="Базова адреса HTTP(S) сервісу")
    base = parser.parse_args().url.rstrip("/")
    parsed = urlsplit(base)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        parser.error("потрібна базова HTTP(S)-адреса сервісу")

    try:
        with urlopen(f"{base}/health", timeout=TIMEOUT_SECONDS) as response:
            if response.status == 200:
                return 0
            print(f"/health повернув HTTP {response.status}", file=sys.stderr)
    except OSError as error:
        print(f"Перевірка /health не пройшла: {error}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
