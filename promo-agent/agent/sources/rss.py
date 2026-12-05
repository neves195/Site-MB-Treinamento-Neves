"""Fonte genérica de RSS (comunidades de promoção). O preço é extraído do título."""
import re
import xml.etree.ElementTree as ET

import requests

from ..models import Offer

PRICE = re.compile(r"R\$\s?([\d\.]+,\d{2})")


def parse(xml_text: str, category_of):
    root = ET.fromstring(xml_text)
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        m = PRICE.search(title)
        cat = category_of(title)
        if m and cat:
            price = float(m.group(1).replace(".", "").replace(",", "."))
            yield Offer(source="Feed", title=title, price=price, url=item.findtext("link") or "", category=cat)


def fetch(feeds: list[str], category_of):
    for url in feeds:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        r.raise_for_status()
        yield from parse(r.text, category_of)
