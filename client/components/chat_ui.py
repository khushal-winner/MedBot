import streamlit as st
from utils.api import ask_question_api


def render_chat_ui():
    """Main chat interface"""

    st.subheader("💬 Chat with Your Medical Assistant")

    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    # session_state persists data across reruns & Without this, chat history disappears on every interaction

    # Render existing chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    # Loops through saved messages and re-renders them, role = "user" or "assistant" → different styling automatically

    # Handle new user input
    user_input = st.chat_input("Type your question here...")

    if user_input:

        # Show user message immediately
        with st.chat_message("user"):
            st.markdown(user_input)

        # Save user message to history
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        # Call backend
        with st.spinner("Thinking..."):
            response = ask_question_api(user_input)

        if response.status_code == 200:
            data = response.json()
            answer = data["response"]
            sources = data.get("sources", [])

            # Show assistant answer
            with st.chat_message("assistant"):
                st.markdown(answer)

                # Show sources if available
                if sources:
                    with st.expander("📄 Sources"):
                        for source in sources:
                            st.markdown(f"- `{source}`")

            # Save assistant message to history
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        else:
            st.error(f"Error: {response.text}")