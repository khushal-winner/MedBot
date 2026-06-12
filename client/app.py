import streamlit as st
from components.upload import render_uploader
from components.chat_ui import render_chat_ui
from components.history_download import render_history_download


st.set_page_config(
    page_title="AI Medical Assistant",
    page_icon="🏥",
    layout="wide"
)

st.title("Medical Assistant")
st.write("Frontend is working!")

# Render components
render_uploader()
render_chat_ui()
render_history_download()