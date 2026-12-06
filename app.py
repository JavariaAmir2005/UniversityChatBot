import streamlit as st
from chatbot import UniversityChatbot, to_html

st.set_page_config(page_title="IUT Help Desk", page_icon="🎓", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500;600&display=swap');

.stApp { background-color:  #1c1410; font-family: 'Inter', sans-serif; }

.header-card {
    background: linear-gradient(135deg, #3b2314 0%, #5c3317 100%);
    border: 1px solid #7a4a28;
    padding: 30px 32px 24px;
    border-radius: 18px;
    margin-bottom: 24px;
    text-align: center;
}
.header-title {
    font-family: 'DM Serif Display', serif;
    font-size: 2rem; color: #f5e6d0;
    margin: 0 0 4px 0;
}
.header-sub { font-size: 0.88rem; color: #c4a882; margin: 0; }
.header-badge {
    display: inline-block; background: #7a4a28; color: #f5e6d0;
    font-size: 0.7rem; font-weight: 600; padding: 3px 10px;
    border-radius: 20px; margin-bottom: 10px;
    letter-spacing: 0.08em; text-transform: uppercase;
}
.chip-label {
    font-size: 0.78rem; color: #a07850; margin-bottom: 8px;
    font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase;
}
.stButton > button {
    background: #2b1c12 !important; color: #d4b896 !important;
    border: 1px solid #5c3317 !important; border-radius: 20px !important;
    font-size: 0.82rem !important; font-weight: 500 !important;
    padding: 6px 14px !important; white-space: normal !important;
    height: auto !important; line-height: 1.4 !important;
}
.stButton > button:hover { background: #5c3317 !important; color: #f5e6d0 !important; }

.user-row { display:flex; flex-direction:column; align-items:flex-end; margin-bottom:12px; }
.bot-row  { display:flex; flex-direction:column; align-items:flex-start; margin-bottom:12px; }
.msg-label { font-size:0.7rem; font-weight:600; letter-spacing:0.05em; margin-bottom:4px; text-transform:uppercase; opacity:0.6; }
.user-bubble {
    background: linear-gradient(135deg, #7a4a28, #a0622a);
    color: #f5e6d0; padding: 12px 16px;
    border-radius: 18px 18px 4px 18px;
    max-width: 78%; font-size: 0.93rem; line-height: 1.6;
}
.bot-bubble {
    background: #2b1c12; color: #e8d5bc;
    padding: 12px 16px;
    border-radius: 18px 18px 18px 4px;
    max-width: 78%; font-size: 0.93rem; line-height: 1.6;
    border: 1px solid #4a2e18;
}
.bot-bubble strong { color: #f0dfc8; }

.stTextInput > div > div > input {
    background: #2b1c12 !important; color: #f0dfc8 !important;
    border: 1.5px solid #5c3317 !important; border-radius: 12px !important;
    padding: 12px 16px !important; font-size: 0.95rem !important;
    caret-color: #d4a574 !important;
}
.stTextInput > div > div > input::placeholder { color: #7a5a3a !important; }
.stTextInput > div > div > input:focus { border-color: #a06030 !important; }
.stTextInput label { color: #a07850 !important; font-size: 0.8rem !important; }

.send-btn > div > button {
    background: linear-gradient(135deg, #7a4a28, #a0622a) !important;
    color: #f5e6d0 !important; border: none !important;
    border-radius: 12px !important; font-size: 0.95rem !important;
    font-weight: 600 !important; width: 100% !important; padding: 12px 0 !important;
}
hr { border-color: #3b2314 !important; }
.footer {
    text-align:center; font-size:0.76rem; color:#6b4a2a;
    margin-top:28px; padding-top:14px; border-top:1px solid #3b2314;
}
.empty-state { text-align:center; padding:36px 0; color:#7a5a3a; font-size:0.9rem; line-height:1.8; }
</style>
""", unsafe_allow_html=True)

# ── Init ──────────────────────────────────────────────────────────────────────
if "chatbot" not in st.session_state:
    st.session_state.chatbot = UniversityChatbot()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending" not in st.session_state:
    st.session_state.pending = ""

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-card">
    <div class="header-badge">✦ Est. 2001 · Islamabad</div>
    <div class="header-title">🎓 Ilm University of Technology</div>
    <p class="header-sub">AI-powered Help Desk · Ask about admissions, fees, exams, departments & more</p>
</div>
""", unsafe_allow_html=True)

# ── Quick suggestions ─────────────────────────────────────────────────────────
suggestions = [
    "What are the most popular departments?",
    "What is the fee structure?",
    "When are the final exams?",
    "Is hostel available?",
    "What labs does CS have?",
    "Who is the chairperson of each department?",
]
st.markdown('<div class="chip-label">💡 Quick questions</div>', unsafe_allow_html=True)
cols = st.columns(3)
for i, s in enumerate(suggestions):
    if cols[i % 3].button(s, key=f"chip_{i}"):
        st.session_state.pending = s

st.markdown("---")

# ── Chat history ──────────────────────────────────────────────────────────────
if st.session_state.messages:
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="user-row">
                <div class="msg-label" style="color:#a07850;">You</div>
                <div class="user-bubble">{msg["content"]}</div>
            </div>""", unsafe_allow_html=True)
        else:
            html_content = to_html(msg["content"].replace("*(from memory)* ", "📎 <em>from memory</em><br>"))
            st.markdown(f"""
            <div class="bot-row">
                <div class="msg-label" style="color:#7a5a3a;">🤖 IUT Help Desk</div>
                <div class="bot-bubble">{html_content}</div>
            </div>""", unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="empty-state">
        👋 Assalam-o-Alaikum! Welcome to IUT Help Desk.<br>
        Type your question below or tap a quick question above.
    </div>""", unsafe_allow_html=True)

# ── Input ─────────────────────────────────────────────────────────────────────
user_input = st.text_input(
    "Your question",
    value=st.session_state.pending,
    placeholder="e.g. Which department has the most students?",
    key="input_field"
)

st.markdown('<div class="send-btn">', unsafe_allow_html=True)
if st.button("Send ➤", key="send_btn"):
    query = user_input.strip()
    if query:
        response = st.session_state.chatbot.get_response(query)
        st.session_state.messages.append({"role": "user", "content": query})
        st.session_state.messages.append({"role": "bot", "content": response})
        st.session_state.pending = ""
        st.rerun()
st.markdown('</div>', unsafe_allow_html=True)

if st.session_state.messages:
    if st.button("🗑 Clear Chat", key="clear"):
        st.session_state.messages = []
        st.rerun()

st.markdown("""
<div class="footer">
    Ilm University of Technology · AI-Powered Help Desk
    · Built with TF-IDF, Cosine Similarity & Structured Knowledge Base
    · AI Course Final Project 2026
</div>""", unsafe_allow_html=True)