import os
import time
import json
import hashlib
import streamlit as st
from google import genai

# Page Config
st.set_page_config(
    page_title="VoidNexus",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded"
)

ADMIN_CODE = os.environ.get("ADMIN_PASSWORD", "voidadmin92")
DB_FILE = "nexus_database.json"

# Database Utilities
def load_db():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as f:
                return json.load(f)
        except Exception:
            return {"users": {}, "chats": {}}
    return {"users": {}, "chats": {}}

def save_db(data):
    with open(DB_FILE, "w") as f:
        json.dump(data, f, indent=2)

def hash_pw(password):
    return hashlib.sha256(password.encode()).hexdigest()

db = load_db()

# Futuristic Dark Theme + Audio Equalizer Animation CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    .stApp {
        background-color: #131314 !important;
        color: #E3E3E3 !important;
        font-family: 'Google Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif !important;
    }

    header[data-testid="stHeader"] {
        background-color: transparent !important;
        z-index: 100 !important;
    }

    button[data-testid="stSidebarCollapseButton"],
    button[data-testid="stExpandSidebarButton"] {
        color: #C4C7C5 !important;
        background-color: #1E1F20 !important;
        border: 1px solid #3C4043 !important;
        border-radius: 8px !important;
        padding: 4px 8px !important;
    }

    /* Sidebar Base */
    section[data-testid="stSidebar"] {
        background-color: #1E1F20 !important;
        border-right: 1px solid #282A2C !important;
        min-width: 300px !important;
        max-width: 300px !important;
        width: 300px !important;
    }

    section[data-testid="stSidebar"] > div:first-child {
        padding: 0.8rem 0.9rem !important;
    }

    section[data-testid="stSidebar"] .stButton > button {
        background-color: transparent !important;
        color: #C4C7C5 !important;
        border: none !important;
        padding: 10px 14px !important;
        border-radius: 12px !important;
        font-size: 1rem !important;
        font-weight: 500 !important;
        display: flex !important;
        align-items: center !important;
        justify-content: flex-start !important;
        width: 100% !important;
        gap: 12px !important;
        margin-bottom: 4px !important;
        transition: all 0.15s ease !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        background-color: #282A2C !important;
        color: #FFFFFF !important;
        transform: translateX(3px) !important;
    }

    div[data-testid="stSidebar"] div.new-chat-wrapper .stButton > button {
        background-color: #282A2C !important;
        color: #E3E3E3 !important;
        border-radius: 24px !important;
        padding: 12px 20px !important;
        font-size: 1.05rem !important;
        font-weight: 600 !important;
        margin-bottom: 16px !important;
        border: 1px solid #3C4043 !important;
    }

    div[data-testid="stSidebar"] div.new-chat-wrapper .stButton > button:hover {
        background-color: #37393B !important;
        color: #FFFFFF !important;
        border
