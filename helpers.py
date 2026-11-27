"""Small helpers: saving and Go deeper."""
from datetime import datetime

COPTIC_THOMAS = (
    "https://data.copticscriptorium.org/"
    "urn:cts:copticLit:nh.thomas.NHAM02:0-114"
    "/analytic/html"
)
DICT = "https://coptic-dictionary.org/"

CREDIT = (
    "Translations by Mark M. Mattison, "
    "public domain (gospels.net). "
    "Pistis Sophia tr. George Horner, "
    "1924, public domain (Project Gutenberg)."
)


def save_text(question, seeking, passages,
              reading):
    when = datetime.now().strftime(
        "%Y-%m-%d %H:%M")
    out = ["# Seek Until You Find",
           f"_{when}_", "",
           f"**Ask:** {question}",
           f"**Seek:** {seeking}", "",
           "## Reading", reading, "",
           "## Passages"]
    for p in passages:
        out.append(f"**{p['ref']}**")
        out.append(p["text"])
        out.append("")
    out.append(CREDIT)
    return "\n".join(out)


def deeper_note(passages):
    """Markdown for the Go deeper panel."""
    has_thomas = any(
        p["source"] == "Gospel of Thomas"
        for p in passages)
    lines = []
    if has_thomas:
        lines += [
            "**Coptic, Gospel of Thomas:** "
            "Coptic Scriptorium has the "
            "Coptic text word by word, with "
            "parts of speech (CC-BY 4.0). "
            f"[Open it]({COPTIC_THOMAS}).",
            "",
        ]
    lines += [
        "Look up any Coptic word in the "
        f"[Coptic Dictionary Online]({DICT}).",
        "",
        "_A built-in word-by-word view is "
        "not ready yet. No checked, openly "
        "licensed word data was found for "
        "the other texts yet._",
    ]
    return "\n".join(lines)