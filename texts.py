"""Load the public-domain Nag Hammadi texts.

Translations by Mark M. Mattison, committed
to the public domain (gospels.net).
"""
import json
import os
import re

import requests
from bs4 import BeautifulSoup

import mead

SOURCES = [
    {
        "name": "Gospel of Thomas",
        "codex": "NHC II,2",
        "url": "https://www.gospels.net/thomas",
        "kind": "sayings",
    },
    {
        "name": "Gospel of Philip",
        "codex": "NHC II,3",
        "url": "https://www.gospels.net/philip",
        "kind": "pages",
    },
    {
        "name": "Gospel of Truth",
        "codex": "NHC I,3",
        "url": "https://www.gospels.net/truth",
        "kind": "pages",
    },
    {
        "name": "Secret Book of James",
        "codex": "NHC I,2",
        "url": "https://www.gospels.net/james",
        "kind": "pages",
    },
    {
        "name": "Gospel of Mary",
        "codex": "BG 8502,1",
        "url": "https://www.gospels.net/mary",
        "kind": "pages",
    },
    {
        "name": "Gospel of Judas",
        "codex": "Codex Tchacos 3",
        "url": "https://www.gospels.net/judas",
        "kind": "pages",
    },
    {
        "name": "Pistis Sophia",
        "codex": "Askew Codex",
        "url": mead.INDEX,
        "kind": "mead",
    },
]

LOCAL = "data/library.json"
UA = {"User-Agent": "SeekOracle/1.0 (Streamlit)"}
SAYING = re.compile(r"^Saying\s+(\d+)\s*:?\s*")
PAGE = re.compile(r"^\d{1,3}$")
STOPS = ("Notes on Translation", "Copyright", "©")
TAGS = ["h1", "h2", "h3", "h4", "p"]


def clean(s):
    """Collapse spaces, keep words as written."""
    s = s.replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def bold_texts(el):
    tags = el.find_all(["strong", "b"])
    return [clean(b.get_text(" ")) for b in tags]


def is_heading(el, t):
    if el.name in ("h2", "h3", "h4"):
        return True
    bolds = [b for b in bold_texts(el) if b]
    if not bolds or PAGE.match(t):
        return False
    return clean(" ".join(bolds)) == t


def blocks(html):
    soup = BeautifulSoup(html, "html.parser")
    for bad in soup(["script", "style", "nav",
                     "header", "footer"]):
        bad.decompose()
    for el in soup.find_all(TAGS):
        t = clean(el.get_text(" "))
        if t:
            yield el, t


def parse_sayings(html, src):
    """Thomas: 'Saying N: Title' then text."""
    found = {}
    num, title = None, ""
    for el, t in blocks(html):
        if t.startswith(STOPS):
            break
        if t == "Prologue":
            num, title = 0, "Prologue"
            continue
        m = SAYING.match(t)
        if m:
            num = int(m.group(1))
            head = bold_texts(el)
            head = head[0] if head else t
            rest = t[len(head):].strip()
            if not SAYING.match(head):
                head, rest = t, ""
            title = SAYING.sub("", head).strip()
            found.setdefault(num, [title, []])
            if rest:
                found[num][1].append(rest)
            continue
        if num is not None:
            found.setdefault(num, [title, []])
            found[num][1].append(t)
    out = []
    for n in sorted(found):
        title, parts = found[n]
        if not parts:
            continue
        if n == 0:
            ref = f"{src['name']}, Prologue"
        else:
            ref = f"{src['name']}, Saying {n}"
        out.append({
            "text": " ".join(parts),
            "ref": ref,
            "title": title,
            "source": src["name"],
            "saying": n,
        })
    return out


def split_pages(el, page):
    """Pull bold page numbers out of a block."""
    nums = []
    for b in el.find_all(["strong", "b"]):
        bt = clean(b.get_text(" "))
        if PAGE.match(bt):
            nums.append(int(bt))
            b.replace_with(" ")
    t = clean(el.get_text(" "))
    return nums, t


def page_ref(name, a, b):
    if a is None:
        return name
    if b is None or a == b:
        return f"{name}, page {a}"
    return f"{name}, pages {a}-{b}"


def parse_pages(html, src):
    """Philip, Truth, James: bold page numbers."""
    out = []
    page, section = None, ""
    for el, t in blocks(html):
        if t.startswith(STOPS):
            break
        if "Page Number" in t:
            continue
        if is_heading(el, t):
            section = t
            continue
        starts = bool(re.match(r"^\d{1,3}\b", t))
        nums, body = split_pages(el, page)
        if nums:
            first = nums[0] if starts else page
            page = nums[-1]
        else:
            first = page
        if page is None or not body:
            continue
        out.append({
            "text": body,
            "ref": page_ref(src["name"], first, page),
            "title": section,
            "source": src["name"],
            "saying": None,
        })
    return out


def fetch_one(src):
    if src["kind"] == "mead":
        return mead.load()
    r = requests.get(src["url"], headers=UA,
                     timeout=30)
    r.raise_for_status()
    if src["kind"] == "sayings":
        return parse_sayings(r.text, src)
    return parse_pages(r.text, src)


def load_all():
    """Return (passages, report)."""
    if os.path.exists(LOCAL):
        with open(LOCAL, encoding="utf-8") as f:
            data = json.load(f)
        rep = [{"name": "data/library.json",
                "count": len(data), "error": ""}]
        return data, rep
    passages, report = [], []
    for src in SOURCES:
        try:
            got = fetch_one(src)
            err = "" if got else "no passages found"
        except Exception as e:
            got, err = [], str(e)[:120]
        passages.extend(got)
        report.append({"name": src["name"],
                       "count": len(got),
                       "error": err})
    return passages, report