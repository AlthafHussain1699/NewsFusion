# main.py
import streamlit as st
import pandas as pd
from sources import get_bbc_top, get_hindustantimes_top, get_indiatoday_top, get_indianexpress_top
from summarizer import fetch_article_text, summarize_text_with_groq
import os
from datetime import datetime

st.set_page_config(page_title="Frontpage Headlines — Quick Digest", layout="wide")
st.title("Front-page Headlines — Quick Digest")
st.markdown("Top 5 front-page headlines from BBC, Hindustan Times, India Today, and The Indian Express — with short summaries.")

SOURCE_FUNCS = {
    "BBC": get_bbc_top,
    "Hindustan Times": get_hindustantimes_top,
    "India Today": get_indiatoday_top,
    "The Indian Express": get_indianexpress_top,
}

cols = st.columns(len(SOURCE_FUNCS))
limit = 5

cache_refresh = st.sidebar.button("Refresh now")
use_summaries = st.sidebar.checkbox("Include summaries (uses Groq API)", value=True)
max_summary_chars = st.sidebar.slider("Max article chars to fetch for summary", min_value=500, max_value=8000, value=3000, step=500)

if "results" not in st.session_state or cache_refresh:
    st.session_state["results"] = {}

for (name, fn), col in zip(SOURCE_FUNCS.items(), cols):
    with col:
        st.header(name)
        try:
            items = fn(limit)
        except Exception as e:
            st.error(f"Failed to fetch: {e}")
            items = []
        # Display top headlines
        for title, link in items:
            # title as link
            if link:
                st.markdown(f"- [{title}]({link})")
            else:
                st.markdown(f"- {title}")
        st.write("")  # spacer
        # Save results to session
        st.session_state["results"][name] = items

# Summaries section
if use_summaries:
    st.markdown("---")
    st.subheader("Summaries")
    for src, items in st.session_state["results"].items():
        st.markdown(f"### {src}")
        if not items:
            st.write("No headlines found.")
            continue
        for title, link in items:
            with st.expander(title):
                if not link:
                    st.write("No URL available.")
                    continue
                st.write(f"[Open article]({link})")
                try:
                    article_text = fetch_article_text(link, max_chars=max_summary_chars)
                except Exception as e:
                    st.write("Could not fetch article text:", e)
                    article_text = ""
                if not article_text:
                    st.write("_Could not extract article text to summarize._")
                    continue
                try:
                    summary = summarize_text_with_groq(article_text)
                    st.write(summary)
                except Exception as e:
                    st.write("Summarisation failed:", e)

# Option to export
st.sidebar.markdown("---")
if st.sidebar.button("Save current headlines to CSV"):
    rows = []
    for src, items in st.session_state["results"].items():
        for title, link in items:
            rows.append({"source": src, "title": title, "url": link, "fetched_at": datetime.utcnow().isoformat()})
    df = pd.DataFrame(rows)
    path = "headlines_export.csv"
    df.to_csv(path, index=False)
    st.sidebar.write(f"Saved to `{path}`")
    st.success("Saved headlines_export.csv")
