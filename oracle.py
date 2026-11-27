"""Write the reading with the Anthropic API."""
import re

import anthropic

MODEL = "claude-sonnet-5-5"

SYSTEM = """You write a reflective reading.
Use ONLY the numbered passages you are given.
Rules:
1. Quote passages word for word. Never
   reword, shorten or add words inside a quote.
2. Put each quote on its own line that starts
   with "> ". On the next line write
   "— " and the passage's exact reference.
3. You may quote part of a passage, but the
   part must be copied exactly.
4. Never invent text, sayings or references.
5. Never predict the future.
6. Never claim divine or spiritual authority.
   Speak as a reader of old texts, not a seer.
7. If the passages do not speak to the
   question, say so plainly.
8. Keep it under 350 words."""


def build_prompt(question, seeking, passages):
    lines = [f"Question: {question}",
             f"What I seek: {seeking}",
             "", "Passages:"]
    for i, p in enumerate(passages, 1):
        lines.append(f"[{i}] {p['ref']}")
        lines.append(p["text"])
        lines.append("")
    lines.append("Write the reading now.")
    return "\n".join(lines)


def reading(key, question, seeking, passages,
            model=MODEL):
    client = anthropic.Anthropic(api_key=key)
    msg = client.messages.create(
        model=model,
        max_tokens=1200,
        system=SYSTEM,
        messages=[{
            "role": "user",
            "content": build_prompt(
                question, seeking, passages),
        }],
    )
    parts = [b.text for b in msg.content
             if b.type == "text"]
    return "\n".join(parts).strip()


QUOTES = "\"'“”‘’«»"


def norm(s):
    s = s.lower()
    for ch in QUOTES:
        s = s.replace(ch, "")
    return re.sub(r"\s+", " ", s).strip()


def check_quotes(text, passages):
    """List quote lines not found word for word."""
    pool = [norm(p["text"]) for p in passages]
    bad = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith(">"):
            continue
        q = line.lstrip("> ").strip()
        if q.startswith(("—", "-")):
            continue
        pieces = re.split(r"\.\.\.|…", q)
        for piece in pieces:
            piece = norm(piece).strip(" .,;:")
            if len(piece) < 4:
                continue
            if not any(piece in p for p in pool):
                bad.append(q)
                break
    return bad
