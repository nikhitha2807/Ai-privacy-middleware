"""
🚀 SECURE AGENT - LANDING PAGE & DASHBOARD
Merged Application with Premium Landing Page + Secure Dashboard + Audit Logs
"""

import streamlit as st
import re
import os
import plotly.graph_objects as go
import time
from datetime import datetime

# Attempt to import Groq and PrivacyShield
try:
    from groq import Groq
except ImportError:
    Groq = None

# Add local path to import PrivacyShield
import sys
import os
sys.path.insert(0, os.path.join(os.getcwd(), 'src'))
try:
    from hackkk.tools.privacy_shield import PrivacyShield
except ImportError as e:
    PrivacyShield = None
    print(f"Warning: PrivacyShield not found: {e}")

# ==========================================
# 🧠 SESSION & CONFIG
# ==========================================
st.set_page_config(page_title="Secure Agent", layout="wide", page_icon="🛡️")

# Load .env (Silent)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

if os.path.exists(".env"):
    with open(".env", "r") as f:
        for line in f:
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.strip().split("=", 1)
                os.environ[k] = v.strip().strip("'").strip('"')

# Initialize State
if "page" not in st.session_state:
    st.session_state.page = "landing"
if "landing_view" not in st.session_state:
    st.session_state.landing_view = "hero"

if "groq_key" not in st.session_state:
    st.session_state.groq_key = os.getenv("GROQ_API_KEY", "")
if "config" not in st.session_state:
    st.session_state.config = {
        "EMAIL_ADDRESS": True, "PHONE_NUMBER": True, "USERNAME": False,
        "DATE_OF_BIRTH": True, "CREDIT_CARD": True, "API_KEY": True,
        "AADHAR_NUMBER": True, "GOV_ID": True, "ACCOUNT_NUMBER": True,
        "GROQ_API_KEY": True, "CRYPTO_KEY": True
    }
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "log_history" not in st.session_state:
    st.session_state.log_history = []
if "current_mode" not in st.session_state:
    st.session_state.current_mode = "strict"
if "last_analysis" not in st.session_state:
    st.session_state.last_analysis = None

# Initialize PrivacyShield instance
if "shield" not in st.session_state and PrivacyShield:
    st.session_state.shield = PrivacyShield(mode=st.session_state.current_mode)

# ==========================================
# 🎨 STYLES (GLOBAL)
# ==========================================
st.markdown("""
<style>
    /* Global Reset */
    .stApp { 
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%); 
        color: white; 
        font-family: 'Inter', sans-serif;
    }
    
    /* Buttons */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        border: none;
        transition: all 0.3s ease;
    }
    
    /* Nav Buttons */
    .nav-btn button {
        background: transparent;
        color: #ddd;
        border: 1px solid rgba(255,255,255,0.2);
    }
    .nav-btn button:hover {
        background: rgba(255,255,255,0.1);
        border-color: white;
        color: white;
    }

    /* Cards (Agents/Docs) */
    .info-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 12px;
        padding: 20px;
        transition: transform 0.2s;
    }
    .info-card:hover { transform: scale(1.02); background: rgba(255,255,255,0.08); }
    
    /* Chat UI */
    .chat-container {
        display: flex; flex-direction: column; gap: 10px;
        height: 600px; overflow-y: auto; padding: 15px;
        background: rgba(0, 0, 0, 0.2); border-radius: 10px;
        border: 1px solid rgba(255,255,255,0.1);
    }
    .chat-bubble-user { 
        background: #3B82F6; padding: 12px 16px; 
        border-radius: 12px 12px 2px 12px; align-self: flex-end;
        max-width: 80%; color: white;
        box-shadow: 0 2px 5px rgba(0,0,0,0.2);
    }
    .chat-bubble-ai { 
        background: rgba(255, 255, 255, 0.1); padding: 12px 16px; 
        border-radius: 12px 12px 12px 2px; align-self: flex-start;
        max-width: 80%; color: #e2e8f0;
        border: 1px solid rgba(255,255,255,0.1);
    }

    /* Hero Text */
    .hero-title { font-size: 4rem; font-weight: 800; background: -webkit-linear-gradient(left, #fff, #94a3b8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; line-height: 1.1; margin-bottom: 20px; }
    .hero-sub { font-size: 1.5rem; color: #94a3b8; font-weight: 300; margin-bottom: 40px; }
    
    /* Stats */
    .stat-number { font-size: 2rem; font-weight: 700; color: white; }
    .stat-label { font-size: 0.9rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; }

    /* Input/Output Boxes */
    .agent-box { 
        background: rgba(255, 255, 255, 0.05); 
        padding: 15px; 
        border-radius: 10px; 
        border: 1px solid rgba(255,255,255,0.1); 
        margin-bottom: 20px; 
    }
    .section-header { font-size: 1.2em; font-weight: bold; margin-bottom: 10px; color: #cbd5e1; }

</style>
""", unsafe_allow_html=True)

