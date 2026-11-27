"""Pistis Sophia, tr. George Horner (1924).

Literal translation from the Coptic, public
domain. Plain text from Project Gutenberg
(eBook #76266). File kept as mead.py so
texts.py does not need to change.
Upload pg76266.txt to the repo so the app
does not have to download it.
"""
import os
import re

import requests

from common import UA, clean

NAME = "Pistis Sophia"
LOCAL = "pg76266.txt"
INDEX = "https://www.gutenberg.org/ebooks/76266"
URLS = [
    "https://www.gutenberg.org/cache/epub/"
    "76266/pg76266.txt",
    "https://www.gutenberg.org/ebooks/"
    "76266.txt.utf-8",
]
MARK = re.compile(r"\[(\d{1,3})\s*\^?\s*([ab])\]")
DOC = re.compile(
    r"THE (FIRST|SECOND|THIRD|FOURTH|FIFTH)"
    r" DOCUMENT")
ENDS = ("INDEX OF PSALMS", "GENERAL INDEX",
        "*** END OF THE PROJECT")


def get_text():
    """Use the copy in the repo if it is there."""
    if os.path.exists(LOCAL):
        with open(LOCAL, encoding="utf-8") as f:
            return f.read()
    last = None
    for url in URLS:
        try:
            r = requests.get(url, headers=UA,
                             timeout=60)
            r.raise_for_status()
            r.encoding = "utf-8"
            return r.text
        except Exception as e:
            last = e
    raise last


def body(text):
    """Cut out just Horner's translation."""
    first = None
    for m in MARK.finditer(text):
        if m.group(1) == "1":
            first = m
            break
    if first is None:
        return ""
    start = text.rfind("THE FIRST DOCUMENT",
                       0, first.start())
    if start < 0:
        start = first.start()
    end = len(text)
    for e in ENDS:
        i = text.find(e, start)
        if 0 <= i < end:
            end = i
    return text[start:end]


def make(chunk, page, doc):
    t = clean(DOC.sub(" ", chunk))
    if len(t) < 20:
        return None
    return {
        "text": t,
        "ref": f"{NAME}, MS page {page}",
        "title": doc,
        "source": NAME,
        "saying": None,
    }


def parse(text):
    """One passage per manuscript page."""
    out = []
    page, doc, pos = "1a", "The First Document", 0
    part = body(text)
    for m in MARK.finditer(part):
        chunk = part[pos:m.start()]
        d = DOC.search(chunk)
        p = make(chunk, page, doc)
        if p:
            out.append(p)
        if d:
            doc = d.group(0).title()
        page = m.group(1) + m.group(2)
        pos = m.end()
    p = make(part[pos:], page, doc)
    if p:
        out.append(p)
    return out


def load():
    return parse(get_text())