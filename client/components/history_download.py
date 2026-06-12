import streamlit as st


def render_history_download():
    """Download button for chat history"""

    # Only show if there's conversation to download
    if not st.session_state.get("messages"):
        return

    # Build formatted text of conversation
    chat_text = "\n\n".join([
        f"{msg['role'].upper()}: {msg['content']}"
        for msg in st.session_state.messages
    ])
    # Output looks like:
    # USER: what is diabetes?
    # ASSISTANT: Diabetes is a metabolic disorder...

    st.sidebar.download_button(
        label="📥 Download Chat History",
        data=chat_text,
        file_name="chat_history.txt",
        mime="text/plain"
    )