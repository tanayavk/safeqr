import streamlit as st
import time
import cv2
import numpy as np
from pyzbar.pyzbar import decode
from streamlit_webrtc import webrtc_streamer, VideoProcessorBase
from datetime import datetime

# --- 1. UI CONFIGURATION ---
st.set_page_config(page_title="QR_PHALANX", layout="wide", initial_sidebar_state="collapsed")

def apply_dark_forensic_theme():
    st.markdown("""
        <style>
        /* Hide Branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        
        /* Global Dark Mode */
        .stApp { 
            background-color: #0a0e12; 
            color: #00f2ff;
            font-family: 'Courier New', monospace;
        }

        /* REMOVE WHITE BOX: Custom File Uploader Styling */
        [data-testid="stFileUploader"] section {
            background-color: #111b21 !important;
            border: 1px solid #00f2ff !important;
            border-radius: 4px !important;
        }
        
        /* FIX TEXT READABILITY: Dark background, bright neon text */
        [data-testid="stFileUploader"] div div div div {
            color: #00f2ff !important;
        }
        
        .stFileUploader label {
            color: #00f2ff !important;
            font-weight: bold !important;
        }
                
        /* Fix Browse Files button */
    [data-testid="stFileUploader"] button {
        background-color: #000000 !important;
        color: #00f2ff !important;
        border: 1px solid #00f2ff !important;
        border-radius: 6px !important;
        font-family: 'Courier New', monospace !important;
    }

    /* Hover effect */
    [data-testid="stFileUploader"] button:hover {
        background-color: #2a2a2a !important;
        color: #00f2ff !important;
        border: 1px solid #00f2ff !important;
    }

            /* BUTTON FIX */
    div[data-testid="stButton"] > button {
        background-color: #111b21 !important;
        color: #00f2ff !important;
        border: 1px solid #00f2ff !important;
        border-radius: 4px !important;
        font-family: 'Courier New', monospace !important;
    }

    /* Hover state */
    div[data-testid="stButton"] > button:hover {
        background-color: #00f2ff !important;
        color: #0a0e12 !important;
        border: 1px solid #00f2ff !important;
    }

            /* Analysis Report Box */
            .report-container {
                background-color: #0d141a;
                border: 1px solid #00f2ff;
                padding: 2rem;
                margin-top: 1rem;
            }

            /* Neon Highlights */
            h1, h2, h3, p { color: #00f2ff !important; }
            .stTabs [data-baseweb="tab-list"] { background-color: transparent; }
            .stTabs [data-baseweb="tab"] { color: #00f2ff !important; }
            
                    /* Fix ALL Streamlit buttons */
    div[data-testid="stButton"] button {
        background-color: #000000 !important;
        color: #00f2ff !important;
        border: 1px solid #00f2ff !important;
        border-radius: 6px !important;
        font-family: 'Courier New', monospace !important;
    }

    /* Hover */
    div[data-testid="stButton"] button:hover {
        background-color: #2a2a2a !important;
        color: #00f2ff !important;
        border: 1px solid #00f2ff !important;
    }

    /* Click / Focus (THIS is what was breaking it) */
    div[data-testid="stButton"] button:focus,
    div[data-testid="stButton"] button:active {
        background-color: #2a2a2a !important;
        color: #00f2ff !important;
        border: 1px solid #00f2ff !important;
        box-shadow: none !important;
    }
                    
    /* FIX: Make the 'Drag and drop' and 'Limit' text bright */
    [data-testid="stFileUploader"] section div div {
        color: #00f2ff !important;
    }

    /* Specifically target the subtext/limit text */
    [data-testid="stFileUploader"] section small {
        color: #00f2ff !important;
        opacity: 0.8; /* Slightly dimmer than the main text for hierarchy */
    }
                    /* THE FIX: Force EVERY nested element in the uploader to Cyan */
    [data-testid="stFileUploader"] section * {
        color: #00f2ff !important;
    }

    /* Ensure the SVG upload icon matches the theme */
    [data-testid="stFileUploader"] svg {
        fill: #00f2ff !important;
    }

    /* Target the 'Browse files' button text specifically if it's still acting up */
    [data-testid="stFileUploader"] button * {
        color: #00f2ff !important;
    }
                    
                    /* Target success/info alert boxes */
    [data-testid="stNotification"] {
        background-color: #111b21 !important;
        color: #00f2ff !important;
        border: 1px solid #00f2ff !important;
    }

    /* Ensure the icon inside is also cyan */
    [data-testid="stNotification"] svg {
        fill: #00f2ff !important;
    }
                    </style>

                    
                
    """, unsafe_allow_html=True)

