import streamlit as st
import cv2
import numpy as np
import os
from pose_module import PoseDetector, draw_hud

# Streamlit Page Config
st.set_page_config(page_title="AI Fitness Pro", page_icon="⚡", layout="wide")

# Custom CSS for Premium "Cyberpunk / Dark Modern" Aesthetic
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;500;700&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Outfit', sans-serif;
    }
    
    .stApp {
        background-color: #0B0E14;
        background-image: radial-gradient(circle at 50% 0%, #1A1025 0%, #0B0E14 70%);
        color: #E2E8F0;
    }
    
    h1 {
        text-align: center;
        background: -webkit-linear-gradient(45deg, #FF007F, #00F0FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        letter-spacing: 1px;
    }
    
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        text-align: center;
    }
    
    .metric-value {
        font-size: 3rem;
        font-weight: 700;
        color: #00F0FF;
        text-shadow: 0 0 10px rgba(0, 240, 255, 0.5);
    }
    
    .metric-label {
        font-size: 1rem;
        color: #94A3B8;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    
    .status-text {
        font-size: 1.5rem;
        font-weight: 500;
        color: #FF007F;
        margin-top: 10px;
    }
    
    /* Premium Login Inputs */
    div[data-baseweb="input"] > div {
        background-color: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(0, 240, 255, 0.2) !important;
        border-radius: 12px !important;
        transition: all 0.3s ease !important;
    }
    div[data-baseweb="input"] > div:focus-within {
        border: 1px solid #00F0FF !important;
        box-shadow: 0 0 15px rgba(0, 240, 255, 0.3) !important;
        background-color: rgba(255, 255, 255, 0.08) !important;
    }
    input {
        color: #E2E8F0 !important;
        font-family: 'Outfit', sans-serif !important;
    }
    
    /* Premium Button styling */
    button[kind="primary"] {
        background: linear-gradient(45deg, #FF007F, #00F0FF) !important;
        border: none !important;
        color: white !important;
        font-weight: 700 !important;
        border-radius: 12px !important;
        transition: all 0.3s ease !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    button[kind="primary"]:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 25px rgba(0, 240, 255, 0.4) !important;
    }
    
    /* Subtle pulsing animation for login logo */
    @keyframes pulse-glow {
        0% { text-shadow: 0 0 10px rgba(0, 240, 255, 0.2); }
        50% { text-shadow: 0 0 20px rgba(0, 240, 255, 0.6), 0 0 30px rgba(255, 0, 127, 0.4); }
        100% { text-shadow: 0 0 10px rgba(0, 240, 255, 0.2); }
    }
    .login-title {
        text-align: center;
        font-size: 3.5rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #FF007F, #00F0FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: pulse-glow 3s infinite;
        margin-bottom: 0px;
    }
    .login-subtitle {
        text-align: center;
        color: #94A3B8;
        font-size: 1.1rem;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- LOGIN SYSTEM -----------------
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False

# Handle Mock OAuth Redirects
if "auth" in st.query_params:
    st.session_state.logged_in = True
    st.query_params.clear()
    st.rerun()

if not st.session_state.logged_in:
    # Vertical spacer for centering
    st.write("")
    st.write("")
    st.write("")
    
    st.markdown("<div class='login-title'>⚡ AI FITNESS PRO</div>", unsafe_allow_html=True)
    st.markdown("<div class='login-subtitle'>AUTHORIZED ACCESS ONLY</div>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown('<div class="glass-card" style="padding: 40px;">', unsafe_allow_html=True)
        
        username = st.text_input("USERNAME", placeholder="Enter your ID")
        password = st.text_input("SECURITY KEY", type="password", placeholder="Enter your password")
        
        st.write("") # spacer
        st.write("") # spacer
        
        if st.button("INITIALIZE SYSTEM", type="primary", use_container_width=True):
            # Simple mock authentication
            if username.lower() == "admin" and password == "admin":
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("ACCESS DENIED. Invalid Credentials.")
                
        # Google and Facebook Sign-up Buttons
        st.markdown("""
        <div style="margin-top: 25px; margin-bottom: 10px; text-align: center; color: #94A3B8; font-size: 0.9rem;">
            OR CONNECT WITH
        </div>
        <div style="display: flex; gap: 15px; margin-top: 10px;">
            <a href="?auth=google" style="flex: 1; text-align: center; background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.2); color: white; padding: 12px; border-radius: 12px; text-decoration: none; font-weight: 500; transition: all 0.3s ease; display: flex; justify-content: center; align-items: center; gap: 8px;">
                <svg width="18" height="18" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.7 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>
                Google
            </a>
            <a href="?auth=facebook" style="flex: 1; text-align: center; background: rgba(24, 119, 242, 0.1); border: 1px solid rgba(24, 119, 242, 0.5); color: white; padding: 12px; border-radius: 12px; text-decoration: none; font-weight: 500; transition: all 0.3s ease; display: flex; justify-content: center; align-items: center; gap: 8px;">
                <svg width="18" height="18" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#1877F2" d="M24 12.073c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.99 4.388 10.954 10.125 11.854v-8.385H7.078v-3.469h3.047V9.43c0-3.007 1.792-4.669 4.533-4.669 1.312 0 2.686.235 2.686.235v2.953H15.83c-1.491 0-1.956.925-1.956 1.874v2.25h3.328l-.532 3.469h-2.796v8.385C19.612 23.027 24 18.062 24 12.073z"/></svg>
                Facebook
            </a>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Subtle footer
        st.markdown("<p style='text-align: center; color: rgba(255,255,255,0.2); margin-top: 20px; font-size: 0.8rem;'>System Build v2.4.1 • Secure Connection</p>", unsafe_allow_html=True)
        
    st.stop() # Prevent the rest of the app from loading
# ------------------------------------------------

st.title("⚡ AI FITNESS PRO")
st.markdown("<p style='text-align: center; color: #94A3B8;'>Next-Generation Posture Tracking & Form Correction</p>", unsafe_allow_html=True)
st.write("") # spacer

# Sidebar Settings with better aesthetics
st.sidebar.markdown("## ⚙️ Settings")
exercise = st.sidebar.radio("Target Exercise", ["Squats", "Pushups"])
run_camera = st.sidebar.toggle("🔴 Enable Camera", value=False)
st.sidebar.markdown("---")
st.sidebar.info("Stand back so your entire body is visible in the frame.")

# Layout
col1, col2 = st.columns([2.5, 1.5])

with col1:
    st.markdown('<div class="glass-card" style="padding: 10px;">', unsafe_allow_html=True)
    stframe = st.empty()  # Placeholder for the video frame
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown("<h3 style='color: white;'>Live Analytics</h3>", unsafe_allow_html=True)
    
    # Placeholders for dynamic metrics inside glass cards
    rep_html = st.empty()
    st.write("")
    angle_html = st.empty()
    st.write("")
    feedback_html = st.empty()
    
# Initialize variables
detector = PoseDetector()
counter = 0
direction = 0  # 0 for going down, 1 for going up
feedback = "Awaiting Subject"
last_spoken_feedback = ""
percentage = 0
display_angle = 0
down_frames = 0
up_frames = 0
MIN_FRAMES = 2

# Helper to render metric card
def render_metric(label, value, is_text=False):
    css_class = "status-text" if is_text else "metric-value"
    return f"""
    <div class="glass-card">
        <div class="metric-label">{label}</div>
        <div class="{css_class}">{value}</div>
    </div>
    """

# Initial state
rep_html.markdown(render_metric("Total Reps", "0"), unsafe_allow_html=True)
angle_html.markdown(render_metric("Joint Angle", "0°"), unsafe_allow_html=True)
feedback_html.markdown(render_metric("System Status", "Standby", True), unsafe_allow_html=True)

if run_camera:
    cap = cv2.VideoCapture(0)
    
    while cap.isOpened() and run_camera:
        success, img = cap.read()
        if not success:
            st.error("Failed to access webcam.")
            break
            
        # Process the image
        img = detector.find_pose(img, draw=True)
        lm_list = detector.get_position(img)
        
        if len(lm_list) != 0:
            if exercise == "Squats":
                # Right Leg: Hip (24), Knee (26), Ankle (28)
                angle = detector.find_angle(img, 24, 26, 28, draw=True)
                display_angle = int(angle)
                
                # Logic for Squats
                percentage = np.interp(angle, (90, 160), (100, 0))
                
                # Only update state if angle is valid (not 0 anomalies)
                if angle > 160:
                    up_frames += 1
                    down_frames = 0
                    if up_frames >= MIN_FRAMES:
                        feedback = "Stand Straight"
                        if direction == 1:
                            counter += 1
                            direction = 0
                elif 100 < angle < 160:
                    up_frames = 0
                    down_frames = 0
                    feedback = "Go Lower!"
                elif 20 < angle <= 100:
                    down_frames += 1
                    up_frames = 0
                    if down_frames >= MIN_FRAMES:
                        feedback = "Perfect Depth"
                        if direction == 0:
                            direction = 1

            elif exercise == "Pushups":
                # Right Arm: Shoulder (12), Elbow (14), Wrist (16)
                angle = detector.find_angle(img, 12, 14, 16, draw=True)
                display_angle = int(angle)
                
                # Logic for Pushups
                percentage = np.interp(angle, (90, 160), (100, 0))
                
                if angle > 150:
                    up_frames += 1
                    down_frames = 0
                    if up_frames >= MIN_FRAMES:
                        feedback = "High Plank"
                        if direction == 1:
                            counter += 1
                            direction = 0
                elif 90 < angle < 150:
                    up_frames = 0
                    down_frames = 0
                    feedback = "Go Lower!"
                elif 20 < angle <= 90:
                    down_frames += 1
                    up_frames = 0
                    if down_frames >= MIN_FRAMES:
                        feedback = "Perfect Depth"
                        if direction == 0:
                            direction = 1
            
            # Constrain percentage bounds
            percentage = min(max(percentage, 0), 100)
            
            # Voice Feedback (MacOS only)
            if feedback != last_spoken_feedback and "Awaiting" not in feedback and "Ready" not in feedback and "Plank" not in feedback and "Stand Straight" not in feedback:
                # Use macOS built-in TTS, run asynchronously
                os.system(f"say '{feedback}' &")
                last_spoken_feedback = feedback
            
            # Apply premium HUD to image
            img = draw_hud(img, feedback, percentage, counter)
            
            # Update Dashboard Metrics
            rep_html.markdown(render_metric("Total Reps", f"{int(counter)}"), unsafe_allow_html=True)
            angle_html.markdown(render_metric("Joint Angle", f"{display_angle}°"), unsafe_allow_html=True)
            
            # Dynamic color for feedback text
            fb_color = "#00F0FF" if "Perfect" in feedback else "#FF007F"
            feedback_card = f"""
            <div class="glass-card">
                <div class="metric-label">Form Feedback</div>
                <div class="status-text" style="color: {fb_color};">{feedback}</div>
            </div>
            """
            feedback_html.markdown(feedback_card, unsafe_allow_html=True)
            
        # Render Video
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        stframe.image(img_rgb, channels="RGB", use_container_width=True)
            
    cap.release()
else:
    if not run_camera:
        stframe.markdown("""
        <div style='height: 480px; display: flex; align-items: center; justify-content: center; background: rgba(0,0,0,0.5); border-radius: 12px; border: 1px dashed rgba(255,255,255,0.2);'>
            <h2 style='color: #94A3B8; font-weight: 300;'>Camera Offline</h2>
        </div>
        """, unsafe_allow_html=True)
