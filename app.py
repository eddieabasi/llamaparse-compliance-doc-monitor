import os
import tempfile
import argparse
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from ingest import ingest, file_hash
from differ import semantic_diff

load_dotenv()

st.set_page_config(page_title="Compliance Monitor", page_icon="⚖️", layout="wide")

st.title("📋 Regulatory Compliance Monitor")
st.caption("Upload regulatory documents, extract obligations, and track changes between versions.")

tab1, tab2 = st.tabs(["📥 Ingest Regulation", "🔍 Compare Versions"])

with tab1:
    st.subheader("Upload a Regulation Document")
    col1, col2 = st.columns(2)
    with col1:
        reg_name = st.text_input("Regulation name", placeholder="e.g. GDPR, SEC-10K, FDA-21CFR")
    with col2:
        version = st.text_input("Version label", placeholder="e.g. 2025-Q1, v2.3")

    uploaded = st.file_uploader("Regulation PDF", type=["pdf"])

    if uploaded and reg_name and version and st.button("Ingest & Extract Obligations"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(uploaded.read())
            tmp_path = Path(tmp.name)

        with st.spinner(f"Parsing {reg_name} {version} with LlamaParse..."):
            try:
                ingest(tmp_path, reg_name, version)
                st.success(f"Ingested **{reg_name}** version **{version}** successfully.")
                st.info(
                    "You can now use the 'Compare Versions' tab once you have two versions ingested."
                )
            except Exception as e:
                st.error(f"Ingestion failed: {e}")
            finally:
                tmp_path.unlink(missing_ok=True)

with tab2:
    st.subheader("Semantic Diff Between Two Versions")

    storage = Path("./storage")
    if not storage.exists():
        st.info("No regulations ingested yet. Use the 'Ingest Regulation' tab first.")
        st.stop()

    regulations = [d.name for d in storage.iterdir() if d.is_dir()]
    if not regulations:
        st.info("No regulations found. Ingest at least one document first.")
        st.stop()

    reg = st.selectbox("Regulation", regulations)
    versions = [d.name for d in (storage / reg).iterdir() if d.is_dir()] if reg else []

    if len(versions) < 2:
        st.warning(f"Only {len(versions)} version(s) found for {reg}. Ingest a second version to compare.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            v_from = st.selectbox("From version (older)", versions)
        with col2:
            v_to = st.selectbox("To version (newer)", reversed(versions))

        if st.button("Run Comparison") and v_from != v_to:
            with st.spinner("Running semantic diff..."):
                diff = semantic_diff(reg, v_from, v_to)
            st.subheader(f"Changes: {reg} {v_from} → {v_to}")
            st.markdown(diff)
            st.download_button("⬇️ Download Diff Report", diff, f"{reg}_{v_from}_to_{v_to}.md", "text/markdown")
