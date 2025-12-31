import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
import base64
from groq import Groq
import re
import time
import streamlit.components.v1 as components
import folium
from streamlit_folium import folium_static
import hashlib
import math

# ============================================
# USER AUTHENTICATION SYSTEM
# ============================================

# Hardcoded user credentials (Email: Password)
# Password stored as SHA-256 hash for basic security
USER_CREDENTIALS = {
    # Admin & Default User
    "admin@pln.co.id": hashlib.sha256("admin123".encode()).hexdigest(),
    "user@pln.co.id": hashlib.sha256("user123".encode()).hexdigest(),
    
    # Bidang & UPT (Password: mtu@2025)
    "tr@ns": hashlib.sha256("mtu@2025".encode()).hexdigest(),   # Transmisi
    "m@nset": hashlib.sha256("mtu@2025".encode()).hexdigest(),  # Manset
    "@enjin": hashlib.sha256("mtu@2025".encode()).hexdigest(),  # Enjin
    "@mks": hashlib.sha256("mtu@2025".encode()).hexdigest(),    # UPT Makassar
    "@plu": hashlib.sha256("mtu@2025".encode()).hexdigest(),    # UPT Palu
    "@mdo": hashlib.sha256("mtu@2025".encode()).hexdigest(),    # UPT Manado
    "@kdi": hashlib.sha256("mtu@2025".encode()).hexdigest(),    # UPT Kendari
}

# Initialize session state for authentication
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'current_user' not in st.session_state:
    st.session_state.current_user = None

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def login_page():
    """Display professional login page with PLN corporate branding"""
    
    # Load logos from assets
    def get_img_as_base64(file_path):
        with open(file_path, "rb") as f:
            data = f.read()
            return base64.b64encode(data).decode('utf-8').strip()
    
    # Load PLN and Danantara logos
    pln_path = "assets/pln.jpg"
    danantara_path = "assets/danantara1.jpg"
    
    pln_logo = f"data:image/jpeg;base64,{get_img_as_base64(pln_path)}" if os.path.exists(pln_path) else ""
    danantara_logo = f"data:image/jpeg;base64,{get_img_as_base64(danantara_path)}" if os.path.exists(danantara_path) else ""
    
    st.markdown(f"""
    <style>
        /* =========================================
           LOGIN PAGE STYLING
           ========================================= */
        
        /* Change the MAIN container to be the Card */
        .block-container {{
            max-width: 550px !important;
            margin: 60px auto !important;
            padding: 50px 40px !important;
            background: #FFFFFF;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.08);
            border: 1px solid #F1F5F9;
            border-top: 6px solid #169BAE; /* PLN Accent Color */
        }}
        
        /* Page Background */
        .stApp {{
            background: linear-gradient(135deg, #F8FAFC 0%, #E2E8F0 100%);
            background-color: #F8FAFC;
        }}
        
        /* Hide default Streamlit elements */
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        header {{visibility: hidden;}}
        .stDeployButton {{display: none;}}
        
        /* Logo section adjustment */
        .logo-section {{
            display: flex;
            justify-content: center;
            align-items: center;
            gap: 40px;
            margin-bottom: 25px;
        }}
        
        .logo-img {{
            height: 80px;
            width: auto;
            object-fit: contain;
            transition: transform 0.3s ease;
        }}
        
        .logo-img:hover {{
            transform: scale(1.05);
        }}
        
        /* Title adjustments */
        .login-title {{
            text-align: center;
            color: #1E293B;
            font-size: 1.8rem;
            font-weight: 800;
            margin-bottom: 5px;
            font-family: 'Plus Jakarta Sans', sans-serif;
            letter-spacing: -0.5px;
        }}
        
        .login-subtitle {{
            text-align: center;
            color: #64748B;
            font-size: 0.95rem;
            margin-bottom: 35px;
        }}
        
        /* Input Fields styling */
        .stTextInput > div > div > input {{
            background-color: #F8FAFC;
            border: 1.5px solid #E2E8F0;
            border-radius: 10px;
            padding: 12px 15px;
            font-size: 1rem;
            color: #334155;
            transition: all 0.3s ease;
        }}
        
        .stTextInput > div > div > input:focus {{
            background-color: #FFFFFF;
            border-color: #169BAE;
            box-shadow: 0 0 0 3px rgba(22, 155, 174, 0.15);
        }}
        
        /* Input Labels */
        .stTextInput > label {{
            color: #475569;
            font-weight: 600;
            font-size: 0.9rem;
            margin-bottom: 5px;
        }}
        
        /* Buttons */
        .stButton > button {{
            width: 100%;
            border-radius: 10px;
            padding: 14px 20px;
            font-weight: 600;
            border: none;
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        
        /* Primary Button (Masuk) */
        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, #169BAE 0%, #0E7490 100%);
            color: white;
            box-shadow: 0 4px 10px rgba(22, 155, 174, 0.2);
        }}
        
        .stButton > button[kind="primary"]:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 15px rgba(22, 155, 174, 0.3);
        }}
        
        /* Secondary Button (Bersihkan) */
        .stButton > button[kind="secondary"] {{
            background-color: #FFFFFF;
            border: 1.5px solid #E2E8F0;
            color: #64748B;
        }}
        
        .stButton > button[kind="secondary"]:hover {{
            background-color: #F8FAFC;
            border-color: #CBD5E1;
            color: #334155;
        }}
        
        /* Remove spacing above content */
        .main .block-container {{
            padding-top: 3rem; 
        }}
        
    </style>
    """, unsafe_allow_html=True)
    
    # --- CONTENT START (Inside the styled block-container) ---
    
    # Logo section
    if pln_logo and danantara_logo:
        st.markdown(f"""
        <div class="logo-section">
            <img src="{danantara_logo}" class="logo-img" alt="Danantara">
            <img src="{pln_logo}" class="logo-img" alt="PLN">
        </div>
        """, unsafe_allow_html=True)
    
    # Title
    st.markdown('<div class="login-title">Monitoring Usulan Penggantian MTU</div>', unsafe_allow_html=True)
    st.markdown('<div class="login-subtitle">PT PLN (Persero)</div>', unsafe_allow_html=True)
    
    # Login form
    st.markdown("### Masuk ke Dashboard")
    email = st.text_input("Email", key="login_email", placeholder="contoh: user@pln.co.id")
    password = st.text_input("Password", type="password", key="login_password", placeholder="Masukkan password Anda")
    
    st.write("")  # Spacing
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Masuk", type="primary", use_container_width=True):
            if email and password:
                hashed_pw = hash_password(password)
                # Check directly against USER_CREDENTIALS source of truth
                if email in USER_CREDENTIALS and USER_CREDENTIALS[email] == hashed_pw:
                    # -- LOGIN SUCCESS ANIMATION --
                    msg = st.empty()
                    msg.success(f"Login berhasil! Selamat datang, {email.split('@')[0]}!")
                    
                    # Aesthetic loading delay
                    with st.spinner("Memverifikasi kredensial..."):
                        time.sleep(0.8)
                    
                    with st.spinner("Mengakses Dashboard..."):
                        time.sleep(0.7)
                    
                    st.session_state.authenticated = True
                    st.session_state.current_user = email
                    st.rerun()
                else:
                    st.error("Email atau password tidak valid.")
            else:
                st.warning("Mohon lengkapi email dan password.")
    
    with col2:
        if st.button("Bersihkan", type="secondary", use_container_width=True):
            st.rerun()

def reset_layout_style():
    """Reset the block container style for the main dashboard"""
    st.markdown("""
    <style>
        /* Reset Container Style for Dashboard */
        .block-container {
            max-width: 100% !important;
            margin: 0 auto !important;
            padding: 2rem 1rem 1rem 1rem !important;
            background: transparent;
            box-shadow: none;
            border: none;
            border-top: none;
        }
        .stApp {
            background: #FFFFFF;
        }
        
        /* Sidebar Logout Button Styling */
        /* Target buttons inside sidebar */
        section[data-testid="stSidebar"] .stButton button {
            background-color: transparent !important;
            color: #EF4444 !important; /* Professional Red */
            border: 1.5px solid #EF4444 !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
            padding: 8px 16px !important;
        }
        
        section[data-testid="stSidebar"] .stButton button:hover {
            background-color: #EF4444 !important;
            color: white !important;
            border-color: #EF4444 !important;
            box-shadow: 0 4px 12px rgba(239, 68, 68, 0.2) !important;
            transform: translateY(-2px);
        }
        
        /* Adjust sidebar content spacing */
        section[data-testid="stSidebar"] .block-container {
            padding-top: 2rem !important;
            padding-bottom: 20rem !important; /* Force extra scroll space */
        }
    </style>
    """, unsafe_allow_html=True)

def logout():
    """Logout current user"""
    st.session_state.authenticated = False
    st.session_state.current_user = None
    st.rerun()

# ============================================
# AUTHENTICATION CHECK
# ============================================

# If not authenticated, show login page and stop execution
if not st.session_state.authenticated:
    login_page()
    st.stop()

# ============================================
# MAIN DASHBOARD (Protected Content)
# ============================================

