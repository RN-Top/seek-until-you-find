# Seek Until You Find

A sister app to the
[Narrow Road Oracle](https://narrow.streamlit.app),
built on the Nag Hammadi texts.

> Theme: Gospel of Thomas, Sayings 2 and 94,
> on seeking until you find, and knocking.

## The three gates

1. **Ask** – type your question.
2. **Seek** – say what you are truly looking
   for. TF-IDF search finds the 5 closest
   passages.
3. **Knock** – a reading opens. It uses only
   those passages, quotes them word for word
   with references, and never predicts the
   future or claims divine authority.

Under the reading: **Save reading**, a quote
check, and an optional **Go deeper** switch.

## Texts and license

English translations by **Mark M. Mattison**,
committed to the public domain:
"may be freely copied and used, changed or
unchanged, for any purpose."
Source: <https://www.gospels.net>

| Text | Codex | Reference style |
|---|---|---|
| Gospel of Thomas | NHC II,2 | Saying number |
| Gospel of Philip | NHC II,3 | Codex page |
| Gospel of Truth | NHC I,3 | Codex page |
| Secret Book of James | NHC I,2 | Codex page |

Coptic links point to Coptic Scriptorium
(Gospel of Thomas, CC-BY 4.0).

## Files

- `app.py` – the page and the three gates
- `texts.py` – loads and splits the texts
- `search.py` – TF-IDF search
- `oracle.py` – the API call and quote check
- `helpers.py` – save file and Go deeper

## Setup

In Streamlit Cloud, open **Settings →
Secrets** and add:

```toml
ANTHROPIC_API_KEY = "your-key"
```

Optional, to change the model:

```toml
ANTHROPIC_MODEL = "claude-sonnet-5-5"
```

The key is never stored in the code.

## Library snapshot (optional)

The app reads the texts from gospels.net and
keeps them for a week. To freeze a copy, tap
**Download library (JSON)** in the sidebar and
upload it to the repo as `data/library.json`.
The app then uses that file instead.
