"""Shared helpers for reading web pages."""
import re

from bs4 import BeautifulSoup

UA = {"User-Agent": "SeekOracle/1.0 (Streamlit)"}
TAGS = ["h1", "h2", "h3", "h4", "p"]


def clean(s):
    """Collapse spaces, keep words as written."""
    s = s.replace("\xa0", " ")
    return re.sub(r"\s+", " ", s).strip()


def bold_texts(el):
    tags = el.find_all(["strong", "b"])
    return [clean(b.get_text(" ")) for b in tags]


def soup_of(html):
    soup = BeautifulSoup(html, "html.parser")
    for bad in soup(["script", "style", "nav",
                     "header", "footer"]):
        bad.decompose()
    return soup


def blocks(html):
    for el in soup_of(html).find_all(TAGS):
        t = clean(el.get_text(" "))
        if t:
            yield el, t