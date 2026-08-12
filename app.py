import streamlit as st
import websocket
import requests

 #page configuration
st.set_page_config(
    page_title="AI Chat Workspace",
    page_icon="AI",
    layout="wide"
)

#backend configuration
WEBSOCKET_URL = "ws://127.0.0.1:8000/ws"


#session state
if "messages" not in st.session_state:
    st.session_state.messages = []

#header
st.title("AI Chat Workspace")
st.caption("FastAPI + Groq + WebSocket Streaming")

#display previous msgs
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

#chat input
user_input = st.chat_input("Ask something...")


if user_input:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)


    # Display assistant response
    with st.chat_message("assistant"):

        response_placeholder = st.empty()
        full_response = ""

        try:

            ws = websocket.create_connection(
                WEBSOCKET_URL
            )

            ws.send(user_input)

            while True:

                chunk = ws.recv()

                if not chunk:
                    break

                full_response += chunk

                response_placeholder.markdown(
                    full_response
                )

            ws.close()

        except Exception as e:

            full_response = f"Connection error: {e}"

            response_placeholder.error(
                full_response
            )


    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": full_response
    })

# --------------------------------
# File upload
# --------------------------------

st.sidebar.header("Document Upload")

uploaded_file = st.sidebar.file_uploader(
    "Upload a TXT file",
    type=["txt"]
)

if uploaded_file is not None:

    if st.sidebar.button("Upload Document"):

        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type
            )
        }

        try:
            response = requests.post(
                "http://127.0.0.1:8000/upload",
                files=files
            )

            if response.status_code == 200:

                result = response.json()

                st.sidebar.success(
                    result["message"]
                )

                st.sidebar.info(
                    result["status"]
                )

            else:
                st.sidebar.error(
                    "File upload failed."
                )

        except Exception as e:

            st.sidebar.error(
                f"Could not connect to backend: {e}"
            )