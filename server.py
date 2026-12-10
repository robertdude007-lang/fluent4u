from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs, urlencode
from urllib.request import Request, urlopen
from functools import lru_cache
import json
import re
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

@lru_cache(maxsize=128)
def captions(v):
    key = os.environ.get("SUPADATA_API_KEY")
    if not key:
        raise ValueError("SUPADATA_API_KEY not configured")

    params = urlencode({
        "url": "https://www.youtube.com/watch?v=" + v,
        "lang": "en",
        "mode": "native"
    })

    req = Request(
        "https://api.supadata.ai/v1/transcript?" + params,
        headers={"x-api-key": key}
    )

    with urlopen(req, timeout=45) as response:
        data = json.load(response)

    if not isinstance(data.get("content"), list):
        raise ValueError("No timed captions available")

    return [
        {
            "start": a["offset"] / 1000,
            "end": (a["offset"] + a["duration"]) / 1000,
            "en": a["text"],
            "th": ""
        }
        for a in data["content"]
    ]

class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)

        if u.path != "/api/captions":
            return super().do_GET()

        try:
            v = parse_qs(u.query).get("id", [""])[0]

            if not re.fullmatch(r"[\w-]{11}", v):
                raise ValueError("Invalid video ID")

            result = {"items": captions(v)}
            code = 200

        except Exception as e:
            result = {"error": str(e)}
            code = 502

        self.send_response(code)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.end_headers()
        self.wfile.write(
            json.dumps(result, ensure_ascii=False).encode()
        )

ThreadingHTTPServer(
    ("0.0.0.0", int(os.environ.get("PORT", "8765"))),
    Handler
).serve_forever()
