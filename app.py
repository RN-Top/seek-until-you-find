"""Seek Until You Find - a Nag Hammadi oracle.

Sister app to the Narrow Road Oracle.
"""
import json

import streamlit as st

import helpers
import oracle
import search
import texts

st.set_page_config(
    page_title="Seek Until You Find",
    page_icon="🗝️",
)


@st.cache_data(ttl=7 * 24 * 3600,
               show_spinner="Opening the library…")
def get_library():
    return texts.load_all()


@st.cache_resource(show_spinner=False)
def get_index(all_text):
    return search.build(list(all_text))


def find(passages, ref):
    for p in passages:
        if p["ref"] == ref:
            return p
    return None


def secret(name, default):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


def status(ok, msg):
    color = "green" if ok else "red"
    dot = "🟢" if ok else "🔴"
    st.markdown(f"{dot} :{color}[{msg}]")


passages, report = get_library()
ss = st.session_state
ss.setdefault("found", [])
ss.setdefault("reading", "")
ss.setdefault("api", None)

# ---- Header ----
st.title("Seek Until You Find")
st.caption("An oracle of the Nag Hammadi texts")

for ref in ("Gospel of Thomas, Saying 2",
            "Gospel of Thomas, Saying 94"):
    p = find(passages, ref)
    if p:
        st.markdown(f"> {p['text']}  \n"
                    f"> — *{p['ref']}*")

if not passages:
    status(False, "The library could not load.")
    st.stop()

# ---- Gate 1: Ask ----
st.header("1. Ask")
question = st.text_area(
    "Type your question", key="q", height=90)

# ---- Gate 2: Seek ----
st.header("2. Seek")
seeking = st.text_input(
    "What are you truly looking for?", key="s")

if st.button("Seek", type="primary"):
    query = f"{seeking} {question}".strip()
    if not query:
        st.warning("Write a question first.")
    else:
        all_text = tuple(p["text"] for p in passages)
        vec, mat = get_index(all_text)
        hits = search.top(vec, mat, query, k=5)
        ss.found = [passages[i] for i, _ in hits]
        ss.reading = ""
        ss.api = None
        if not hits:
            st.info("Nothing matched. Try other words.")

for p in ss.found:
    with st.expander(p["ref"]):
        if p.get("title"):
            st.caption(p["title"])
        st.write(p["text"])

# ---- Gate 3: Knock ----
if ss.found:
    st.header("3. Knock")
    if st.button("Knock", type="primary"):
        key = secret("ANTHROPIC_API_KEY", "")
        model = secret("ANTHROPIC_MODEL",
                       oracle.MODEL)
        if not key:
            ss.api = (False, "No ANTHROPIC_API_KEY "
                      "in Streamlit Secrets.")
        else:
            try:
                with st.spinner("The door opens…"):
                    ss.reading = oracle.reading(
                        key, question, seeking,
                        ss.found, model=model)
                ss.api = (True, "API worked.")
            except Exception as e:
                name = type(e).__name__
                ss.api = (False, f"API error: {name}")

if ss.reading:
    st.markdown(ss.reading)
    bad = oracle.check_quotes(ss.reading, ss.found)
    if bad:
        st.warning(
            "These quote lines did not match the "
            "passages word for word:\n\n- "
            + "\n- ".join(bad))
    else:
        st.caption("✓ Every quote matched the "
                   "passages word for word.")
    st.download_button(
        "Save reading",
        helpers.save_text(question, seeking,
                          ss.found, ss.reading),
        file_name="reading.md",
        mime="text/markdown",
    )
    if st.toggle("Go deeper (Coptic)"):
        st.markdown(helpers.deeper_note(ss.found))

if ss.api:
    status(*ss.api)

# ---- Sidebar: library check ----
with st.sidebar:
    st.subheader("Library check")
    for r in report:
        ok = r["count"] > 0
        msg = f"{r['name']}: {r['count']} passages"
        if r["error"]:
            msg += f" ({r['error']})"
        status(ok, msg)
    st.download_button(
        "Download library (JSON)",
        json.dumps(passages, ensure_ascii=False,
                   indent=1),
        file_name="library.json",
        mime="application/json",
    )
    st.caption(helpers.CREDIT)
    st.caption("Readings are reflections on old "
               "texts, not predictions.")
