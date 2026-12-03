import streamlit as st
import json
import uuid
from datetime import datetime
from google import genai
from google.genai import types
from streamlit_javascript import st_javascript

# 1. Page Configuration
st.set_page_config(
    page_title="VoidNexus AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Custom Dark Developer Theme CSS
st.markdown("""
<style>
    .stApp {
        background-color: #090d16;
        color: #f1f5f9;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, monospace;
    }
    [data-testid="stSidebar"] {
        background-color: #0f172a;
        border-right: 1px solid #1e293b;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {background: transparent !important;}

    .vn-brand {
        font-size: 1.4rem;
        font-weight: 800;
        color: #38bdf8;
        letter-spacing: -0.5px;
        margin-bottom: 2px;
    }
    .vn-sub {
        font-size: 0.78rem;
        color: #94a3b8;
        margin-bottom: 14px;
    }
    .user-badge {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 10px 12px;
        margin-bottom: 14px;
        font-size: 0.85rem;
    }
    .hero-box {
        background: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 14px;
        padding: 28px;
        text-align: center;
        margin: 20px auto 30px auto;
        max-width: 720px;
    }
    .hero-title {
        font-size: 1.6rem;
        font-weight: 800;
        color: #f8fafc;
        margin-bottom: 8px;
    }
    .hero-desc {
        color: #94a3b8;
        font-size: 0.9rem;
    }
    [data-testid="stChatMessage"] {
        background-color: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 12px;
    }
    .stButton > button {
        background-color: #1e293b;
        color: #f8fafc;
        border: 1px solid #334155;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        border-color: #38bdf8;
        color: #38bdf8;
    }
    .primary-btn > div > button {
        width: 100%;
        background-color: #0284c7 !important;
        border-color: #0284c7 !important;
        color: #ffffff !important;
    }
    .primary-btn > div > button:hover {
        background-color: #0369a1 !important;
    }
</style>
""", unsafe_allow_html=True)

# 3. Initialize Gemini Client
if "GEMINI_API_KEY" not in st.secrets:
    st.error("GEMINI_API_KEY not found in Streamlit Secrets!")
    st.stop()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

# 4. Load Saved Data from Browser localStorage
raw_storage = st_javascript("localStorage.getItem('voidnexus_data_v1');")

if "initialized" not in st.session_state:
    st.session_state.initialized = False
    st.session_state.user = None
    st.session_state.all_chats = {}  # { user_email: { chat_id: { "title": str, "messages": list } } }
    st.session_state.active_chat_id = None

if raw_storage and not st.session_state.initialized:
    try:
        parsed = json.loads(raw_storage)
        st.session_state.user = parsed.get("user")
        st.session_state.all_chats = parsed.get("all_chats", {})
        st.session_state.initialized = True
    except Exception:
        st.session_state.initialized = True
elif raw_storage is not None and not st.session_state.initialized:
    st.session_state.initialized = True

def save_to_browser():
    payload = json.dumps({
        "user": st.session_state.user,
        "all_chats": st.session_state.all_chats
    })
    safe_json = json.dumps(payload)
    st_javascript(f"localStorage.setItem('voidnexus_data_v1', {safe_json});")

def create_new_chat(user_key):
    cid = str(uuid.uuid4())[:8]
    if user_key not in st.session_state.all_chats:
        st.session_state.all_chats[user_key] = {}
    st.session_state.all_chats[user_key][cid] = {
        "title": "New Chat",
        "messages": []
    }
    st.session_state.active_chat_id = cid
    save_to_browser()

# 5. Sidebar: Sign In, Chat History & Controls
with st.sidebar:
    st.markdown('<div class="vn-brand">&lt;/VoidNexus AI&gt;</div>', unsafe_allow_html=True)
    st.markdown('<div class="vn-sub">Neural Engine • v2.5</div>', unsafe_allow_html=True)

    # --- SIGN IN / ACCOUNT SECTION ---
    if not st.session_state.user:
        with st.expander("🔐 Sign In to Save Chats", expanded=True):
            with st.form("signin_form"):
                u_name = st.text_input("Display Name", placeholder="VoidSpark92")
                u_email = st.text_input("Email / Handle", placeholder="void@nexus.dev")
                submitted = st.form_submit_button("Sign In", use_container_width=True)
                if submitted and u_email.strip():
                    st.session_state.user = {
                        "name": u_name.strip() or u_email.split("@")[0],
                        "email": u_email.strip().lower()
                    }
                    save_to_browser()
                    st.rerun()
        user_key = "guest"
    else:
        u = st.session_state.user
        st.markdown(f"""
        <div class="user-badge">
            <div style="font-weight:700; color:#38bdf8;">🟢 {u['name']}</div>
            <div style="font-size:0.75rem; color:#94a3b8;">{u['email']}</div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Sign Out", use_container_width=True):
            st.session_state.user = None
            st.session_state.active_chat_id = None
            save_to_browser()
            st.rerun()
        user_key = u["email"]

    st.markdown("---")

    # Ensure user has at least one active chat
    user_chats = st.session_state.all_chats.get(user_key, {})
    if not user_chats:
        create_new_chat(user_key)
        user_chats = st.session_state.all_chats[user_key]

    if st.session_state.active_chat_id not in user_chats:
        st.session_state.active_chat_id = list(user_chats.keys())[-1]

    # New Chat Button
    st.markdown('<div class="primary-btn">', unsafe_allow_html=True)
    if st.button("+ New Conversation", use_container_width=True):
        create_new_chat(user_key)
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # Saved Chats List
    st.markdown("<div style='font-size:0.78rem; color:#94a3b8; margin: 14px 0 6px 0; font-weight:700;'>SAVED CHATS</div>", unsafe_allow_html=True)
    for cid in reversed(list(user_chats.keys())):
        chat_obj = user_chats[cid]
        is_active = (cid == st.session_state.active_chat_id)
        label = f"💬 {chat_obj['title']}" if not is_active else f"⚡ {chat_obj['title']}"
        col_c, col_d = st.columns([5, 1])
        with col_c:
            if st.button(label, key=f"chat_{cid}", use_container_width=True):
                st.session_state.active_chat_id = cid
                st.rerun()
        with col_d:
            if st.button("🗑", key=f"del_{cid}"):
                del st.session_state.all_chats[user_key][cid]
                if st.session_state.active_chat_id == cid:
                    st.session_state.active_chat_id = None
                save_to_browser()
                st.rerun()

    st.markdown("---")
    system_role = st.selectbox(
        "Assistant Persona",
        [
            "General AI Assistant",
            "Expert C++ & Game Dev Architect",
            "Full-Stack Web Developer"
        ]
    )
    temp = st.slider("Creativity (Temperature)", 0.0, 1.0, 0.7, 0.1)
    st.caption("Built by </VoidSpark92>")

# 6. Active Chat Workspace
current_chat = st.session_state.all_chats[user_key][st.session_state.active_chat_id]
messages = current_chat["messages"]

if len(messages) == 0:
    st.markdown("""
    <div class="hero-box">
        <div class="hero-title">Welcome to &lt;/VoidNexus AI&gt;</div>
        <div class="hero-desc">Sign in on the left to keep your chats saved across sessions, or start asking right away.</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)
    starter_prompt = None
    with col1:
        if st.button("⚡ Write C++ A* Pathfinding", use_container_width=True):
            starter_prompt = "Write a clean C++ A* pathfinding algorithm with comments."
    with col2:
        if st.button("🌐 Build Glassmorphism Navbar", use_container_width=True):
            starter_prompt = "Create a responsive dark-mode glassmorphism navbar in HTML and CSS."
    with col3:
        if st.button("🎮 2D Game Physics Loop", use_container_width=True):
            starter_prompt = "Explain fixed-timestep delta-time game loops in C++."
else:
    starter_prompt = None

# Display Messages
for msg in messages:
    avatar = "🧑‍💻" if msg["role"] == "user" else "⚡"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# 7. Chat Input & Live Gemini Streaming
user_input = st.chat_input("Message VoidNexus AI...") or starter_prompt

if user_input:
    # Auto-rename chat title from first message
    if len(messages) == 0:
        short_title = user_input[:24] + ("..." if len(user_input) > 24 else "")
        current_chat["title"] = short_title

    messages.append({"role": "user", "content": user_input})
    save_to_browser()

    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="⚡"):
        placeholder = st.empty()
        full_response = ""

        contents = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part.from_text(text=m["content"])]
            )
            for m in messages
        ]

        try:
            response_stream = client.models.generate_content_stream(
                model="gemini-3.5-flash-lite",
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=f"You are VoidNexus AI, acting as: {system_role}. Be clear, concise, and helpful.",
                    temperature=temp
                )
            )
            for chunk in response_stream:
                if chunk.text:
                    full_response += chunk.text
                    placeholder.markdown(full_response + "▌")
            placeholder.markdown(full_response)
        except Exception as e:
            full_response = f"⚠️ **API Error:** `{str(e)}`"
            placeholder.markdown(full_response)

    messages.append({"role": "assistant", "content": full_response})
    save_to_browser()
    if starter_prompt or len(messages) == 2:
        st.rerun()