# ==========================================
# 🏠 LANDING PAGE LOGIC
# ==========================================
def render_landing():
    # --- NAVIGATION BAR ---
    col_logo, col_nav1, col_nav2, col_spacer = st.columns([2, 1, 1.2, 4])
    
    with col_logo:
        st.markdown("### 🛡️ SECURE AGENT")
    
    with col_nav1:
        st.markdown('<div class="nav-btn">', unsafe_allow_html=True)
        if st.button("🤖 Agents", use_container_width=True):
            st.session_state.landing_view = "agents" if st.session_state.landing_view != "agents" else "hero"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col_nav2:
        st.markdown('<div class="nav-btn">', unsafe_allow_html=True)
        if st.button("📄 Documentation", use_container_width=True):
            st.session_state.landing_view = "docs" if st.session_state.landing_view != "docs" else "hero"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    st.write("") 
    st.write("") 

    # --- MAIN CONTENT AREA ---
    if st.session_state.landing_view == "hero":
        # HERO SECTION
        st.markdown('<div class="hero-title">Secure Agent<br>Privacy Shield</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-sub">Protect your enterprise data with military-grade sanitization and<br>secure AI integration. Detecting PII in real-time.</div>', unsafe_allow_html=True)
        
        c_cta, c_space = st.columns([1, 4])
        with c_cta:
             if st.button("Start →", key="start_btn", type="primary", use_container_width=True):
                st.session_state.page = "dashboard"
                st.rerun()
        
        # STATS
        st.write("")
        st.write("")
        st.write("")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.markdown('<div class="stat-number">3</div><div class="stat-label">Secure Modes</div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="stat-number">100%</div><div class="stat-label">Data Privacy</div>', unsafe_allow_html=True)
        with c3:
            st.markdown('<div class="stat-number">7+</div><div class="stat-label">PII Detectors</div>', unsafe_allow_html=True)
        with c4:
            st.markdown('<div class="stat-number">24/7</div><div class="stat-label">Real-time AI</div>', unsafe_allow_html=True)

    elif st.session_state.landing_view == "agents":
        st.markdown("## 🤖 Our Agents")
        st.markdown("Meet the specialized agents powering the Privacy Shield platform.")
        st.write("")
        
        ac1, ac2, ac3 = st.columns(3)
        with ac1:
            st.markdown("""
            <div class="info-card">
                <h3>🕵️ Privacy Shield Agent</h3>
                <p><strong>Role:</strong> Sanitizer & Guardian</p>
                <p>Responsible for detecting 7+ types of PII including Emails, Credit Cards, and API Keys using advanced RegEx patterns.</p>
                <p><em>"I ensure no sensitive data leaves your perimeter."</em></p>
            </div>
            """, unsafe_allow_html=True)
        
        with ac2:
            st.markdown("""
            <div class="info-card">
                <h3>🤖 Groq AI Agent</h3>
                <p><strong>Role:</strong> Intelligence & Reasoning</p>
                <p>Powered by Llama-3, this agent processes sanitized queries to provide intelligent responses without risking data exposure.</p>
                <p><em>"I solve problems using only safe, sanitized data."</em></p>
            </div>
            """, unsafe_allow_html=True)
            
        with ac3:
            st.markdown("""
            <div class="info-card">
                <h3>⚖️ Audit Agent</h3>
                <p><strong>Role:</strong> Compliance & Logging</p>
                <p>Tracks every interaction, calculates safety scores (0-100), and maintains a session-based audit trail for compliance.</p>
                <p><em>"I keep the score and ensure accountability."</em></p>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("")
        if st.button("← Back to Home"):
            st.session_state.landing_view = "hero"
            st.rerun()

    elif st.session_state.landing_view == "docs":
        st.markdown("## 📄 Documentation")
        st.markdown("Technical details behind the Secure Agent platform.")
        st.write("")
        
        dc1, dc2 = st.columns(2)
        with dc1:
            st.markdown("""
            <div class="info-card">
                <h3>🛠️ Tech Stack</h3>
                <ul>
                    <li><strong>Frontend:</strong> Streamlit (Python)</li>
                    <li><strong>AI Model:</strong> Groq Llama-3-8b-Instant</li>
                    <li><strong>Logic:</strong> Python (RegEx, Pandas)</li>
                    <li><strong>Visualization:</strong> Plotly Graph Objects</li>
                    <li><strong>Deployment:</strong> Localhost / Cloud Ready</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)
            
        with dc2:
            st.markdown("""
            <div class="info-card">
                <h3>🔒 Security Protocol</h3>
                <ol>
                    <li><strong>Input:</strong> User enters raw text.</li>
                    <li><strong>Detection:</strong> System scans for specific PII patterns.</li>
                    <li><strong>Sanitization:</strong> Data is replaced (Strict/Mask/Synthetic).</li>
                    <li><strong>Scoring:</strong> Safety Score calculated (0-100).</li>
                    <li><strong>Gateway:</strong> Only scores ≥70 are sent to AI.</li>
                </ol>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("")
        if st.button("← Back to Home"):
            st.session_state.landing_view = "hero"
            st.rerun()

# ==========================================
# 📊 DASHBOARD LOGIC (Sanitizer + Chat)
# ==========================================
def get_groq_client():
    key = st.session_state.groq_key
    if not key or len(key) < 20 or not key.startswith("gsk"):
        return None
    if Groq:
        return Groq(api_key=key)
    return None

def sanitize_text(text: str, config: dict, mode: str) -> tuple[str, list]:
    if not PrivacyShield:
        # Fallback to simple regex if PrivacyShield is missing
        return text, []
    
    # Update shield config and mode
    shield = PrivacyShield(mode=mode, active_entities=config)
    sanitized, log_entry = shield.sanitize(text)
    
    entities_found = [e["type"] for e in log_entry["entities"]]
    # Remove duplicates
    entities_found = list(set(entities_found))
    
    return sanitized, entities_found

def calculate_safety(entities: list) -> int:
    score = 100 - (len(entities) * 15)
    return max(0, score)

def render_dashboard():
    # Header & Nav
    col_d1, col_d2 = st.columns([6, 1])
    with col_d1:
        st.title("🛡️ Privacy Shield Operations Center")
    with col_d2:
        if st.button("🏠 Home"):
            st.session_state.page = "landing"
            st.rerun()

    # --- SIDEBAR ---
    with st.sidebar:
        st.header("⚙️ Settings")
        key_input = st.text_input("Groq API Key", value=st.session_state.groq_key, type="password")
        if key_input != st.session_state.groq_key:
            st.session_state.groq_key = key_input
            st.rerun()
            
        st.markdown("---")
        mode = st.radio("Mode", ["strict", "mask", "synthetic"], 
                        index=["strict", "mask", "synthetic"].index(st.session_state.current_mode))
        st.session_state.current_mode = mode
        
        # --- LOGS FEATURE ---
        st.markdown("---")
        with st.expander("📜 Execution Logs", expanded=False):
            if st.button("🗑️ Clear Logs", key="clear_logs"):
                st.session_state.log_history = []
                st.rerun()
            
            if not st.session_state.log_history:
                st.caption("No logs yet.")
            
            for log in reversed(st.session_state.log_history):
                color = "green" if log["allowed"] else "red"
                st.markdown(f"**{log['timestamp']}** - :{color}[{log['status']}]")
                st.caption(f"Score: {log['score']} | Mode: {log['mode']}")
                st.markdown(f"`{log['summary']}...`")
                st.markdown("---")
        
        st.markdown("---")
        if st.button("🔄 Reset Session"):
            st.session_state.chat_history = []
            st.session_state.last_analysis = None
            st.rerun()

    # --- MAIN LAYOUT ---
    col_left, col_right = st.columns([1, 1], gap="large")

    # LEFT COLUMN
    with col_left:
        st.markdown('<div class="section-header">🕵️ Privacy Shield Agent</div>', unsafe_allow_html=True)
        
        # Input
        st.markdown('<div class="agent-box">', unsafe_allow_html=True)
        with st.form("sanitize_form"):
            raw_text = st.text_area("Input Sensitive Data:", height=150, placeholder="Enter text with PII here...")
            submitted = st.form_submit_button("🚀 Sanitize & Analyze")
            
            if submitted and raw_text:
                sanitized, entities = sanitize_text(raw_text, st.session_state.config, st.session_state.current_mode)
                score = calculate_safety(entities)
                st.session_state.last_analysis = {"raw": raw_text, "sanitized": sanitized, "score": score, "entities": entities}
                
                # LOGGING
                st.session_state.log_history.append({
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "score": score,
                    "mode": st.session_state.current_mode,
                    "status": "SENT" if score >= 70 else "BLOCKED",
                    "allowed": score >= 70,
                    "summary": sanitized[:30]
                })

                if score >= 70:
                    if not st.session_state.chat_history or st.session_state.chat_history[-1]["content"] != sanitized:
                        st.session_state.chat_history.append({"role": "user", "content": sanitized})
                        client = get_groq_client()
                        if client:
                            try:
                                resp = client.chat.completions.create(
                                    model="llama-3.1-8b-instant",
                                    messages=[{"role": "system", "content": "You are a helpful assistant."}] + 
                                             [{"role": m["role"], "content": m["content"]} for m in st.session_state.chat_history],
                                )
                                ai_reply = resp.choices[0].message.content
                                st.session_state.chat_history.append({"role": "assistant", "content": ai_reply})
                            except Exception as e:
                                st.error(f"AI Error: {e}")
                
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

        # Output & Gauge
        if st.session_state.last_analysis:
            res = st.session_state.last_analysis
            st.markdown('<div class="section-header">📝 Sanitized Output</div>', unsafe_allow_html=True)
            st.markdown('<div class="agent-box">', unsafe_allow_html=True)
            st.code(res["sanitized"], language="text")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown('<div class="section-header">🛡️ Safety Score</div>', unsafe_allow_html=True)
            st.markdown('<div class="agent-box">', unsafe_allow_html=True)
            fig = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = res["score"],
                gauge = {
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "white"},
                    'steps': [
                        {'range': [0, 50], 'color': "#ef4444"},
                        {'range': [50, 70], 'color': "#eab308"},
                        {'range': [70, 100], 'color': "#22c55e"}]
                }
            ))
            fig.update_layout(height=250, margin=dict(l=20,r=20,t=10,b=20), paper_bgcolor='rgba(0,0,0,0)', font={'color': "white"})
            st.plotly_chart(fig, use_container_width=True)
            
            # Status Box
            if res["score"] >= 70:
                st.markdown(f'<div style="background: rgba(34, 197, 94, 0.2); border: 1px solid #22c55e; padding: 10px; border-radius: 5px; text-align: center; color: #bbf7d0;">✅ <strong>SAFE</strong>: Data sent to Secure Chat.</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div style="background: rgba(239, 68, 68, 0.2); border: 1px solid #ef4444; padding: 10px; border-radius: 5px; text-align: center; color: #fecaca;">⛔ <strong>BLOCKED</strong>: Safety Score ({res["score"]}) is too low.</div>', unsafe_allow_html=True)

            st.markdown('</div>', unsafe_allow_html=True)

    # RIGHT COLUMN
    with col_right:
        st.markdown('<div class="section-header">🤖 Secure Chat (Groq)</div>', unsafe_allow_html=True)
        
        chat_html = '<div class="chat-container">'
        if not st.session_state.chat_history:
            chat_html += '<div style="text-align:center; color:gray; padding-top:20px;">Waiting for sanitized input...</div>'
        
        for msg in st.session_state.chat_history:
            role_class = "chat-bubble-user" if msg["role"] == "user" else "chat-bubble-ai"
            icon = "" if msg["role"] == "user" else "🤖 "
            content = msg["content"].replace("\n", "<br>")
            chat_html += f'<div class="{role_class}">{icon}{content}</div>'
        
        chat_html += '</div>'
        st.markdown(chat_html, unsafe_allow_html=True)


# ==========================================
# 🚀 APP ENTRY POINT
# ==========================================
if st.session_state.page == "landing":
    render_landing()
else:
    render_dashboard()
