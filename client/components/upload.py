import streamlit as st
from utils.api import upload_pdfs_api


def render_uploader():
    """Sidebar with PDF upload functionality"""

    st.sidebar.header("📂 Upload Medical Documents")
    st.sidebar.markdown("Upload PDF files to ask questions from them.")

    # File uploader widget
    uploaded_files = st.sidebar.file_uploader(
        label="Choose PDF files",
        type=["pdf"],           # only allow PDFs
        accept_multiple_files=True  # allow multiple at once
    )

    # Upload button
    if st.sidebar.button("📤 Upload to Vector DB"):

        if not uploaded_files:
            st.sidebar.warning("Please select at least one PDF first.")
            return

        # Show spinner while uploading
        with st.sidebar.spinner("Uploading and processing..."):
            response = upload_pdfs_api(uploaded_files)

        if response.status_code == 200:
            st.sidebar.success("✅ Uploaded successfully!")
        else:
            st.sidebar.error(f"❌ Upload failed: {response.text}")