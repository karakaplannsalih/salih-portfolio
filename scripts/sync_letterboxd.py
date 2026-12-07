
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from html import unescape
from pathlib import Path

USERNAME = "salisch"
RSS_URL = f"https://letterboxd.com/{USERNAME}/rss/"

request = urllib.request.Request(
    RSS_URL,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urllib.request.urlopen(request, timeout=30) as response:
    xml_data = response.read()

root = ET.fromstring(xml_data)
films = []

for item in root.findall(".//item"):
    title = item.findtext("title", default="")
    link = item.findtext("link", default="")
    description = item.findtext("description", default="")
    pub_date = item.findtext("pubDate", default="")

    image = re.search(
        r'<img[^>]+src=["\']([^"\']+)',
        description,
        re.I
    )

    clean_text = re.sub(r"<[^>]+>", " ", description)
    clean_text = unescape(clean_text).strip()

    rating = item.findtext(
        "{https://letterboxd.com}memberRating",
        default=""
    )

    films.append({
        "title": title,
        "link": link,
        "date": pub_date,
        "rating": rating,
        "poster": image.group(1) if image else "",
        "review": clean_text
    })

Path("data").mkdir(exist_ok=True)

Path("data/letterboxd.json").write_text(
    json.dumps(films, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print(f"{len(films)} diary entries synchronized.")