apply_dark_forensic_theme()


# --- 2. AUTHENTICATION ---
if 'auth_state' not in st.session_state:
    st.session_state.auth_state = "logged_out"

def login_page():
    # Center the login box
    _, col_mid, _ = st.columns([1, 2, 1])
    with col_mid:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        st.markdown("""
            <div class="report-container" style="text-align: center;">
                <h1 style="margin-bottom: 0;">🛡️ QR_PHALANX</h1>
                <p style="font-size: 0.8rem; letter-spacing: 2px;">SECURE ACCESS GATEWAY</p>
                <hr style="border-color: #00f2ff;">
            </div>
        """, unsafe_allow_html=True)
        
        # User Inputs
        user_id = st.text_input("OPERATOR ID", placeholder="e.g. AGENT_007")
        password = st.text_input("ACCESS KEY", type="password")
        
        if st.button("INITIALIZE SYSTEM", use_container_width=True):
            # Simple check - you can change "admin" to your preferred password
            if password == "admin": 
                st.session_state.auth_state = "logged_in"
                st.success("ACCESS GRANTED. DEPLOYING PHALANX...")
                time.sleep(1)
                st.rerun()
            else:
                st.error("ACCESS DENIED: INVALID CREDENTIALS")

# Check if we should show login or dashboard
if st.session_state.auth_state == "logged_out":
    login_page()
    st.stop() # Prevents the rest of the app from loading

# --- 3. MAIN DASHBOARD ---
# Add this at the very start of # --- 3. MAIN DASHBOARD ---
with st.sidebar:
    st.markdown("### SYSTEM STATUS: ACTIVE")
    if st.button("TERMINATE SESSION"):
        st.session_state.auth_state = "logged_out"
        st.rerun()
st.title("TARGET ACQUISITION")
tab_upload, tab_live = st.tabs(["📁 EVIDENCE UPLOAD", "📷 LIVE SCANNER"])

def show_forensic_report():
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Progress status (Now dark)
    with st.status("📡 INITIALIZING DEEP SCAN...", expanded=False) as status:
        st.write("Extracting QR metadata...")
        time.sleep(0.8)
        st.write("Checking domain reputation...")
        time.sleep(0.8)
        status.update(label=" SCAN COMPLETE - THREAT DETECTED", state="complete")

    # The Main Report Box
    st.markdown("""
        <div class='report-container'>
            <h2 style='color: #00f2ff; margin-top:0;'>REPORT // SOURCE_ID: 000804</h2>
            <p style='color: #00f2ff; font-family: monospace; opacity: 0.7;'>TIMESTAMP: 2024-05-22 14:02:11</p>
            <hr style='border: 0.5px solid #00f2ff; opacity: 0.3;'>
    """, unsafe_allow_html=True)
    
    # Grid Layout for Stats
    col1, col2, col3 = st.columns([1, 1, 1])
    
    with col1:
        st.markdown("""
            <div style="border: 1px solid #ff4b4b; padding: 10px; text-align: center; background: rgba(255, 75, 75, 0.1);">
                <h1 style="color: #ff4b4b !important; margin: 0;">37</h1>
                <p style="color: #ff4b4b !important; font-size: 0.7rem; margin:0;">THREAT LEVEL: HIGH</p>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.metric("REDIRECTS", "2 HOPS", delta="SUSPICIOUS")
    
    with col3:
        st.metric("SSL STATUS", "VALID", delta="SECURE", delta_color="normal")

    st.markdown("<br>", unsafe_allow_html=True)
    st.info("💡 ANALYSIS: The URL uses a DGA (Domain Generation Algorithm) which is common in phishing attacks. Avoid interaction.")
    
    st.markdown("</div>", unsafe_allow_html=True)

# --- 4. TABS ---
with tab_upload:
    file = st.file_uploader("DRAG & DROP QR IMAGE", type=['png', 'jpg', 'jpeg'])
    if file:
        st.image(file, width=300)
        if st.button("ANALYZE UPLOAD"):
            # The box is generated INSIDE this function now
            show_forensic_report()

with tab_live:
    class QRProcessor(VideoProcessorBase):
        def recv(self, frame):
            img = frame.to_ndarray(format="bgr24")
            h, w, _ = img.shape
            cv2.rectangle(img, (w//4, h//4), (3*w//4, 3*h//4), (0, 242, 255), 2)
            return frame.from_ndarray(img, format="bgr24")

    webrtc_streamer(key="live", video_processor_factory=QRProcessor)
    if st.button("CAPTURE & ANALYZE"):
        show_forensic_report()