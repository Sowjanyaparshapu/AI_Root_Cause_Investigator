from pathlib import Path

import streamlit as st

from src.ai_investigator import investigate
from src.document_loader import load_file, load_folder
from src.incident_manager import list_investigations, save_investigation, save_resolution
from src.vector_store import build_index

UPLOAD_DIR = Path("data/uploads")
MAX_MB = 5

st.set_page_config(page_title="AI Root Cause Investigator")
st.title("AI Root Cause Investigator")

page = st.sidebar.radio("Page", ["New Investigation", "Knowledge Base", "History"])

if page == "Knowledge Base":
    st.info("Remove passwords, API keys and personal data before uploading.")
    files = st.file_uploader(
        "Upload incident documents",
        type=["pdf", "txt", "docx", "log"],
        accept_multiple_files=True,
    )
    if st.button("Add and rebuild index"):
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        for file in files or []:
            path = UPLOAD_DIR / Path(file.name).name
            if file.size > MAX_MB * 1024 * 1024:
                st.warning(f"{path.name} is larger than {MAX_MB} MB.")
                continue
            path.write_bytes(file.getvalue())
            try:
                if not load_file(path):
                    raise ValueError("no readable text")
            except Exception:
                path.unlink()
                st.warning(f"Could not read {path.name}.")
        try:
            with st.spinner("Building index..."):
                build_index()
            st.success("Knowledge base updated.")
        except Exception as error:
            st.error(f"Could not build the index: {error}")

    names = sorted({doc.metadata["source"] for doc in load_folder("data")})
    st.subheader(f"Documents ({len(names)})")
    for name in names:
        st.write(f"- {name}")

elif page == "History":
    rows = list_investigations()
    if not rows:
        st.write("No investigations yet.")
    for row in rows:
        status = "Verified" if row["cause"] else "Not verified"
        with st.expander(f"#{row['id']} | {row['created']} | {row['mode']} | {status}"):
            st.text(row["error"])
            st.markdown(row["report"])
            if row["cause"]:
                st.success(f"Cause: {row['cause']}\n\nFix: {row['fix']}")

else:
    error_text = st.text_area("Error message", height=150)
    stack = st.text_input("Language or framework (optional)")
    component = st.text_input("Affected component (optional)")
    notes = st.text_area("Other observations (optional)")

    if st.button("Investigate", type="primary"):
        if not error_text.strip():
            st.warning("Please enter an error message.")
        else:
            details = [("Language/framework", stack), ("Component", component), ("Observations", notes)]
            context = "\n".join(f"{label}: {value}" for label, value in details if value.strip())
            try:
                with st.spinner("Investigating..."):
                    result = investigate(error_text, context)
                    result["error"] = f"{error_text}\n{context}".strip()
                    result["id"] = save_investigation(result["error"], result["mode"], result["report"])
                    st.session_state["result"] = result
            except Exception as error:
                st.session_state.pop("result", None)
                st.error("The investigation failed. Gemini may be busy or your limit reached. Try again shortly.")
                st.caption(str(error)[:300])

    result = st.session_state.get("result")
    if result:
        st.subheader(f"Mode: {result['mode']}")
        st.markdown(result["report"])
        if result["sources"]:
            st.subheader("Retrieved evidence")
            for source in result["sources"]:
                with st.expander(f"{source['file']} (distance {source['score']:.2f})"):
                    st.text(source["excerpt"])

        st.subheader("Save resolution")
        with st.form(f"resolution_{result['id']}"):
            cause = st.text_area("Confirmed root cause")
            fix = st.text_area("Fix that worked")
            checked = st.checkbox("I have tested and verified this")
            if st.form_submit_button("Save to knowledge base"):
                if not (cause.strip() and fix.strip() and checked):
                    st.warning("Fill in both boxes and tick the checkbox.")
                else:
                    try:
                        save_resolution(result["id"], result["error"], cause.strip(), fix.strip())
                        with st.spinner("Updating knowledge base..."):
                            build_index()
                        st.success("Saved. Future investigations can use it.")
                    except Exception as error:
                        st.error(f"Could not save: {error}")