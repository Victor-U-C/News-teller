import streamlit as st
from openai import OpenAI
from gtts import gTTS
from io import BytesIO

# ====== API Key ======
OPENAI_API_KEY = st.secrets.get("OPENAI_API_KEY") or "YOUR_API_KEY_HERE"
if not OPENAI_API_KEY:
    st.error("❌ No API key found. Set OPENAI_API_KEY in Streamlit secrets or environment.")
    st.stop()

client = OpenAI(api_key=OPENAI_API_KEY)

# ====== Session State ======
st.session_state.setdefault("chat_history", [])
st.session_state.setdefault("tts_language", "en")
st.session_state.setdefault("last_tts_audio", None)

# ====== Background ======
st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] {
        background-color: #FFFFFF !important;
        color: #000000 !important;
    }
    [data-testid="stMarkdownContainer"] {
        color: #000000 !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# ====== Header ======
st.markdown("<h1 style='text-align:center;color:#0077ff;'>News and sports reader</h1>", unsafe_allow_html=True)

# ====== Sidebar: TTS Language ======
st.sidebar.subheader("🔊 TTS Language")
st.session_state["tts_language"] = st.sidebar.selectbox(
    "Select language for speech",
    ["en", "es", "fr", "de", "it", "pt", "hi", "ja", "zh-cn"],
    index=0
)

# ====== Chat UI ======
st.subheader("💬Lets talk about News & Sports")

# Show chat history
for msg in st.session_state["chat_history"]:
    role = "You" if msg["role"] == "user" else "Report"
    color = "#0077ff" if role == "You" else "#00aa00"
    st.markdown(
        f"<div style='border-left:4px solid {color};padding:5px;margin:5px 0;'>"
        f"<strong>{role}:</strong> {msg['content']}</div>",
        unsafe_allow_html=True
    )

# ====== User Input ======
user_input = st.text_area("Your message:", height=100)

if st.button("🚀 Send"):
    if user_input.strip():
        # Add user message
        st.session_state["chat_history"].append({"role": "user", "content": user_input})

        # System prompt: only answer news & sports
        system_prompt = (
            "You are a someone who gives reports about news and sports, a helpful AI. "
            "You only answer questions about **news** or **sports**. "
            "If the user asks about other topics, politely respond: "
            "'⚠️ Sorry, I can only answer questions related to news or sports.'"
        )

        messages = [{"role": "system", "content": system_prompt}] + st.session_state["chat_history"]

        # OpenAI chat
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            reply = response.choices[0].message.content
        except Exception as e:
            reply = f"⚠️ Error: {str(e)[:200]}"

        # Add AI reply
        st.session_state["chat_history"].append({"role":"assistant","content":reply})

        # Generate TTS
        try:
            tts = gTTS(reply, lang=st.session_state["tts_language"])
            buf = BytesIO()
            tts.write_to_fp(buf)
            buf.seek(0)
            st.session_state["last_tts_audio"] = buf.read()
        except Exception as e:
            st.warning(f"TTS failed: {e}")

        # Rerun to reset input
        st.rerun()

# Play last TTS if exists
if st.session_state.get("last_tts_audio"):
    st.audio(st.session_state["last_tts_audio"], format="audio/mp3")
