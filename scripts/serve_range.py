"""Range-capable static server for local PMTiles testing.

`python -m http.server` answers 200 with the whole body, so PMTiles (which needs 206 + Content-Range)
never loads locally — while GitHub Pages serves ranges correctly. This makes local match production.

    python3 scripts/serve_range.py 8899
"""

from __future__ import annotations

import os
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


class RangeHandler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_head(self):
        rng = self.headers.get("Range")
        if not rng:
            return super().send_head()
        path = self.translate_path(self.path)
        if not os.path.isfile(path):
            return super().send_head()
        m = re.match(r"bytes=(\d*)-(\d*)$", rng.strip())
        if not m:
            self.send_error(400, "bad range")
            return None
        size = os.path.getsize(path)
        start = int(m.group(1)) if m.group(1) else 0
        end = int(m.group(2)) if m.group(2) else size - 1
        end = min(end, size - 1)
        if start > end:
            self.send_error(416, "range not satisfiable")
            return None
        f = open(path, "rb")
        f.seek(start)
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        self._remaining = end - start + 1
        self._file = f
        return _Limited(f, end - start + 1)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s\n" % (fmt % args))


class _Limited:
    """File wrapper that yields at most N bytes, so copyfile() stops at the range end."""

    def __init__(self, f, n):
        self.f, self.n = f, n

    def read(self, k=-1):
        if self.n <= 0:
            return b""
        if k < 0 or k > self.n:
            k = self.n
        data = self.f.read(k)
        self.n -= len(data)
        return data

    def close(self):
        self.f.close()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8899
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    print(f"serving {os.getcwd()} on http://127.0.0.1:{port} (Range enabled)")
    ThreadingHTTPServer(("127.0.0.1", port), RangeHandler).serve_forever()
