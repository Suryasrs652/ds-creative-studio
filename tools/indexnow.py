"""Tell Bing (and other IndexNow engines) that pages changed. Run after each push:  python tools/indexnow.py
Uses the key file <key>.txt that build.py writes at the site root, and the URLs in sitemap.xml."""
import json, re, urllib.request
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
B = json.loads((ROOT / "data/site.json").read_text(encoding="utf-8"))["business"]
URL, KEY = B["url"].rstrip("/"), B["indexnowKey"]
urls = re.findall(r"<loc>(.*?)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))
urls = [u for u in urls if u.startswith(URL + "/")]
body = {"host": urlparse(URL).netloc, "key": KEY, "keyLocation": f"{URL}/{KEY}.txt", "urlList": urls}
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(body).encode(),
                             headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
with urllib.request.urlopen(req, timeout=30) as r:
    print(f"IndexNow: HTTP {r.status} for {len(urls)} URLs")
