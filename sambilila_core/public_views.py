import html
import re
import urllib.request
import xml.etree.ElementTree as ET

from django.core.cache import cache
from django.http import JsonResponse
from django.views.decorators.http import require_GET


NEWS_FEEDS = (
    ("BBC News · Africa", "https://feeds.bbci.co.uk/news/world/africa/rss.xml"),
    ("BBC News · World", "https://feeds.bbci.co.uk/news/rss.xml?edition=int"),
)


def _clean_text(value):
    return re.sub(r"\s+", " ", html.unescape(value or "")).strip()


@require_GET
def public_news(request):
    cache_key = "sambilila_public_news_v1"
    cached = cache.get(cache_key)
    if cached is not None:
        return JsonResponse({"items": cached, "cached": True})

    items = []
    for source, feed_url in NEWS_FEEDS:
        try:
            request_obj = urllib.request.Request(
                feed_url,
                headers={"User-Agent": "Sambilila-Academy/1.0 public news reader"},
            )
            with urllib.request.urlopen(request_obj, timeout=4) as response:
                root = ET.fromstring(response.read(250_000))
            for entry in root.findall(".//item")[:8]:
                title = _clean_text(entry.findtext("title"))
                link = _clean_text(entry.findtext("link"))
                published = _clean_text(entry.findtext("pubDate"))
                if title and link:
                    items.append({"title": title, "link": link, "source": source, "published": published})
            if items:
                break
        except (OSError, ET.ParseError, ValueError):
            continue

    if not items:
        items = [
            {
                "title": "Visit the BBC Africa desk for the latest regional headlines.",
                "link": "https://www.bbc.com/news/world/africa",
                "source": "BBC News",
                "published": "",
            }
        ]

    cache.set(cache_key, items[:10], 900)
    return JsonResponse({"items": items[:10], "cached": False})
