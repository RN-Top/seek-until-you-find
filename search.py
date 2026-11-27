"""TF-IDF search over the passages."""
import re

from sklearn.feature_extraction.text import (
    ENGLISH_STOP_WORDS,
    TfidfVectorizer,
)
from sklearn.metrics.pairwise import linear_kernel

ENDINGS = ("ing", "ed", "es", "s")
MIN_WORDS = 8


def stem(w):
    """Trim common endings: seeks -> seek."""
    for e in ENDINGS:
        if w.endswith(e) and len(w) - len(e) >= 3:
            return w[: -len(e)]
    return w


def words(text):
    toks = re.findall(r"[a-z']+", text.lower())
    toks = [t.strip("'") for t in toks]
    return [stem(t) for t in toks
            if t and t not in ENGLISH_STOP_WORDS]


def build(texts):
    """Tiny passages (like a book's closing
    title) are left blank so search skips
    them."""
    texts = [t if len(t.split()) >= MIN_WORDS
             else "" for t in texts]
    vec = TfidfVectorizer(
        tokenizer=words,
        lowercase=False,
        token_pattern=None,
        ngram_range=(1, 2),
        sublinear_tf=True,
    )
    matrix = vec.fit_transform(texts)
    return vec, matrix


def top(vec, matrix, query, k=5):
    """Return [(index, score)] best first."""
    q = vec.transform([query])
    scores = linear_kernel(q, matrix).ravel()
    order = scores.argsort()[::-1][:k]
    return [
        (int(i), float(scores[i]))
        for i in order
        if scores[i] > 0
    ]