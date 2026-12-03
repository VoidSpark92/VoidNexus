import streamlit as st
from google import genai
from google.genai import types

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
        margin-bottom: 4px;
    }
    .vn-sub {
        font-size: 0.78rem;
        color: #94a3b8;
        margin-bottom: 20px;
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
    div[data-testid="stSidebar"] .stButton > button {
        width: 100%;
        background-color: #0284c7;
        border-color: #0284c7;
        color: #ffffff;
    }
    div[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #0369a1;
        color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)

# 3. Initialize Gemini Client from Streamlit Secrets
if "GEMINI_API_KEY" not in st.secrets:
    st.error("GEMINI_API_KEY not found in Streamlit Secrets!")
    st.stop()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. Sidebar Navigation & Controls
with st.sidebar:
    st.markdown('<div class="vn-brand">&lt;/VoidNexus AI&gt;</div>', unsafe_allow_html=True)
    st.markdown('<div class="vn-sub">Neural Engine • v2.0</div>', unsafe_allow_html=True)

    if st.button("+ New Conversation"):
        st.session_state.messages = []
        st.rerun()

    st.markdown("---")
    model_choice = st.selectbox(
        "Engine Model",
        ["gemini-2.5-flash", "gemini-2.5-pro"]
    )
    
    system_role = st.selectbox(
        "Assistant Persona",
        [
            "General AI Assistant",
            "Expert C++ & Game Dev Architect",
            "Full-Stack Web Developer"
        ]
    )
    
    temp = st.slider("Creativity (Temperature)", 0.0, 1.0, 0.7, 0.1)
    
    st.markdown("---")
    st.caption("Built by </VoidSpark92>")

# 5. Main Workspace
if len(st.session_state.messages) == 0:
    st.markdown("""
    <div class="hero-box">
        <div class="hero-title">Welcome to &lt;/VoidNexus AI&gt;</div>
        <div class="hero-desc">Ask anything, generate C++ / Web code, or debug architectures in real-time.</div>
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

# Display Chat History
for msg in st.session_state.messages:
    avatar = "🧑‍💻" if msg["role"] == "user" else "⚡"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# 6. Chat Input & Live Gemini Streaming
user_input = st.chat_input("Message VoidNexus AI...") or starter_prompt

if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="⚡"):
        placeholder = st.empty()
        full_response = ""

        # Build conversation context
        contents = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part.from_text(text=m["content"])]
            )
            for m in st.session_state.messages
        ]

        try:
            response_stream = client.models.generate_content_stream(
                model=model_choice,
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

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    if starter_prompt:
        st.rerun()
