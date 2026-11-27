"""Pistis Sophia, tr. G. R. S. Mead (1921).

Public domain. Copy from sacred-texts.com.
"""
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

import requests

from common import UA, blocks, clean, soup_of

INDEX = "https://sacred-texts.com/chr/ps/index.htm"
NAME = "Pistis Sophia"
CHAP = re.compile(r"^Chapter\s+(\d+)$")
BAR = re.compile(r"\|\s*\d+\s*\.?")
SKIP = ("sacred-texts", "Next:", "Previous:")


def get(url):
    r = requests.get(url, headers=UA, timeout=30)
    r.raise_for_status()
    return r.text


def chapter_links(html):
    seen = {}
    for a in soup_of(html).find_all("a", href=True):
        m = CHAP.match(clean(a.get_text(" ")))
        if m:
            n = int(m.group(1))
            url = urljoin(INDEX, a["href"])
            seen.setdefault(n, url)
    return sorted(seen.items())


def parse_chapter(html, n):
    out = []
    head = re.compile(rf"^{n}\s*\.")
    for _, t in blocks(html):
        t = clean(BAR.sub(" ", t))
        if len(t) < 40:
            continue
        if any(s in t for s in SKIP):
            continue
        if head.match(t) and len(t) < 200:
            continue
        out.append({
            "text": t,
            "ref": f"{NAME}, Chapter {n}",
            "title": "",
            "source": NAME,
            "saying": None,
        })
    return out


def one(item):
    n, url = item
    try:
        return parse_chapter(get(url), n)
    except Exception:
        return []


def load():
    links = chapter_links(get(INDEX))
    with ThreadPoolExecutor(max_workers=4) as ex:
        parts = list(ex.map(one, links))
    return [p for part in parts for p in part]