# --- Page Config ---
st.set_page_config(
    page_title="Monitoring Usulan Penggantian MTU",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Light Theme & Custom Header ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=Poppins:wght@300;400;500;600;700;800;900&display=swap');

    /* --- Corporate Light Theme (PLN Style) --- */
    html, body, [class*="css"], .stMarkdown, .stText, .stCaption {
        font-family: 'Plus Jakarta Sans', sans-serif;
        color: #0F172A !important;
        background-color: #F8FAFC;
    }

    /* Custom Loading Spinner */
    .stSpinner > div > div {
        border-top-color: #169BAE !important;
    }
    
    /* Ensure body doesn't restrict fixed positioning */
    body {
        overflow-x: hidden !important;
        overflow-y: auto !important;
    }
    
    .stApp {
        background-color: #F8FAFC;
        overflow-x: hidden !important;
    }
    
    /* Main container should not restrict fixed children */
    .main {
        overflow: visible !important;
    }

    /* Sidebar - Clean White */
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
        box-shadow: 2px 0 10px rgba(0,0,0,0.02);
    }
    
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
        color: #0284C7 !important; /* Corporate Blue */
    }
    
    [data-testid="stSidebar"] .stMarkdown, [data-testid="stSidebar"] label {
        color: #334155 !important;
    }

    /* Input Widgets - Professional Look */
    .stMultiSelect div[data-baseweb="select"], 
    .stSelectbox div[data-baseweb="select"], 
    .stTextInput input {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #E2E8F0;
        border-radius: 6px;
    }
    
    .stMultiSelect span[data-baseweb="tag"] {
        background-color: #E0F2FE !important; 
        color: #0284C7 !important;
        border: 1px solid #BAE6FD;
    }

    /* Keep Streamlit's default header minimal but visible for sidebar button */
    header[data-testid="stHeader"] {
        background-color: transparent !important;
        backdrop-filter: none !important;
        z-index: 100000 !important;
        transition: transform 0.3s ease-in-out;
    }
    
    /* Auto-hide header on scroll down */
    header[data-testid="stHeader"].header-hidden {
        transform: translateY(-100%);
    }
    
    /* Ensure sidebar toggle button is visible */
    button[kind="header"] {
        z-index: 100001 !important;
    }
    
    /* Header Container - "Asset Health Index" Style */
    .header-container {
        background-color: #169BAE; 
        color: white;
        height: 80px; 
        
        /* FIXED POSITIONING - Sticky at top - Always on top */
        position: fixed !important;
        top: 3rem !important;
        left: 0 !important;
        right: 0 !important;
        width: 100% !important;
        
        padding-left: 0;
        padding-right: 0; 
        
        margin-bottom: 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        overflow: hidden;
        z-index: 99999 !important;
        
        /* Smooth transition for auto-hide effect */
        transition: transform 0.3s ease-in-out, opacity 0.3s ease-in-out;
    }
    
    /* Header hidden state - slides up */
    .header-container.header-hidden {
        transform: translateY(-100%);
        opacity: 0;
    }

    /* Responsive adjustment */
    @media (max-width: 50rem) {
        .header-container {
            padding-left: 0;
        }
    }

    /* Left side: Title */
    .header-title-wrapper {
        background-color: #169BAE; 
        height: 100%;
        display: flex;
        align-items: center;
        justify-content: flex-end; 
        padding-left: 2rem;
        padding-right: 1rem;
        flex: 1;
    }
    
    .header-title {
        font-family: 'Poppins', sans-serif !important;
        font-size: 1.5rem; 
        font-weight: 700; 
        letter-spacing: 1.5px; 
        text-transform: uppercase;
        margin: 0;
        color: #ffffff !important;
        white-space: nowrap;
        text-align: center;
        line-height: 1.2;
    }

    /* Right side container */
    .header-right {
        display: flex;
        height: 100%;
        position: relative;
        align-items: center;
        background-color: transparent; 
    }
    
    /* The slash image container */
    .slash-separator {
        height: 100%;
        width: auto;
        display: flex; 
        align-items: center;
        margin-right: -1px;
    }
    
    .slash-img {
        height: 80px; 
        width: auto;
        display: block;
    }

    .logo-area {
        height: 100%;
        background-color: white;
        display: flex;
        align-items: center;
        justify-content: center;
        padding-right: 3.5rem; 
        padding-left: 2rem;
        gap: 30px; 
        min-width: 200px;
    }
    
    .logo-img {
        height: auto; 
        width: auto;
        object-fit: contain;
        max-height: 85px;
    }
    
    /* Metric Cards - Clean & Professional */
    .metric-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px 0 rgba(0, 0, 0, 0.03); 
        min-height: 140px; 
        display: flex;
        flex-direction: column;
        justify-content: center;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-box:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
    }

    /* Card Status Indicators */
    .metric-box.safe { border-left: 4px solid #0284C7; } /* A: Blue */
    .metric-box.critical { border-left: 4px solid #EF4444; } /* B: Red */
    .metric-box.warning { border-left: 4px solid #F59E0B; } /* C: Orange */
    .metric-box.uprating { border-left: 4px solid #22C55E; } /* D: Green */

    .metric-label { 
        font-size: 0.875rem; 
        color: #64748B !important; 
        text-transform: uppercase; 
        letter-spacing: 0.05em;
        margin-bottom: 8px; 
        font-weight: 600; 
    }
    
    .metric-value { 
        font-size: 2.25rem; 
        font-weight: 700; 
        color: #0F172A !important; 
        line-height: 1.2;
    }
    
    .metric-sub {
        font-size: 0.875rem;
        color: #334155;
        margin-top: 4px;
    }
    
    /* Content Cards / Chart Containers */
    .chart-box {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05); /* Soft shadow */
        padding: 24px; 
        margin-bottom: 24px;
    }
    
    .chart-title {
        color: #0F172A !important;
        font-size: 1.125rem;
        font-weight: 600;
        border-bottom: 1px solid #F1F5F9;
        padding-bottom: 12px;
        margin-bottom: 16px;
    }
    
    /* DataTables Overrides - Professional PLN Theme */
    div[data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
    }

    /* Target the table header specifically for "PLN Theme Mix" */
    div[data-testid="stDataFrame"] div[role="columnheader"] {
        background-color: #0284C7 !important; /* PLN Blue Primary */
        color: #FFFFFF !important;            /* White Text */
        font-weight: 700 !important;
        border-bottom: 2px solid #0369a1;
    }
    
    /* Target the table cells */
    div[data-testid="stDataFrame"] div[role="gridcell"] {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border-bottom: 1px solid #F1F5F9;
    }
    
    /* Fix Streamlit widgets contrast */
    div[data-testid="stExpander"] {
        background-color: #FFFFFF !important;
        color: #0F172A !important;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    /* Ensure summary table is also light */
    .stDataFrame {
         background-color: white !important;
    }
    
    .stApp > header { background-color: transparent !important; }
    
    /* Push main content down to account for fixed header */
    .main .block-container {
        padding-top: 140px !important; /* 3rem (48px) Streamlit header + 80px custom header + 12px margin */
    }
    
    /* Remove any scrollbar ugliness */
    ::-webkit-scrollbar-track { background: #F1F5F9; }
    ::-webkit-scrollbar-thumb { background: #CBD5E1; border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: #94A3B8; }
    
    /* FIX FOR DROPDOWN / POPOVER Z-INDEX & DIRECTION ISSUES */
    /* Ensure dropdowns appear above the fixed header */
    div[data-baseweb="popover"] {
        z-index: 200000 !important;
    }
    
    /* Limit menu height to help it fit within the viewport and potentially prefer opening downwards */
    /* Limit menu height to help it fit within the viewport and potentially prefer opening downwards */
    ul[data-baseweb="menu"] {
        max-height: 200px !important;
    }
    
    /* --- NEW SIDEBAR STYLING --- */
    /* Profile Card */
    .sidebar-user-card {
        background-color: #F8FAFC;
        padding: 1.25rem;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        margin-bottom: 2rem;
        text-align: center;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    .user-avatar {
        width: 48px;
        height: 48px;
        background-color: #E0F2FE;
        color: #0284C7;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.5rem;
        margin: 0 auto 0.75rem auto;
    }
    
    .user-name {
        font-weight: 700;
        color: #1E293B;
        font-size: 0.95rem;
        margin-bottom: 0.25rem;
    }
    
    .user-role {
        font-size: 0.75rem;
        color: #64748B;
        margin-bottom: 1rem;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    
    /* Sidebar Headers */
    .sidebar-section-header {
        font-size: 0.7rem;
        text-transform: uppercase;
        color: #94A3B8;
        font-weight: 700;
        letter-spacing: 0.1em;
        margin-top: 2rem;
        margin-bottom: 0.75rem;
        padding-left: 0.25rem;
    }
    
    .sidebar-divider {
        height: 1px;
        background-color: #F1F5F9;
        margin: 1.5rem 0;
        border: none;
    }
    
    /* Adjust Streamlit Sidebar spacing */
    section[data-testid="stSidebar"] .block-container {
        padding-left: 1.5rem !important;
        padding-right: 1.5rem !important;
    }
</style>

<script>
    // Force header to be outside Streamlit container and append to body
    document.addEventListener('DOMContentLoaded', function() {
        setTimeout(function() {
            const header = document.querySelector('.header-container');
            if (header && header.parentElement) {
                // Move header to body if not already there
                if (header.parentElement.tagName !== 'BODY') {
                    document.body.appendChild(header);
                }
                // Ensure fixed positioning is applied
                header.style.position = 'fixed';
                header.style.top = '3rem';
                header.style.left = '0';
                header.style.right = '0';
                header.style.width = '100%';
                header.style.zIndex = '99999';
            }
        }, 100);
    });
    
    // Also run on Streamlit rerun
    window.addEventListener('load', function() {
        setTimeout(function() {
            const header = document.querySelector('.header-container');
            if (header) {
                if (header.parentElement && header.parentElement.tagName !== 'BODY') {
                    document.body.appendChild(header);
                }
                header.style.position = 'fixed';
                header.style.top = '3rem';
                header.style.left = '0';
                header.style.right = '0';
                header.style.width = '100%';
                header.style.zIndex = '99999';
            }
        }, 200);
    });
    
    // Auto-hide header on scroll down, show on scroll up
    let lastScrollTop = 0;
    let scrollThreshold = 10; // Minimum scroll distance to trigger hide/show
    
    window.addEventListener('scroll', function() {
        const header = document.querySelector('.header-container');
        const streamlitHeader = document.querySelector('header[data-testid="stHeader"]');
        const currentScroll = window.pageYOffset || document.documentElement.scrollTop;
        
        // Prevent negative values on bounce scroll (mobile)
        if (currentScroll < 0) return;
        
        // Check if scrolled enough to trigger effect
        if (Math.abs(currentScroll - lastScrollTop) < scrollThreshold) return;
        
        if (currentScroll > lastScrollTop && currentScroll > 100) {
            // Scrolling DOWN & past threshold - hide header
            if (header) header.classList.add('header-hidden');
            if (streamlitHeader) streamlitHeader.classList.add('header-hidden');
        } else {
            // Scrolling UP - show header
            if (header) header.classList.remove('header-hidden');
            if (streamlitHeader) streamlitHeader.classList.remove('header-hidden');
        }
        
        lastScrollTop = currentScroll;
    });
</script>
""", unsafe_allow_html=True)

# --- Data Loading ---
import concurrent.futures

# --- Data Loading ---
def _fetch_data_raw(gid):
    """Raw logic to fetch data without cache (helper for threading)"""
    csv_url = f"https://docs.google.com/spreadsheets/d/1dzUXzW7xo9cmRu5NWtJ_xv9kbILQ3osGIVBUOzH6pBA/export?format=csv&gid={gid}"
    try:
        # Read raw first to find header
        df_raw = pd.read_csv(csv_url, header=None)
        
        # Find header row with robust detection
        header_row_idx = -1
        # Keywords to identify header row (case-insensitive partial match)
        keywords = ['UPT', 'Gardu Induk', 'Bay', 'Merk', 'Tipe', 'No Seri', 'Tahun Buat', 'Thn Buat', 'Lokasi', 'GI', 'Ultg']
        
        for i in range(min(25, len(df_raw))): # Scan first 25 rows
            row_values = [str(x).lower() for x in df_raw.iloc[i].tolist()]
            # Count matches
            matches = 0
            for k in keywords:
                if any(k.lower() in val for val in row_values):
                    matches += 1
            
            # If we find at least 2 keywords, assume this is header
            if matches >= 2:
                header_row_idx = i
                break
        
        if header_row_idx != -1:
            # Set header
            df = pd.read_csv(csv_url, header=header_row_idx)
        else:
            # Fallback
            df = pd.read_csv(csv_url, header=0)

        # Remove completely empty rows
        df.dropna(how='all', inplace=True)

        # Filter based on FIRST COLUMN as requested (Use Column 1 as patokan)
        if not df.empty:
            first_col = df.columns[0]
            # Drop rows where the first column is empty/NaN
            df.dropna(subset=[first_col], inplace=True)

        # Preserve rows with missing UPT/Gardu Induk by filling them instead of dropping
        if 'UPT' in df.columns:
            df['UPT'] = df['UPT'].fillna('Unknown')
            # Convert to string to ensure consistent type
            df['UPT'] = df['UPT'].astype(str)
            
        if 'Gardu Induk' in df.columns:
            df['Gardu Induk'] = df['Gardu Induk'].fillna('Unknown')
            
        # Clean column names - remove extra spaces
        df.columns = df.columns.astype(str).str.strip()
        
        # Normalize vital column names (Safer approach)
        # Only rename if the target column doesn't exist to avoid duplicates
        upper_cols = [c.upper() for c in df.columns]
        
        if 'AHI' not in df.columns:
            for col in df.columns:
                if 'AHI' in col.upper() or 'HEALTH INDEX' in col.upper():
                    df.rename(columns={col: 'AHI'}, inplace=True)
                    break # Stop after first match
                    
        if 'Tahun Buat' not in df.columns:
            for col in df.columns:
                # Strict check to avoid renaming wrong columns
                c_upper = col.upper()
                if c_upper in ['TAHUN BUAT', 'THN BUAT', 'THN. BUAT', 'TAHUN PEMBUATAN', 'YEAR']: 
                    df.rename(columns={col: 'Tahun Buat'}, inplace=True)
                    break
                
        return df
    except Exception as e:
        return pd.DataFrame()

@st.cache_data(ttl=60)
def load_data(gid="815928826"):
    """Cached wrapper for single sheet"""
    return _fetch_data_raw(gid)

@st.cache_data(ttl=300) # Longer cache for the heavy total load
def load_all_sheets(sheet_map):
    """Fetch all sheets sequentially (safer for Google Sheets rate limits)"""
    all_dfs = []
    
    # Create a progress bar
    progress_text = "Sedang mengambil data seluruh aset..."
    my_bar = st.progress(0, text=progress_text)
    
    total_sheets = len(sheet_map)
    for i, (name, gid_val) in enumerate(sheet_map.items()):
        # Update progress
        my_bar.progress((i + 1) / total_sheets, text=f"Mengambil data {name}...")
        
        # Fetch
        d = _fetch_data_raw(gid_val)
        if not d.empty:
            d['Jenis Aset'] = name
            all_dfs.append(d)
            
        # Small sleep to be gentle
        time.sleep(0.1)
            
    my_bar.empty()
    
    # Combine valid results
    if all_dfs:
        return pd.concat(all_dfs, ignore_index=True)
    return pd.DataFrame()

@st.cache_data(ttl=60)
def load_tier_data():
    """Load coordinate data from 'tier' sheet"""
    # GID for tier sheet (provided by user)
    tier_url = "https://docs.google.com/spreadsheets/d/1WM4zHhysstk2LXlpRM3bgyJ800O47EyCYn5N5jvYXB4/export?format=csv&gid=750587734"
    
    try:
        df_tier = pd.read_csv(tier_url, header=0)
        df_tier.columns = df_tier.columns.str.strip()
        
        # Parse Coord column (format: lat,lon)
        if 'Coord' in df_tier.columns:
            # Split Coord into Latitude and Longitude
            coord_split = df_tier['Coord'].astype(str).str.split(',', expand=True)
            if coord_split.shape[1] >= 2:
                df_tier['Latitude'] = pd.to_numeric(coord_split[0], errors='coerce')
                df_tier['Longitude'] = pd.to_numeric(coord_split[1], errors='coerce')
        
        return df_tier
    except Exception as e:
        st.warning(f"Could not load tier data: {e}")
        return pd.DataFrame()

def merge_with_coordinates(df_main, df_tier):
    """Merge main data with tier coordinates"""
    if df_tier.empty or 'Latitude' not in df_tier.columns:
        return df_main
    
    # Find common column for merging (Gardu Induk or Lv4)
    merge_col = None
    if 'Gardu Induk' in df_main.columns and 'Lv4' in df_tier.columns:
        merge_col = ('Gardu Induk', 'Lv4')
    elif 'Gardu Induk' in df_main.columns and 'Gardu Induk' in df_tier.columns:
        merge_col = ('Gardu Induk', 'Gardu Induk')
    
    if merge_col:
        # Select only needed columns from tier
        tier_coords = df_tier[['Lv4' if 'Lv4' in df_tier.columns else 'Gardu Induk', 'Latitude', 'Longitude']].drop_duplicates()
        tier_coords.columns = [merge_col[1], 'Latitude', 'Longitude']
        
        # Merge
        df_merged = df_main.merge(
            tier_coords,
            left_on=merge_col[0],
            right_on=merge_col[1],
            how='left'
        )
        
        return df_merged
    
    return df_main

# --- Custom CSS/JS Loading Animation ---
# Create a placeholder for the loader
loader_placeholder = st.empty()

# Render animated CSS loader
loader_placeholder.markdown("""
<style>
    .loader-container {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        background-color: #F8FAFC;
        z-index: 999999;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .spinner-box {
        width: 60px;
        height: 60px;
        border: 5px solid #E2E8F0;
        border-top: 5px solid #169BAE;
        border-radius: 50%;
        animation: spin 1s linear infinite;
        margin-bottom: 20px;
        box-shadow: 0 0 15px rgba(22, 155, 174, 0.2);
    }
    
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .loader-text {
        font-size: 1.2rem;
        font-weight: 600;
        color: #0F172A;
        letter-spacing: 0.5px;
        animation: pulse 1.5s ease-in-out infinite;
    }
    
    .loader-subtext {
        font-size: 0.9rem;
        color: #64748B;
        margin-top: 5px;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
</style>
<div class="loader-container">
    <div class="spinner-box"></div>
    <div class="loader-text">Memuat Data Dashboard MTU</div>
    <div class="loader-subtext">Mohon tunggu sebentar (Mengambil Semua Aset)...</div>
</div>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------
# SIDEBAR HEADER & GLOBAL SETTINGS (Placed here to impact Data Loading)
# ------------------------------------------------------------------
with st.sidebar:
    # Reset layout styles when in dashboard mode
    if st.session_state.get('authenticated', False):
        reset_layout_style()

    # --- User Profile Card ---
    # Extract username for display
    user_initial = st.session_state.current_user[0].upper() if st.session_state.current_user else "U"
    username = st.session_state.current_user.split('@')[0] if st.session_state.current_user else "User"
    
    st.markdown(f"""
    <div class="sidebar-user-card">
        <div class="user-avatar">{user_initial}</div>
        <div class="user-name">{username}</div>
        <div class="user-role">PLN Administrator</div>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("Logout", key="logout_btn", use_container_width=True):
        logout()
        
    st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
    
    # --- Navigation Section ---
    st.markdown('<p class="sidebar-section-header">NAVIGASI DATA</p>', unsafe_allow_html=True)

    # Map of Sheet Name to GID
    sheet_map = {
        "PMS": "815928826", 
        "PMT": "999899224",
        "CVT/PT": "2081230629",
        "CT": "923569848",
        "LA": "1259916228",
        "TRAFO": "1983361484",
        "NGR": "1814751962",
        "KAPASITOR": "972866794",
        "REAKTOR": "1257339115"
    }
    
    # Options: Total First as Default
    dropdown_opts = ["Total Seluruh Aset"] + list(sheet_map.keys())
    
    # Modern Collapsible Menu (Expander)
    with st.expander("📂 Pilih Jenis Aset (Sheet)", expanded=False):
        selected_sheet_name = st.radio(
            "Jenis Data:", 
            dropdown_opts, 
            index=0, # Default to Total
            key="global_sheet_selector",
            label_visibility="collapsed"
        )
    
    # st.write("---")

try:
    # Heavy Data Loading Tasks
    df_tier = load_tier_data()
    
    if selected_sheet_name == "Total Seluruh Aset":
        # Load ALL sheets using cached parallel loader
        df = load_all_sheets(sheet_map)
    else:    
        # Load Single Sheet
        current_gid = sheet_map[selected_sheet_name]
        df = load_data(gid=current_gid)
        if not df.empty:
            df['Jenis Aset'] = selected_sheet_name

    if not df.empty and not df_tier.empty:
        df = merge_with_coordinates(df, df_tier)
        
    # Simulate a tiny delay to ensure animation sees "finish" if load is instant (optional)
    # time.sleep(0.5) 
    
finally:
    # Clear the loader once done
    loader_placeholder.empty()

# --- Helpers ---
def clean_year(val):
    try:
        if pd.isna(val): return None
        s = str(val).split('.')[0]
        match = re.search(r'20\d{2}', s)
        if match: return int(match.group(0))
        return None
    except: return None

def parse_date_custom(date_str):
    formats = ['%d %b %Y', '%d/%m/%Y', '%Y-%m-%d', '%d-%b-%y', '%d %B %Y', '%d-%m-%Y']
    for fmt in formats:
        try: return pd.to_datetime(date_str, format=fmt)
        except: continue
    try: return pd.to_datetime(date_str)
    except: return pd.NaT

def classify_age_metrics(row):
    existing = str(row.get('Umur', '')).strip()
    if existing and existing.lower() not in ['nan', 'none', '', '-']:
        return existing
    try:
        thn = clean_year(row.get('Tahun Buat'))
        if thn:
            age = datetime.now().year - thn
            if age > 25: return 'Sangat Tua'
            if age > 15: return 'Tua'
            return 'Muda'
    except: pass
    return 'Sedang (Default)'

def classify_risk_metrics(row):
    existing = str(row.get('Tingkat Resiko', '')).strip()
    if existing and existing.lower() not in ['nan', 'none', '', '-']:
        return existing
    
    tier = str(row.get('Tier Gardu Induk', '')).lower()
    if 'tier 1' in tier: return 'Sangat Tinggi'
    if 'tier 2' in tier: return 'Tinggi'
    if 'tier 3' in tier: return 'Sedang'
    
    tegangan = str(row.get('Tegangan', '')).lower()
    if '500' in tegangan: return 'Sangat Tinggi'
    if '275' in tegangan: return 'Tinggi'
    if '150' in tegangan: return 'Tinggi'
    if '70' in tegangan: return 'Sedang'
    if '20' in tegangan: return 'Sedang'
    
    return 'Sedang (Default)'

def classify_priority(row):
    """
    Klasifikasi Prioritas berdasarkan Tabel 4.1 (Prioritas Penggantian Peralatan Utama Gardu Induk):
    P0 (Diganti segera):
    - Kondisi Teknis Sangat Buruk (AHI >= 5)
    - ATAU Kondisi Teknis Buruk (AHI >= 4) + Umur Sangat Tua + Resiko Sangat Tinggi
    P1 (Diganti maks 1 tahun):
    - Kondisi Teknis Buruk (AHI >= 4) tapi tidak masuk P0
    """
    try:
        ahi = float(row.get('AHI', 0))
        umur_cal = classify_age_metrics(row).lower()
        resiko_cal = classify_risk_metrics(row).lower()
        
        # P0: Kondisi Teknis Sangat Buruk (AHI >= 5)
        if ahi >= 5:
            return 'P0'
        
        # Kondisi Teknis Buruk (AHI >= 4) -> Cek P0 atau P1
        elif ahi >= 4:
            # P0: Kondisi Teknis Buruk + Umur Sangat Tua + Resiko Sangat Tinggi
            if 'sangat tua' in umur_cal and 'sangat tinggi' in resiko_cal:
                return 'P0'
            else:
                # P1: Kondisi Teknis Buruk tapi tidak memenuhi kriteria P0 di atas
                return 'P1'
        
        # P2 atau Normal untuk kondisi yang lebih baik (AHI < 4)
        elif ahi >= 3:
            return 'P2' 
        else:
            return 'Normal'
    except:
        # Fallback: gunakan Prioritas dari spreadsheet jika ada
        return row.get('Prioritas', 'Unknown')

# --- Category Calculation for Dashboard ---
def calculate_categories(df):
    """
    Calculate categories A, B, C, D based on 'Kriteria Usulan' column
    A: Total Usulan (Total baris data)
    B: Anomali (Kriteria Usulan contains 'Anomali')
    C: Obsolete (Kriteria Usulan contains 'Obsolete' or 'Peremajaan')
    D: Uprating (Kriteria Usulan contains 'Uprating')
    """
    if df.empty:
        return 0, 0, 0, 0
    
    # A: Total Usulan
    A = len(df)
    
    # Check if 'Kriteria Usulan' exists
    kriteria_col = None
    if 'Kriteria Usulan' in df.columns:
        kriteria_col = 'Kriteria Usulan'
    elif 'Kriteria Usulan Penggantian' in df.columns:
        kriteria_col = 'Kriteria Usulan Penggantian'
        
    if kriteria_col:
        kriteria_str = df[kriteria_col].astype(str)
        
        # B: Anomali
        B = len(df[kriteria_str.str.contains('Anomali', case=False, na=False, regex=True)])
        
        # C: Obsolete (include Peremajaan)
        C = len(df[kriteria_str.str.contains('Obsolete|Obsolate|Peremajaan', case=False, na=False, regex=True)])
        
        # D: Uprating
        D = len(df[kriteria_str.str.contains('Uprating', case=False, na=False, regex=True)])
    else:
        B, C, D = 0, 0, 0
    
    return A, B, C, D

# --- Helper for AI Chart Insight ---
def get_chart_insight(client, context, chart_type):
    try:
        if chart_type == 'scatter':
            prompt = f"""
            Anda adalah Ahli Aset PLN. Analisa data 'Scatter Plot: Umur vs AHI' berikut:
            {context}
            
            Fokus: Identifikasi anomali 'Premature Failure' (Aset Muda tapi AHI Buruk/Tinggi).
            Berikan 3 poin rekomendasi teknis singkat.
            """
        else: # heatmap
            prompt = f"""
            Anda adalah Ahli Aset PLN. Analisa data 'Risk Matrix' berikut:
            {context}
            
            Fokus: Evaluasi profil risiko portofolio. Apakah mayoritas aset ada di 'Danger Zone' (AHI Buruk + Resiko Tinggi)?
            Berikan kesimpulan risiko sistemik singkat.
            """
            
        chat = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
        )
        return chat.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

# --- Helper for Map Creation ---
def create_mtu_map(df_with_coords):
    """
    Create interactive Folium map with MTU locations
    Color-coded by AHI condition
    """
    # Center map on Indonesia
    m = folium.Map(
        location=[-2.5, 118.0],  # Center of Indonesia
        zoom_start=5,
        tiles='OpenStreetMap'
    )
    
    # Define color mapping based on AHI
    def get_marker_color(ahi):
        try:
            ahi_val = float(ahi)
            if ahi_val >= 5:
                return 'red'  # Sangat Buruk
            elif ahi_val >= 4:
                return 'orange'  # Buruk
            elif ahi_val >= 3:
                return 'yellow'  # Cukup
            else:
                return 'green'  # Baik
        except:
            return 'gray'  # Unknown
    
    # Add markers for each location
    for idx, row in df_with_coords.iterrows():
        try:
            # Get coordinates - try different possible column names
            lat = None
            lon = None
            
            # Try common coordinate column names
            for lat_col in ['Latitude', 'Lat', 'latitude', 'lat', 'LATITUDE']:
                if lat_col in df_with_coords.columns and pd.notna(row.get(lat_col)):
                    lat = float(row[lat_col])
                    break
            
            for lon_col in ['Longitude', 'Lon', 'Long', 'longitude', 'lon', 'LONGITUDE']:
                if lon_col in df_with_coords.columns and pd.notna(row.get(lon_col)):
                    lon = float(row[lon_col])
                    break
            
            # Skip if coordinates not found
            if lat is None or lon is None:
                continue
            
            # Validate coordinates (Indonesia bounds)
            if not (-11 <= lat <= 6 and 95 <= lon <= 141):
                continue
            
            # Get marker color based on AHI
            marker_color = get_marker_color(row.get('AHI', 0))
            
            # Create popup content
            popup_html = f"""
            <div style="font-family: 'Plus Jakarta Sans', sans-serif; min-width: 200px;">
                <h4 style="margin: 0 0 10px 0; color: #169BAE;">{row.get('Gardu Induk', 'N/A')}</h4>
                <table style="width: 100%; font-size: 12px;">
                    <tr><td><b>UPT:</b></td><td>{row.get('UPT', 'N/A')}</td></tr>
                    <tr><td><b>Bay:</b></td><td>{row.get('Bay', 'N/A')}</td></tr>
                    <tr><td><b>AHI:</b></td><td><b style="color: {marker_color};">{row.get('AHI', 'N/A')}</b></td></tr>
                    <tr><td><b>Kriteria:</b></td><td>{row.get('Kriteria Usulan', 'N/A')}</td></tr>
                    <tr><td><b>Tahun Usulan:</b></td><td>{row.get('Tahun Usulan', 'N/A')}</td></tr>
                </table>
            </div>
            """
            
            # Add marker
            folium.Marker(
                location=[lat, lon],
                popup=folium.Popup(popup_html, max_width=300),
                tooltip=f"{row.get('Gardu Induk', 'N/A')} - AHI: {row.get('AHI', 'N/A')}",
            ).add_to(m)
            
        except Exception as e:
            # Skip problematic rows
            continue
    
    return m

# --- Sidebar ---
with st.sidebar:
    # (Header moved to top)
    
    st.markdown('<hr class="sidebar-divider">', unsafe_allow_html=True)
    st.markdown('<p class="sidebar-section-header">FILTER DASHBOARD</p>', unsafe_allow_html=True)
    # st.caption("Monitoring Usulan Penggantian MTU")
    # st.write("---")
    
    # --- Filter Kategori Utama (moved from main content) ---
    # st.markdown("### Filter Kategori Utama")
    nav_filter = st.radio(
        "Pilih Kategori:",
        ["All Data", "Anomali", "Obsolete", "Uprating"],
        horizontal=False,
        key="nav_filter_main"
    )
    
    # Show active filter indicator
    if nav_filter == "Anomali":
        st.info("📊 Menampilkan: **Anomali**")
    elif nav_filter == "Obsolete":
        st.warning("📊 Menampilkan: **Obsolete/Peremajaan**")
    elif nav_filter == "Uprating":
        st.success("📊 Menampilkan: **Uprating**")
    else:
        st.info("📊 Menampilkan: **Semua Data**")
    
    # st.write("---")
    # -------------------------------------------------------
    
    if not df.empty:
        # Calculate Umur and Resiko first (needed for priority calculation)
        if 'AHI' in df.columns:
            df['Umur_Auto'] = df.apply(classify_age_metrics, axis=1)
            df['Resiko_Auto'] = df.apply(classify_risk_metrics, axis=1)
        
        # Use original Prioritas from spreadsheet if exists and valid, otherwise calculate
        if 'Prioritas' in df.columns:
            # Check if Prioritas column has valid values
            prioritas_valid = df['Prioritas'].notna() & (df['Prioritas'].astype(str).str.strip() != '') & (df['Prioritas'].astype(str).str.strip() != 'nan')
            
            if prioritas_valid.any():
                # Use original Prioritas from spreadsheet, but calculate for missing/invalid values
                df['Prioritas_Display'] = df['Prioritas'].copy()
                
                # Calculate for rows with missing/invalid Prioritas
                if 'AHI' in df.columns:
                    missing_mask = ~prioritas_valid
                    if missing_mask.any():
                        df.loc[missing_mask, 'Prioritas_System'] = df.loc[missing_mask].apply(classify_priority, axis=1)
                        df.loc[missing_mask, 'Prioritas_Display'] = df.loc[missing_mask, 'Prioritas_System']
            else:
                # All values are invalid, calculate all
                if 'AHI' in df.columns:
                    df['Prioritas_System'] = df.apply(classify_priority, axis=1)
                    df['Prioritas_Display'] = df['Prioritas_System']
                else:
                    df['Prioritas_Display'] = 'Unknown'
        elif 'AHI' in df.columns:
            # No Prioritas column, calculate all
            df['Prioritas_System'] = df.apply(classify_priority, axis=1)
            df['Prioritas_Display'] = df['Prioritas_System']
        else:
            df['Prioritas_Display'] = 'Unknown'

        # Create 'Prioritas_Finale' that fills empty spreadsheet Priority with System Calculation
        # This is strictly for Data Table and visual consistency
        if 'Prioritas' in df.columns:
            def merge_priority(row):
                orig = str(row['Prioritas']).strip()
                if orig.lower() in ['p0', 'p1', 'p2', 'normal'] and orig != 'nan':
                    return orig
                # If orig is empty/nan/unknown, use system calc
                sys_calc = row.get('Prioritas_System', '')
                if not sys_calc and 'AHI' in row: 
                    return classify_priority(row)
                return sys_calc
            
            # Ensure Prioritas_System exists for all before merging
            if 'Prioritas_System' not in df.columns and 'AHI' in df.columns:
                df['Prioritas_System'] = df.apply(classify_priority, axis=1)
                
            df['Prioritas_Finale'] = df.apply(merge_priority, axis=1)
        elif 'Prioritas_Display' in df.columns:
            df['Prioritas_Finale'] = df['Prioritas_Display']
        else:
             df['Prioritas_Finale'] = 'Unknown'


        # Filter UPT - Dropdown dengan Checkbox
        upt_list = sorted(list(df['UPT'].dropna().unique()))
        if upt_list:
            with st.expander("UPT", expanded=False):
                # Select All checkbox
                select_all_upt = st.checkbox("Pilih Semua UPT", value=True, key="select_all_upt")
                
                # Initialize selected_upt from session state or default to all
                if 'selected_upt' not in st.session_state or select_all_upt:
                    st.session_state['selected_upt'] = upt_list.copy()
                
                selected_upt = []
                for upt in upt_list:
                    # If select_all is checked, all should be checked
                    default_val = select_all_upt or (upt in st.session_state.get('selected_upt', []))
                    if st.checkbox(upt, value=default_val, key=f"upt_{upt}"):
                        selected_upt.append(upt)
                
                # Jika tidak ada yang dipilih, gunakan semua UPT
                if not selected_upt:
                    selected_upt = upt_list
                
                st.session_state['selected_upt'] = selected_upt
                filtered_df = df[df['UPT'].isin(selected_upt)]
        else:
            filtered_df = df
            st.session_state['selected_upt'] = []
            selected_upt = []
        
        # --- Filter Kategori Group (Based on nav_filter radio) ---
        if 'Kriteria Usulan' in df.columns:
            def get_kategori_group(val):
                s = str(val).lower()
                if 'anomali' in s: return 'Anomali'
                if 'obsolete' in s or 'peremajaan' in s or 'obsolate' in s: return 'Obsolete'
                if 'uprating' in s: return 'Uprating'
                return 'Lainnya'
            
            # Create temporary column for filtering
            filtered_df.loc[:, 'Kategori_Group'] = filtered_df['Kriteria Usulan'].apply(get_kategori_group)
            
            # Apply Filter based on 'Pilih Kategori' (nav_filter) selection from top of sidebar
            if nav_filter == "Anomali":
               filtered_df = filtered_df[filtered_df['Kategori_Group'] == 'Anomali']
            elif nav_filter == "Obsolete":
               filtered_df = filtered_df[filtered_df['Kategori_Group'] == 'Obsolete']
            elif nav_filter == "Uprating":
               filtered_df = filtered_df[filtered_df['Kategori_Group'] == 'Uprating']
            # If "All Data", do nothing (keep all)
        # -----------------------------------------------------------
        
        # Simpan filtered_df sebelum filter Kriteria (yg detail)/Tahun untuk perhitungan per UPT
        filtered_df_before_criteria = filtered_df.copy()
        
        # Filter Kriteria Usulan - REMOVED as per user request
        st.session_state['selected_kriteria'] = []
        
        # Filter Tahun Usulan - Dropdown dengan Checkbox
        # IMPORTANT: Get tahun list from ALL selected UPTs, not just filtered_df
        plan_cols = [c for c in df.columns if 'tahun usulan' in c.lower() or 'rencana tahun' in c.lower()]
        plan_col = plan_cols[0] if plan_cols else None
        if plan_col and not df.empty:
            # Get tahun from all data for selected UPTs (before any other filters)
            if selected_upt:
                df_selected_upts = df[df['UPT'].isin(selected_upt)].copy()
            else:
                df_selected_upts = df.copy()
            
            # Create Clean_Year_Plan untuk semua data UPT yang dipilih
            df_selected_upts['Clean_Year_Plan'] = df_selected_upts[plan_col].apply(clean_year)
            available_years = sorted([y for y in df_selected_upts['Clean_Year_Plan'].dropna().unique() if y is not None])
            
            if available_years:
                with st.expander("Tahun Usulan", expanded=False):
                    # Select All checkbox
                    select_all_years = st.checkbox("Pilih Semua Tahun", value=True, key="select_all_years")
                    
                    if 'selected_years' not in st.session_state or select_all_years:
                        st.session_state['selected_years'] = available_years.copy()
                    
                    selected_years = []
                    for year in available_years:
                        default_val = select_all_years or (year in st.session_state.get('selected_years', []))
                        if st.checkbox(str(year), value=default_val, key=f"year_{year}"):
                            selected_years.append(year)
                    
                    # Jika tidak ada yang dipilih, gunakan semua tahun
                    if not selected_years:
                        selected_years = available_years
                    
                    st.session_state['selected_years'] = selected_years
                # Apply to filtered_df
                # Handle NaN/None values - include them if they exist
                if plan_col in filtered_df.columns:
                    filtered_df['Clean_Year_Plan'] = filtered_df[plan_col].apply(clean_year)
                    # Filter: include rows where Clean_Year_Plan is in selected_years OR is NaN/None
                    mask = filtered_df['Clean_Year_Plan'].isin(selected_years) | filtered_df['Clean_Year_Plan'].isna()
                    filtered_df = filtered_df[mask]
            else:
                st.session_state['selected_years'] = []
                if plan_col in filtered_df.columns:
                    filtered_df['Clean_Year_Plan'] = filtered_df[plan_col].apply(clean_year)
                else:
                    filtered_df['Clean_Year_Plan'] = None
        else:
            filtered_df['Clean_Year_Plan'] = None
            st.session_state['selected_years'] = []
        
        # Filter Tahun Disetujui - Dropdown dengan Checkbox
        # Prioritize known column names
        approval_col = None
        # Potential column names for Approved Year
        target_cols = ['Tahun Usulan Disetujui', 'Tahun Disetujui', 'Thn Disetujui', 'Tahun Persetujuan', 'Tahun Penetapan', 'Year Approved']
        
        # 1. Try exact matches from our list
        for col in target_cols:
            if col in df.columns:
                approval_col = col
                break
        
        # 2. Fallback: search for keywords if specific name not found
        if not approval_col:
            keywords = ['disetujui', 'persetujuan', 'approved', 'penetapan']
            for kw in keywords:
                 matches = [c for c in df.columns if kw in c.lower()]
                 if matches:
                     approval_col = matches[0]
                     break
        
        if approval_col and not df.empty:
            # Get tahun disetujui from all data for selected UPTs (before any other filters)
            if selected_upt:
                df_selected_upts_approval = df[df['UPT'].isin(selected_upt)].copy()
            else:
                df_selected_upts_approval = df.copy()
            
            # Extract year
            df_selected_upts_approval['Clean_Year_Approval'] = df_selected_upts_approval[approval_col].apply(clean_year)
            available_approval_years = sorted([y for y in df_selected_upts_approval['Clean_Year_Approval'].dropna().unique() if y is not None])
            
            # Also create for filtered_df_before_criteria for summary calculations
            if 'Clean_Year_Approval' not in filtered_df_before_criteria.columns and approval_col in filtered_df_before_criteria.columns:
                filtered_df_before_criteria['Clean_Year_Approval'] = filtered_df_before_criteria[approval_col].apply(clean_year)
            
            if available_approval_years:
                with st.expander("Tahun Disetujui", expanded=False):
                    st.caption(f"Berdasarkan kolom: {approval_col}")
                    # Select All checkbox
                    select_all_approval = st.checkbox("Pilih Semua Tahun Disetujui", value=True, key="select_all_approval")
                    
                    if 'selected_approval_years' not in st.session_state or select_all_approval:
                        st.session_state['selected_approval_years'] = available_approval_years.copy()
                    
                    selected_approval_years = []
                    for year in available_approval_years:
                        default_val = select_all_approval or (year in st.session_state.get('selected_approval_years', []))
                        if st.checkbox(f"{int(year)}", value=default_val, key=f"approval_{year}"):
                            selected_approval_years.append(year)
                    
                    # Jika tidak ada yang dipilih, gunakan semua tahun
                    if not selected_approval_years:
                        selected_approval_years = available_approval_years
                    
                    st.session_state['selected_approval_years'] = selected_approval_years
                
                # Apply to filtered_df
                if approval_col in filtered_df.columns:
                    filtered_df['Clean_Year_Approval'] = filtered_df[approval_col].apply(clean_year)
                    # Handle NaN/None values - include them if they exist
                    mask = filtered_df['Clean_Year_Approval'].isin(selected_approval_years) | filtered_df['Clean_Year_Approval'].isna()
                    filtered_df = filtered_df[mask]
            else:
                # No data in column - show empty expander
                st.session_state['selected_approval_years'] = []
        else:
            # Column not found - filter won't appear
            filtered_df['Clean_Year_Approval'] = None
            st.session_state['selected_approval_years'] = []
            
        
        # st.write("---")
        # Removed Filter Tambahan as per user request

            
        st.caption(f"Menampilkan {len(filtered_df)} usulan")
        
        # st.write("---")
        with st.expander("Info Kategori & Prioritas"):
            st.markdown("""
            **Kategori (Berdasarkan Kolom Kriteria Usulan):**
            - **A (Jumlah Usulan)**: Total semua data usulan
            - **B (Anomali)**: Kriteria 'Anomali'
            - **C (Obsolete)**: Kriteria 'Obsolete' atau 'Peremajaan'
            - **D (Uprating)**: Kriteria 'Uprating'
            
            
            **Logika Prioritas (Tabel 4.1):**
            - **P0** (Diganti segera):
              - Kondisi Teknis Sangat Buruk (AHI ≥ 5)
              - ATAU Kondisi Teknis Buruk (AHI ≥ 4) + Umur Sangat Tua + Resiko Sangat Tinggi
            - **P1** (Diganti maks 1 tahun):
              - Kondisi Teknis Buruk (AHI ≥ 4) tapi tidak masuk P0
            
            *Catatan: Prioritas akan otomatis dihitung (P0/P1) jika kolom Prioritas di data kosong.*
            """)

    else:
        filtered_df = pd.DataFrame()
        
    # st.write("---")
    if st.button("Reload Data", type="primary"):
        st.cache_data.clear()
        st.rerun()



# --- Floating Chat Interface ---
if "show_chat" not in st.session_state:
    st.session_state.show_chat = False

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "waiting_for_ai" not in st.session_state:
    st.session_state.waiting_for_ai = False

# CSS for Floating Chat
st.markdown("""
<style>
    /* Floating Button */
    .floating-chat-btn-container {
        position: fixed;
        bottom: 30px;
        right: 30px;
        z-index: 99999;
    }
    
    /* Chat Window Container */
    .floating-chat-window {
        position: fixed;
        bottom: 90px;
        right: 30px;
        width: 350px;
        height: 500px;
        background-color: #ffffff;
        border-radius: 16px;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.15), 0 2px 4px rgba(0, 0, 0, 0.1);
        z-index: 99998;
        display: flex;
        flex-direction: column;
        border: 1px solid #e1e4e8;
        overflow: hidden;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Header */
    .chat-header {
        background: linear-gradient(135deg, #0284C7 0%, #0369a1 100%);
        padding: 16px;
        color: white;
        font-weight: 600;
        display: flex;
        align-items: center;
        justify-content: space-between;
        border-bottom: 1px solid rgba(255,255,255,0.1);
    }
    
    /* Chat Area */
    .chat-body {
        flex: 1;
        padding: 16px;
        overflow-y: auto;
        background-color: #f8f9fa;
        display: flex;
        flex-direction: column;
        gap: 12px;
    }
    
    /* Input Area */
    .chat-footer {
        padding: 12px;
        background-color: white;
        border-top: 1px solid #e1e4e8;
    }
    
    /* Message Bubbles */
    .chat-bubble-user {
        background-color: #0284C7;
        color: white;
        padding: 10px 14px;
        border-radius: 12px 12px 2px 12px;
        align-self: flex-end;
        max-width: 85%;
        font-size: 0.9rem;
        line-height: 1.5;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }
    
    .chat-bubble-ai {
        background-color: white;
        color: #1f2937;
        padding: 10px 14px;
        border-radius: 12px 12px 12px 2px;
        align-self: flex-start;
        max-width: 90%;
        font-size: 0.9rem;
        line-height: 1.5;
        border: 1px solid #e5e7eb;
        box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    }
    
    /* Hide Streamlit elements inside container if possible */
    div[data-testid="stVerticalBlock"] > div.element-container {
        width: 100%;
    }
    
    /* Ensure the button container is visible */
    div[data-testid="stVerticalBlock"] > div:has(div.floating-chat-btn-container) {
        position: fixed;
        bottom: 30px;
        right: 30px;
        z-index: 100002;
        width: auto !important;
    }
</style>
""", unsafe_allow_html=True)

# 1. The Floating Button logic
# Since we can't easily style a standard st.button to float exactly without wrapper quirks, 
# we use a workaround: A standard button that we position via CSS is hard. 
# Instead, we put it in the sidebar (hidden) and use JS triggers OR 
# we rely on 'st.button' normally but it might be in the flow.
# BETTER: Use a col in the main flow that is empty? No.
# WE WILL USE A BOTTOM CONTAINER workaround.

# Actually, let's keep it simple: Render the button at the very bottom of the script, 
# but wrap it in a div that CSS moves to fixed position.

with st.container():
    st.markdown('<div class="floating-chat-btn-container">', unsafe_allow_html=True)
    
    # Toggle Logic
    # Unicode bubble: 💬
    btn_label = "✖️" if st.session_state.show_chat else "💬"
    # btn_type = "secondary" if st.session_state.show_chat else "primary"
    # Use primary for both to keep it visible/bold
    
    if st.button(btn_label, key="float_chat_toggle", type="primary", use_container_width=False):
        st.session_state.show_chat = not st.session_state.show_chat
        st.rerun()
        
    st.markdown('</div>', unsafe_allow_html=True)

# 2. The Chat Window Overlay
if st.session_state.show_chat:
    # We define a container for the window content
    # Note: Streamlit widgets (inputs) inside here need to be careful.
    
    # We construct the HTML for the history to "Wow" the user with custom CSS bubbles
    history_html = ""
    if not st.session_state.chat_history:
        history_html += """<div class="chat-bubble-ai">
👋 Halo! Saya AI Assistant Dashboard MTU.<br>
Saya bisa bantu menganalisa data anomali, prioritas, atau statistik.<br>
Tanya saja: "Ada berapa gardu yang risk tinggi?"
</div>"""
    
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            history_html += f'<div class="chat-bubble-user">{msg["content"]}</div>'
        else:
            # Basic markdown to html conversion (simple)
            content = msg["content"].replace("\n", "<br>").replace("**", "<b>").replace("*", "<i>")
            history_html += f'<div class="chat-bubble-ai">{content}</div>'

    # If waiting for AI, show typing indicator
    if st.session_state.waiting_for_ai:
        history_html += """
        <div class="chat-bubble-ai typing-indicator">
            <span></span><span></span><span></span>
        </div>
        """


    # Render the Window Frame using components.html to isolate CSS/HTML preventing markdown leakage
    
    # Needs to include the styles again inside the component since it's an iframe
    chat_styles = """
    <style>
        .floating-chat-window {
            width: 100%;
            height: 100%;
            background-color: #ffffff;
            opacity: 1;
            z-index: 999999;
            position: relative;
            display: flex;
            flex-direction: column;
            overflow: hidden;
            font-family: 'Plus Jakarta Sans', sans-serif;
            color: #1f2937;
        }
        
        .chat-header {
            background: linear-gradient(135deg, #0284C7 0%, #0369a1 100%);
            padding: 16px;
            color: white;
            font-weight: 600;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid rgba(255,255,255,0.1);
        }
        
        .chat-body {
            flex: 1;
            padding: 16px;
            padding-bottom: 150px; /* EXTRA Space for the input form */
            overflow-y: auto;
            background-color: #f8f9fa;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }
        
        .chat-bubble-user {
            background-color: #0284C7;
            color: white;
            padding: 10px 14px;
            border-radius: 12px 12px 2px 12px;
            align-self: flex-end;
            max-width: 85%;
            font-size: 0.9rem;
            line-height: 1.5;
            box-shadow: 0 1px 2px rgba(0,0,0,0.1);
        }
    
        .chat-bubble-ai {
            background-color: #ffffff;
            color: #1f2937;
            padding: 10px 14px;
            border-radius: 12px 12px 12px 2px;
            align-self: flex-start;
            max-width: 90%;
            font-size: 0.9rem;
            line-height: 1.5;
            border: 1px solid #e5e7eb;
            box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        }

        /* Typing Indicator */
        .typing-indicator span {
            display: inline-block;
            width: 6px;
            height: 6px;
            background-color: #94a3b8;
            border-radius: 50%;
            animation: typing 1s infinite ease-in-out;
            margin: 0 2px;
        }
        
        .typing-indicator span:nth-child(1) { animation-delay: 0s; }
        .typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
        .typing-indicator span:nth-child(3) { animation-delay: 0.4s; }
        
        @keyframes typing {
            0% { transform: translateY(0); opacity: 0.6; }
            50% { transform: translateY(-4px); opacity: 1; }
            100% { transform: translateY(0); opacity: 0.6; }
        }
    </style>
    """
    
    chat_window_html = f"""
<div class="floating-chat-window">
    <div class="chat-header">
        <span>🤖 PLN AI Assistant (Beta)</span>
    </div>
    <div class="chat-body" id="chat-body-scroll">
        {history_html}
        <div style="height: 100px; width: 100%; flex-shrink: 0;"></div>
    </div>
    <!-- Footer area handled by Streamlit -->
</div>
"""
    st.markdown(chat_window_html, unsafe_allow_html=True)
    
    # Now we need the Input form. 
    # To place it "inside" the floating window visually, we need to use CSS to move this specific form/container 
    # into the .floating-chat-window area.
    # This is TRICKY. 
    
    # Easier alternative: Just render the chat interaction in the sidebar if clicked? No user refused that.
    
    # Strategy: 
    # Use a Dialog (st.experimental_dialog) if available, it centers though.
    # Let's try `st.chat_input` but realize it might stick to main bottom.
    
    # Let's try `st.text_input` in a container that we hack-move with CSS.
    
    with st.container():
        st.markdown("""
        <style>
            /* Target the specific container for input */
            div[data-testid="stVerticalBlock"] > div:has(div.floating-input-marker) {
                position: fixed;
                bottom: 90px;
                right: 30px;
                width: 350px;
                z-index: 100000;
                background-color: #ffffff !important;
                border-radius: 0 0 16px 16px; 
                border-top: 1px solid #e1e4e8;
                padding-bottom: 10px;
            }
            .stTextInput input {
                background-color: #ffffff !important;
            }
        </style>
        <div class="floating-input-marker"></div>
        """, unsafe_allow_html=True)
        
        # Input Form
        with st.form(key="chat_form", clear_on_submit=True):
            user_input = st.text_input("Ketik pesan...", placeholder="Tanya tentang data...", key="float_input", label_visibility="collapsed")
            cols_btn = st.columns([4,1])
            with cols_btn[1]:
                sent = st.form_submit_button("➤")
        
        if sent and user_input:
            # 1. Append User Message
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            # 2. Set Waiting Flag
            st.session_state.waiting_for_ai = True
            # 3. Rerun to Render Typing Indicator
            st.rerun()

    # --- AI Processing Logic (Run ONLY if waiting) ---
    if st.session_state.waiting_for_ai:
        # Call Groq
        # SECURE HANDLING: Get API Key from Secrets or Env Var
        # Do NOT hardcode keys in public repos
        api_key = None
        try:
            api_key = st.secrets.get("GROQ_API_KEY")
        except:
            api_key = os.environ.get("GROQ_API_KEY")
            
        # Fallback for local testing if secrets not set up (Empty string to prevent error but wont work)
        if not api_key:
             # Try nested generic access for local toml
             try:
                 api_key = st.secrets["general"]["GROQ_API_KEY"]
             except:
                 pass
        
        try:
            if api_key:
                client = Groq(api_key=api_key)
                
                # Context Calculation
                if 'filtered_df' in locals() and not filtered_df.empty:
                    calc_A = len(filtered_df)
                    calc_B = len(filtered_df[filtered_df['Kriteria Usulan'].str.contains('Anomali', case=False, na=False)]) if 'Kriteria Usulan' in filtered_df.columns else 0
                    calc_C = len(filtered_df[filtered_df['Kriteria Usulan'].str.contains('Obsolete|Peremajaan', case=False, na=False)]) if 'Kriteria Usulan' in filtered_df.columns else 0
                    calc_D = len(filtered_df[filtered_df['Kriteria Usulan'].str.contains('Uprating', case=False, na=False)]) if 'Kriteria Usulan' in filtered_df.columns else 0
                else:
                    calc_A = calc_B = calc_C = calc_D = 0

                ctx_A, ctx_B, ctx_C, ctx_D = calc_A, calc_B, calc_C, calc_D
                p0_info = len(filtered_df[filtered_df['Prioritas_Finale'] == 'P0']) if 'filtered_df' in locals() and 'Prioritas_Finale' in filtered_df.columns else 0
                p1_info = len(filtered_df[filtered_df['Prioritas_Finale'] == 'P1']) if 'filtered_df' in locals() and 'Prioritas_Finale' in filtered_df.columns else 0
                
                # Prepare detailed data for context (Limit to avoid token overflow, e.g., top 100 rows)
                data_detail_str = ""
                if 'filtered_df' in locals() and not filtered_df.empty:
                    # Select essential columns to keep text size manageable
                    cols_to_include = ['UPT', 'Gardu Induk', 'Bay', 'Merk', 'Tipe', 'No Seri', 'Tahun Buat', 'Kriteria Usulan', 'Prioritas_Finale']
                    # Filter only existing columns
                    existing_cols = [c for c in cols_to_include if c in filtered_df.columns]
                    
                    if existing_cols:
                        df_subset = filtered_df[existing_cols].head(100) # Limit to 100 items for context
                        data_detail_str = df_subset.to_csv(index=False, sep=';')
                
                context = f"""
                Data Dashboard MTU PLN Terkini:
                - Total Usulan Terfilter: {ctx_A} item
                - Kategori A (Jumlah Total): {ctx_A}
                - Kategori B (Anomali): {ctx_B}
                - Kategori C (Obsolete/Peremajaan): {ctx_C}
                - Kategori D (Uprating): {ctx_D}
                - Prioritas P0 (Segera/Kritis): {p0_info}
                - Prioritas P1 (Mendesak <1thn): {p1_info}
                
                Detail Data Usulan (Sampel max 100 data teratas):
                {data_detail_str}
                
                User sedang melihat data ini. Jawablah pertanyaan user seputar data ini.
                Jika user bertanya hal umum, jawab seperti ChatGPT biasa namun tetap dengan persona Profesional PLN.
                """
                
                # IMPORTANT: Re-sanitize history here to be sure
                # The issue before was potentially Context Variable Scope.
                # We are safe here because we reconstructed 'context' right above.
                
                msgs = [
                    {"role": "system", "content": f"Anda adalah AI Assistant Ahli Manajemen Aset PLN. {context}"},
                    *st.session_state.chat_history
                ]
                
                chat_completion = client.chat.completions.create(
                    messages=msgs,
                    model="llama-3.3-70b-versatile",
                )
                reply = chat_completion.choices[0].message.content
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
            else:
                st.session_state.chat_history.append({"role": "assistant", "content": "⚠️ API Key Groq belum disetting di Environment Variable."})
        except Exception as e:
            st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {str(e)}"})
            
        # 4. Turn off waiting and rerun to show result
        st.session_state.waiting_for_ai = False
        st.rerun()

# --- Main Content ---

if filtered_df.empty:
    st.warning("No Data Available. Please check connection or filters.")
else:
    # Header Title with Custom Design
    # Function to load local image as base64
    def get_img_as_base64(file_path):
        with open(file_path, "rb") as f:
            data = f.read()
            return base64.b64encode(data).decode('utf-8').strip()

    # Define PLN Logo path
    pln_path = "assets/pln.jpg"
    if os.path.exists(pln_path):
        pln_base64 = get_img_as_base64(pln_path)
        pln_logo = f"data:image/jpeg;base64,{pln_base64}"
    else:
        pln_logo = "https://upload.wikimedia.org/wikipedia/commons/2/20/Logo_PLN.png"

    # Determine Separator/Slash (Garis) Source
    garis_path = "assets/garis2.png"
    if os.path.exists(garis_path):
        garis_base64 = get_img_as_base64(garis_path)
        slash_img_src = f"data:image/png;base64,{garis_base64}"
    else:
        # Fallback for separator
        slash_img_src = "https://cdn-icons-png.flaticon.com/512/9312/9312231.png"

    # Determine Danantara Logo Source
    danantara_path = "assets/danantara1.jpg"
    if os.path.exists(danantara_path):
        danantara_base64 = get_img_as_base64(danantara_path)
        danantara_logo = f"data:image/jpeg;base64,{danantara_base64}"
    else:
        # Fallback using a generic logo or placeholder if local file missing
        danantara_logo = "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9e/Plus_symbol.svg/1200px-Plus_symbol.svg.png" 

    # Header HTML - Using components.html for TRUE fixed positioning outside Streamlit container
    # This ensures position: fixed works relative to viewport, not parent container
    header_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800;900&display=swap" rel="stylesheet">
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                margin: 0;
                padding: 0;
                overflow: hidden;
            }}
            
            .header-container {{
                background-color: #169BAE;
                color: white;
                height: 80px;
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                width: 100%;
                display: flex;
                align-items: center;
                justify-content: space-between;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                z-index: 99999;
            }}
            
            .header-title-wrapper {{
                background-color: #169BAE;
                height: 100%;
                display: flex;
                align-items: center;
                justify-content: flex-end;
                padding-left: 2rem;
                padding-right: 1rem;
                flex: 1;
            }}
            
            .header-title {{
                font-family: 'Poppins', sans-serif;
                font-size: 1.2rem;
                font-weight: 700;
                letter-spacing: 1.5px;
                text-transform: uppercase;
                color: #ffffff;
                white-space: nowrap;
                text-align: center;
            }}
            
            .header-right {{
                display: flex;
                height: 100%;
                align-items: center;
            }}
            
            .slash-separator {{
                height: 100%;
                display: flex;
                align-items: center;
                margin-right: -2px;
            }}
            
            .slash-img {{
                height: 80px;
                width: auto;
            }}
            
            .logo-area {{
                height: 100%;
                background-color: white;
                display: flex;
                align-items: center;
                justify-content: center;
                padding-right: 3.5rem;
                padding-left: 2rem;
                gap: 30px;
            }}
            
            .logo-img {{
                height: auto;
                width: auto;
                object-fit: contain;
                max-height: 85px;
            }}
        </style>
    </head>
    <body>
        <div class="header-container">
            <div class="header-title-wrapper">
                <div class="header-title">MONITORING USULAN PENGGANTIAN MTU</div>
            </div>
            <div class="header-right">
                <div class="slash-separator">
                    <img src="{slash_img_src}" class="slash-img">
                </div>
                <div class="logo-area">
                    <img src="{danantara_logo}" class="logo-img" title="Danantara Logo" style="height: 75px;">
                    <img src="{pln_logo}" class="logo-img" title="PLN Logo" style="height: 65px;">
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Render header using components.html with fixed height
    components.html(header_html, height=80, scrolling=False)

    # Apply Navbar Filter (Now controlled from sidebar)
    # Determine the correct column name for Kriteria Usulan
    kriteria_col_nav = None
    if 'Kriteria Usulan' in filtered_df.columns:
        kriteria_col_nav = 'Kriteria Usulan'
    elif 'Kriteria Usulan Penggantian' in filtered_df.columns:
        kriteria_col_nav = 'Kriteria Usulan Penggantian'

    if nav_filter == "Anomali":
        if kriteria_col_nav:
            filtered_df = filtered_df[filtered_df[kriteria_col_nav].astype(str).str.contains('Anomali', case=False, na=False)]
    elif nav_filter == "Obsolete":
        if kriteria_col_nav:
            filtered_df = filtered_df[filtered_df[kriteria_col_nav].astype(str).str.contains('Obsolete|Peremajaan|Obsolate', case=False, na=False, regex=True)]
    elif nav_filter == "Uprating":
        if kriteria_col_nav:
            filtered_df = filtered_df[filtered_df[kriteria_col_nav].astype(str).str.contains('Uprating', case=False, na=False)]
    # ------------------------------------------------------------------------

    # Calculate Categories A, B, C, D (Recalculate based on current filtered view)
    A, B, C, D = calculate_categories(filtered_df)
    
    # Ensure Prioritas_Display exists
    p_col = 'Prioritas_Display'
    if p_col not in filtered_df.columns: 
        filtered_df[p_col] = filtered_df.get('Prioritas', 'Unknown')
    
    # Ensure Clean_Year_Plan exists (already handled in sidebar, but double check)
    plan_cols = [c for c in filtered_df.columns if 'tahun usulan' in c.lower() or 'rencana tahun' in c.lower()]
    plan_col = plan_cols[0] if plan_cols else None
    if plan_col and 'Clean_Year_Plan' not in filtered_df.columns:
        filtered_df['Clean_Year_Plan'] = filtered_df[plan_col].apply(clean_year)

    # Display Category Metrics (Dynamic based on Filter)
    # Request: "klo aku pencet yang anomali, anomalinya aja yang keluar ya" -> Show relevant boxes only
    
    def metric_html(label, value, sub, status="safe"):
        return f"""
        <div class="metric-box {status}">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-sub">{sub}</div>
        </div>
        """
    
    if nav_filter == "All Data":
        col1, col2, col3, col4 = st.columns(4, gap="medium")
        with col1: st.markdown(metric_html("A: Jumlah Usulan", A, "Total Data", "safe"), unsafe_allow_html=True)
        with col2: st.markdown(metric_html("B: Anomali", B, "Kriteria: Anomali", "critical"), unsafe_allow_html=True)
        with col3: st.markdown(metric_html("C: Obsolete", C, "Kriteria: Obsolete/Peremajaan", "warning"), unsafe_allow_html=True)
        with col4: st.markdown(metric_html("D: Uprating", D, "Kriteria: Uprating", "safe"), unsafe_allow_html=True)
    elif nav_filter == "Anomali":
        col1, col2 = st.columns(2, gap="medium")
        with col1: st.markdown(metric_html("A: Total (Terfilter)", A, "Total Data Anomali", "safe"), unsafe_allow_html=True)
        with col2: st.markdown(metric_html("B: Anomali", B, "Kriteria: Anomali", "critical"), unsafe_allow_html=True)
    elif nav_filter == "Obsolete":
        col1, col2 = st.columns(2, gap="medium")
        with col1: st.markdown(metric_html("A: Total (Terfilter)", A, "Total Data Obsolete", "safe"), unsafe_allow_html=True)
        with col2: st.markdown(metric_html("C: Obsolete", C, "Kriteria: Obsolete/Peremajaan", "warning"), unsafe_allow_html=True)
    elif nav_filter == "Uprating":
        col1, col2 = st.columns(2, gap="medium")
        with col1: st.markdown(metric_html("A: Total (Terfilter)", A, "Total Data Uprating", "safe"), unsafe_allow_html=True)
        with col2: st.markdown(metric_html("D: Uprating", D, "Kriteria: Uprating", "safe"), unsafe_allow_html=True)
    
    # Display Info
    st.markdown(f'<div style="text-align: center; color: #94a3b8; margin: 10px 0; font-size: 1.1rem;">Total Usulan (A): {A} item</div>', unsafe_allow_html=True)
    
    # --- Statistik Prioritas (Request: "anomalynya p0 dan p1 nya juga kehitung") ---
    # Modified: Show ONLY when "Anomali" is selected
    if nav_filter == "Anomali" and 'Prioritas_Finale' in filtered_df.columns:
        p0_count = len(filtered_df[filtered_df['Prioritas_Finale'].astype(str) == 'P0'])
        p1_count = len(filtered_df[filtered_df['Prioritas_Finale'].astype(str) == 'P1'])
        
        st.markdown('<div class="chart-title" style="margin-top: 20px;">Statistik Prioritas (Filtered)</div>', unsafe_allow_html=True)
        kp0, kp1 = st.columns(2)
        with kp0: st.markdown(metric_html("Jumlah P0", p0_count, "Prioritas Tertinggi (Segera)", "critical"), unsafe_allow_html=True)
        with kp1: st.markdown(metric_html("Jumlah P1", p1_count, "Prioritas Tinggi (< 1 Thn)", "warning"), unsafe_allow_html=True)
    # -------------------------------------------------------------------------------

    # --- Peta Lokasi MTU & Bar Chart - Side by Side ---
    st.markdown('<div class="chart-title" style="margin-top: 30px;">Visualisasi Data</div>', unsafe_allow_html=True)
    
    # Create 2 columns for map and bar chart
    col_map, col_chart = st.columns([1, 1], gap="medium")
    
    # LEFT COLUMN: Peta Lokasi MTU
    with col_map:
        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
        st.markdown('<div class="chart-title">Peta Lokasi Gardu Induk</div>', unsafe_allow_html=True)
        
        # Check if coordinate columns exist
        has_coordinates = False
        for lat_col in ['Latitude', 'Lat', 'latitude', 'lat', 'LATITUDE']:
            for lon_col in ['Longitude', 'Lon', 'Long', 'longitude', 'lon', 'LONGITUDE']:
                if lat_col in filtered_df.columns and lon_col in filtered_df.columns:
                    has_coordinates = True
                    break
            if has_coordinates:
                break
        
        if has_coordinates and not filtered_df.empty:
            # Create and display map with smaller size
            mtu_map = create_mtu_map(filtered_df)
            folium_static(mtu_map, width=550, height=400)
            
            # Add legend
            st.caption("🟢 Baik (AHI 1-2) | 🟡 Cukup (AHI 3) | 🟠 Buruk (AHI 4) | 🔴 Sangat Buruk (AHI 5+)")
        else:
            st.info("📍 Data koordinat tidak tersedia.")
        
        st.markdown('</div>', unsafe_allow_html=True)
    
    # RIGHT COLUMN: Bar Chart
    with col_chart:
        # Visualization - Bar Chart for Categories A, B, C, D
        # Light Layout for Plotly
        light_layout = dict(
            paper_bgcolor='rgba(255,255,255,0)', 
            plot_bgcolor='rgba(255,255,255,0)', 
            font=dict(color='#64748B'), 
            xaxis=dict(showgrid=True, gridcolor='#F1F5F9'), 
            yaxis=dict(showgrid=True, gridcolor='#F1F5F9'),
            margin=dict(l=20, r=20, t=30, b=20)
        )

        st.markdown('<div class="chart-box">', unsafe_allow_html=True)
        st.markdown('<div class="chart-title">Kategori Usulan (A, B, C, D)</div>', unsafe_allow_html=True)
        
        # Create bar chart data
        category_data = pd.DataFrame({
            'Kategori': ['A', 'B', 'C', 'D'],
            'Jumlah': [A, B, C, D],
            'Label': ['Jumlah Usulan', 'Anomali', 'Obsolete', 'Uprating']
        })
        
        fig_cat = px.bar(
            category_data, 
            x='Kategori', 
            y='Jumlah',
            text='Jumlah',
            labels={'Kategori': 'Kategori', 'Jumlah': 'Jumlah Usulan'},
            color='Kategori',
            color_discrete_map={'A': '#0284C7', 'B': '#EF4444', 'C': '#F59E0B', 'D': '#22C55E'}
        )
        fig_cat.update_traces(textposition='outside')
        fig_cat.update_traces(textposition='outside')
        fig_cat.update_layout(**light_layout)
        fig_cat.update_layout(
            height=400,
            showlegend=False,
            xaxis_title="Kategori",
            yaxis_title="Jumlah Usulan"
        )
        st.plotly_chart(fig_cat, use_container_width=True, config={'displayModeBar':False})
        st.markdown('</div>', unsafe_allow_html=True)
    # -------------------------------------------------------------------------------

    # Table Summary per UPT
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    st.markdown('<div class="chart-title">Summary Usulan per UPT</div>', unsafe_allow_html=True)
    
    if not filtered_df.empty:
        # Get all selected UPTs from session state (UPTs yang dipilih di filter)
        # Ini memastikan semua UPT yang dipilih muncul di tabel, meskipun tidak ada data setelah filter Kriteria
        if 'selected_upt' in st.session_state and st.session_state['selected_upt']:
            all_selected_upts = st.session_state['selected_upt']
        else:
            # Fallback: get from filtered_df's unique UPTs
            all_selected_upts = sorted(list(filtered_df['UPT'].dropna().unique()))
        
        # Group by UPT and calculate categories - show ALL selected UPTs
        # Gunakan filtered_df yang sudah difilter dengan semua filter (UPT, Kriteria, Tahun)
        upt_summary = []
        for upt in sorted(all_selected_upts):
            # Get data for this UPT from filtered_df (setelah semua filter: UPT, Kriteria, Tahun, dll)
            upt_df = filtered_df[filtered_df['UPT'] == upt]
            upt_A, upt_B, upt_C, upt_D = calculate_categories(upt_df)
            upt_summary.append({
                'UPT': upt,
                'UPT': upt,
                'A: Jumlah Usulan': upt_A,
                'B: Anomali': upt_B,
                'C: Obsolete': upt_C,
                'D: Uprating': upt_D
            })
        
        # Add Total row for all UPT combined
        upt_summary.append({
            'UPT': 'TOTAL (Semua UPT)',
            'A: Jumlah Usulan': A,
            'B: Anomali': B,
            'C: Obsolete': C,
            'D: Uprating': D
        })
        
        summary_df = pd.DataFrame(upt_summary)
        
        # Display with styling for total row
        st.dataframe(summary_df, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada data untuk ditampilkan.")
    
    st.markdown('</div>', unsafe_allow_html=True)

    # Advanced Analytics (moved to expander)
    with st.expander("📊 Advanced Analytics (Scatter Plot & Risk Matrix)", expanded=False):
        c_scatter, c_heat = st.columns([1.5, 1], gap="large")
        
        with c_scatter:
            st.markdown('<div class="chart-box">', unsafe_allow_html=True)
            st.markdown('<div class="chart-title">Deteksi Anomali: Umur vs Kesehatan (AHI)</div>', unsafe_allow_html=True)
            
            if 'Tahun Buat' in filtered_df.columns and 'AHI' in filtered_df.columns:
                def get_age_num(row):
                    try: 
                        t = clean_year(row['Tahun Buat'])
                        if t: return datetime.now().year - t
                    except: pass
                    return None
                    
                filtered_df['Umur_Num'] = filtered_df.apply(get_age_num, axis=1)
                
                # Sanitize AHI for plotting (must be numeric for size)
                filtered_df['AHI_Num'] = pd.to_numeric(filtered_df['AHI'], errors='coerce')
                filtered_df['AHI_Num'] = filtered_df['AHI_Num'].fillna(1.0) # Default size if NaN
                
                # Ensure Umur_Num is also clean
                filtered_df = filtered_df.dropna(subset=['Umur_Num'])

                fig_scat = px.scatter(
                    filtered_df, 
                    x="Umur_Num", 
                    y="AHI", 
                    color="Merk",
                    size="AHI_Num", # Use sanitized numeric column
                    hover_data=['UPT', 'Merk', 'Tahun Buat'],
                    color_discrete_sequence=px.colors.qualitative.Bold
                )
                
                fig_scat.add_hline(y=4, line_dash="dash", line_color="#ef4444", annotation_text="Kritis (AHI 4+)")
                fig_scat.update_layout(**light_layout)
                fig_scat.update_layout(
                    xaxis_title="Umur Aset (Tahun)",
                    yaxis_title="Health Index (AHI)",
                    height=400,
                    showlegend=True
                )
                st.plotly_chart(fig_scat, use_container_width=True, config={'displayModeBar':False})
            else:
                st.info("Data Tahun Buat / AHI tidak lengkap.")
            st.markdown('</div>', unsafe_allow_html=True)

        with c_heat:
            st.markdown('<div class="chart-box">', unsafe_allow_html=True)
            st.markdown('<div class="chart-title">Risk Matrix (AHI vs Resiko)</div>', unsafe_allow_html=True)
            
            if 'Resiko_Auto' in filtered_df.columns and 'AHI' in filtered_df.columns:
                # Prepare data specifically for heatmap
                heat_df = filtered_df[['Resiko_Auto', 'AHI']].copy()
                heat_df['Resiko_Auto'] = heat_df['Resiko_Auto'].astype(str)
                # Ensure AHI is treated as category or numeric bin for heatmap
                heat_df['AHI'] = pd.to_numeric(heat_df['AHI'], errors='coerce').fillna(0).astype(int)
                
                risk_matrix = heat_df.groupby(['Resiko_Auto', 'AHI']).size().reset_index(name='Count')
                
                if not risk_matrix.empty:
                    fig_heat = px.density_heatmap(
                        risk_matrix, 
                        x="AHI", 
                        y="Resiko_Auto", 
                        z="Count", 
                        color_continuous_scale="Reds",
                        text_auto=True
                    )
                    
                    fig_heat.update_layout(**light_layout)
                    fig_heat.update_layout(
                        xaxis_title="Health Index (AHI)",
                        yaxis_title="Tingkat Resiko (Auto)",
                        height=400
                    )
                    st.plotly_chart(fig_heat, use_container_width=True, config={'displayModeBar':False})
                else:
                    st.info("Data tidak cukup untuk Matrix.")
            else:
                st.info("Data Resiko_Auto / AHI tidak lengkap.")
            st.markdown('</div>', unsafe_allow_html=True)

    # Detail Data Table
    st.markdown('<div class="chart-box">', unsafe_allow_html=True)
    
    # 1. Prepare Columns to Show
    # Use all columns available in the dataframe
    
    # Title with Count
    st.markdown(f'<div class="chart-title">Detail Data Usulan: {selected_sheet_name} ({len(filtered_df)} Data)</div>', unsafe_allow_html=True)
    
    show_cols = []
    
    # Add columns from desired_order if they exist in filtered_df
    # 1. Prepare Columns to Show
    # Request: "ambil datanya sampai kolom AB saja" -> REVISED: "ambil dstya data dri halaman lainnya bukan hanya pms"
    # User wants ALL columns now.
    
    # Get all available columns from the CURRENT table source
    target_cols = list(filtered_df.columns)
    
    # Filter to ensure they exist (redundant but safe)
    display_cols = [col for col in target_cols if col in filtered_df.columns]
    
    # Create a copy for table display to apply local filters
    table_df = filtered_df[display_cols].copy()
    
    # 2. Local Table Filters (Expander)
    # Request: "buatkan filter perkolomnya ya sesuai kategori masing masing kolom"
    
    with st.expander("🔎 Filter Tabel Detail (Drill Down)", expanded=False):
        st.caption("Filter ini hanya mempengaruhi tabel di bawah, tidak merubah grafik di atas.")
        
        # Create dynamic filters based on columns
        # We split into 3 columns per row
        f_cols = st.columns(3)
        
        # FIX: Initialize mask with same index as table_df to avoid IndexingError
        filter_mask = pd.Series(True, index=table_df.index)
        
        # Iterate over display columns and create widgets
        for i, col in enumerate(display_cols):
            with f_cols[i % 3]:
                # Check data type
                unique_vals = sorted(list(table_df[col].astype(str).unique()))
                
                # If distinct values are reasonable number, use expander with checkboxes ("Dropdown Centang")
                if len(unique_vals) < 50:
                    selected_vals = []
                    with st.expander(f"{col}", expanded=False):
                        # Show checkboxes for each unique value
                        for idx, val in enumerate(unique_vals):
                            # Use unique key for each checkbox
                            if st.checkbox(str(val), key=f"fchk_{col}_{idx}"):
                                selected_vals.append(val)
                                
                    if selected_vals:
                        # Update mask
                        filter_mask = filter_mask & table_df[col].astype(str).isin(selected_vals)
                else:
                    # Too many values, use text search
                    txt = st.text_input(f"Cari {col}", key=f"tbl_search_{col}")
                    if txt:
                        filter_mask = filter_mask & table_df[col].astype(str).str.contains(txt, case=False, na=False)

    # Apply Local Filter
    if not table_df.empty:
        table_df = table_df[filter_mask]

    # 3. Display Table with Pagination
    # 3. Display Table with Pagination
    if not table_df.empty:
        # Reset index for clean display (Numbering column)
        # Check if 'No' already exists to avoid error
        if 'No' in table_df.columns:
             table_df = table_df.drop(columns=['No'])
             
        table_df = table_df.reset_index(drop=True)
        table_df.index += 1 # 1-based indexing for display
        table_df.index.name = "No"
        table_df = table_df.reset_index() # Move index to column for display

        # Pagination Controls
        col_pg1, col_pg2, col_pg3 = st.columns([1, 2, 1])
        
        with col_pg1:
            rows_per_page = st.selectbox("Baris per halaman", [10, 20, 50, 100], index=1)
            
        if "table_page" not in st.session_state:
            st.session_state.table_page = 0

        total_rows = len(table_df)
        total_pages = math.ceil(total_rows / rows_per_page)
        
        # Ensure page is within bounds
        if st.session_state.table_page >= total_pages:
            st.session_state.table_page = total_pages - 1
        if st.session_state.table_page < 0:
            st.session_state.table_page = 0
            
        start_idx = st.session_state.table_page * rows_per_page
        end_idx = start_idx + rows_per_page
        
        # Slice Data
        display_df = table_df.iloc[start_idx:end_idx]
        
        # Pagination Buttons
        with col_pg2:
             st.write("") # Spacer

        with col_pg3:
             # Navigation
             c_prev, c_txt, c_next = st.columns([1, 2, 1])
             with c_prev:
                 if st.button("◀", key="btn_prev", disabled=st.session_state.table_page == 0):
                     st.session_state.table_page -= 1
                     st.rerun()
             with c_next:
                 if st.button("▶", key="btn_next", disabled=st.session_state.table_page >= total_pages - 1):
                     st.session_state.table_page += 1
                     st.rerun()
             with c_txt:
                 st.caption(f"Hal {st.session_state.table_page + 1} / {total_pages}")

        st.dataframe(display_df, use_container_width=True, hide_index=True)
    else:
        st.info("Tidak ada data yang cocok dengan filter tabel.")
    
    st.markdown('</div>', unsafe_allow_html=True)
# Deployment trigger update
# Streamlit Dashboard App
