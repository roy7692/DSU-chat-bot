import streamlit as st
from groq import Groq

# ------------------- Page Configuration -------------------
st.set_page_config(page_title="DSU Assistant 🤖", page_icon="🎓", layout="centered")

# ------------------- Custom Instagram DM Styling -------------------
st.markdown(f"""
    <style>
    /* Main Background */
    .stApp {{
        background-color: #000000;
    }}

    /* Global Font Size for Chat */
    [data-testid="stChatMessageContent"] p {{
        font-size: 34px !important;
        line-height: 1.2;
    }}

    /* User Message Bubble (Right Aligned - Instagram Blue/Purple Gradient) */
    [data-testid="stChatMessage"][aria-label="chat message from user"] {{
        background: linear-gradient(45deg, #f09433 0%,#e6683c 25%,#dc2743 50%,#cc2366 75%,#bc1888 100%);
        border-radius: 25px 25px 5px 25px !important;
        padding: 15px;
        margin-left: auto;
        width: fit-content;
        max-width: 80%;
        color: white !important;
    }}

    /* Assistant Message Bubble (Left Aligned - Dark Grey) */
    [data-testid="stChatMessage"][aria-label="chat message from assistant"] {{
        background-color: #262626 !important;
        border-radius: 25px 25px 25px 5px !important;
        padding: 15px;
        margin-right: auto;
        width: fit-content;
        max-width: 80%;
        color: white !important;
    }}

    /* Hide default Avatars for cleaner DM look */
    [data-testid="stChatMessageAvatarUser"], [data-testid="stChatMessageAvatarAssistant"] {{
        display: none;
    }}
    
    /* Input Bar Styling */
    .stChatInput {{
        border-radius: 30px;
    }}
    </style>
    """, unsafe_allow_html=True)

# ------------------- Initialize Session State -------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "api_key" not in st.session_state:
    st.session_state.api_key = ""
if "selected_model" not in st.session_state:
    st.session_state.selected_model = "llama-3.3-70b-versatile"

# ------------------- Sidebar (API Key, Model, Clear) -------------------
with st.sidebar:
    st.header("🔐 Configuration")
    api_key_input = st.text_input("Groq API Key", type="password", value=st.session_state.api_key)
    if api_key_input:
        st.session_state.api_key = api_key_input

    model_options = ["llama-3.3-70b-versatile", "llama-3.1-70b-versatile", "llama-3.1-8b-instant", "gemma2-9b-it"]
    st.session_state.selected_model = st.selectbox("Model", options=model_options)
    temperature = st.slider("Temperature", 0.0, 1.0, 0.5)

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ------------------- Display Chat History -------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ------------------- Chat Input & API Call -------------------
prompt = st.chat_input("Message...")

if prompt:
    if not st.session_state.api_key:
        st.error("❌ Please enter your Groq API key.")
        st.stop()

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            client = Groq(api_key=st.session_state.api_key)
            system_prompt = (
                "You are a helpful assistant for Dayananda Sagar University (DSU). "
                "Only answer DSU-related questions. If off-topic, politely decline."
            )
            api_messages = [{"role": "system", "content": system_prompt}] + st.session_state.messages

            stream = client.chat.completions.create(
                model=st.session_state.selected_model,
                messages=api_messages,
                temperature=temperature,
                stream=True,
            )

            def response_generator():
                for chunk in stream:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content

            full_response = st.write_stream(response_generator)
            st.session_state.messages.append({"role": "assistant", "content": full_response})

        except Exception as e:
            st.error(f"🚨 API error: {str(e)}")
            st.session_state.messages.pop()