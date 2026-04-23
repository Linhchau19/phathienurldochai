import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from detect_url import URLDetector
import time
from datetime import datetime

# Cấu hình trang tối thượng
st.set_page_config(
    page_title="Sentinel Elite | Enterprise AI Security",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# BỘ TỪ ĐIỂN ĐA NGÔN NGỮ (PRO EDITION)
# ---------------------------------------------------------
LANG_DATA = {
    "vi": {
        "title": "SENTINEL <span style='color:inherit;'>ELITE</span>",
        "subtitle": "Hệ thống phòng thủ AI đa tầng cho doanh nghiệp.",
        "nav_title": "BẢNG ĐIỀU KHIỂN",
        "nav_scan": "🔍 Trung tâm Phân tích",
        "nav_stats": "📊 Báo cáo Hiệu năng",
        "nav_gov": "💾 Quản trị Mô hình",
        "sys_status": "TRẠNG THÁI HỆ THỐNG",
        "health": "Sức khỏe AI",
        "uptime": "Thời gian chạy",
        "dataset": "Quy mô dữ liệu",
        "healthy": "ỔN ĐỊNH",
        "settings": "CẤU HÌNH SENTINEL",
        "lang_select": "Ngôn ngữ",
        "theme_select": "Giao diện",
        "theme_dark": "Tối cao cấp",
        "theme_light": "Sáng chuyên nghiệp",
        "engine_select": "Engine AI Vận hành",
        "speed_select": "Độ sâu phân tích",
        "placeholder": "Nhập URL để thẩm định an ninh...",
        "btn_scan": "KÍCH HOẠT HỆ THỐNG QUÉT",
        "status_init": "Kích hoạt engine phân tích...",
        "status_lexical": "Phân tích đặc trưng Lexical...",
        "status_neural": "Đánh giá trọng số Neural...",
        "score_title": "Security Rating",
        "safe_text": "AN TOÀN",
        "danger_text": "NGUY HIỂM",
        "score_desc": "Độ tin cậy dự báo dựa trên cấu trúc tên miền.",
        "analysis_title": "MA TRẬN RỦI RO CHI TIẾT",
        "metric_len": "Độ dài URL",
        "metric_special": "Ký tự đặc biệt",
        "metric_prob": "Tỷ lệ rủi ro",
        "metric_https": "Giao thức",
        "radar_cats": ['Độ dài', 'Subdomain', 'Chữ số', 'Giao thức', 'Định danh IP'],
        "logs_title": "NHẬT KÝ BẢO MẬT",
        "footer": "SENTINEL ELITE • ENTERPRISE SECURITY • 2026"
    },
    "en": {
        "title": "SENTINEL <span style='color:inherit;'>ELITE</span>",
        "subtitle": "Multi-layer AI defense system for enterprises.",
        "nav_title": "CONTROL PANEL",
        "nav_scan": "🔍 Analysis Center",
        "nav_stats": "📊 Performance Reports",
        "nav_gov": "💾 Model Governance",
        "sys_status": "SYSTEM STATUS",
        "health": "AI Health",
        "uptime": "Uptime",
        "dataset": "Dataset Size",
        "healthy": "HEALTHY",
        "settings": "SENTINEL CONFIG",
        "lang_select": "Language",
        "theme_select": "App Theme",
        "theme_dark": "Executive Dark",
        "theme_light": "Professional Light",
        "engine_select": "Active AI Engine",
        "speed_select": "Analysis Depth",
        "placeholder": "Enter URL for security authentication...",
        "btn_scan": "ACTIVATE SCAN ENGINE",
        "status_init": "Activating analysis engine...",
        "status_lexical": "Lexical Pattern Mapping...",
        "status_neural": "Evaluating Neural Weights...",
        "score_title": "Security Rating",
        "safe_text": "SECURE",
        "danger_text": "MALICIOUS",
        "score_desc": "Predicted trust score based on domain lexical features.",
        "analysis_title": "DETAILED RISK MATRIX",
        "metric_len": "URL Length",
        "metric_special": "Special Chars",
        "metric_prob": "Threat Probability",
        "metric_https": "Protocol",
        "radar_cats": ['Length', 'Subdomain', 'Digits', 'Protocol', 'IP Identity'],
        "logs_title": "SECURITY LOGS",
        "footer": "SENTINEL ELITE • ENTERPRISE SECURITY • 2026"
    }
}

# ---------------------------------------------------------
# CORE ENGINE
# ---------------------------------------------------------
@st.cache_resource
def get_detector():
    detector = URLDetector()
    if not detector.load_models():
        detector.train("url_data.csv")
    return detector

detector = get_detector()
stats = detector.get_system_stats()

if 'logs' not in st.session_state:
    st.session_state.logs = [f"[{datetime.now().strftime('%H:%M:%S')}] System Initialized."]
if 'lang' not in st.session_state:
    st.session_state.lang = "vi"
if 'theme' not in st.session_state:
    st.session_state.theme = "dark"

def add_log(msg):
    st.session_state.logs.append(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
    if len(st.session_state.logs) > 30: st.session_state.logs.pop(0)

# 1. Immediate reactive state handlers
def on_lang_change():
    st.session_state.lang = "vi" if st.session_state.new_lang == "Tiếng Việt" else "en"

def on_theme_change():
    # We need to map the translated labels back to keys
    L_tmp = LANG_DATA[st.session_state.lang]
    theme_rev_map = {L_tmp['theme_dark']: "dark", L_tmp['theme_light']: "light"}
    st.session_state.theme = theme_rev_map.get(st.session_state.new_theme, "dark")

# ---------------------------------------------------------
# THEME CONFIGURATION (ROCK-SOLID REACTIVE)
# ---------------------------------------------------------
theme = st.session_state.theme
L = LANG_DATA[st.session_state.lang]

if theme == "dark":
    main_bg = "radial-gradient(circle at top right, #0a0f1e, #05070a)"
    sidebar_bg = "rgba(10, 15, 30, 0.95)"
    card_bg = "rgba(255, 255, 255, 0.03)"
    card_border = "rgba(255, 255, 255, 0.08)"
    text_main = "#e6edf3"
    accent = "#00d4ff"
    grad_start, grad_end = "#00d4ff", "#8844ff"
    input_bg = "rgba(255, 255, 255, 0.05)"
    input_border = "rgba(255, 255, 255, 0.1)"
    plotly_tpl = "plotly_dark"
else: # Professional Executive Light
    main_bg = "#e2e7ed"
    sidebar_bg = "#0f172a"
    card_bg = "#f0f3f7"
    card_border = "#c8d0dc"
    text_main = "#0f172a" 
    accent = "#2563eb"
    grad_start, grad_end = "#1e40af", "#3b82f6"
    input_bg = "#f0f3f7"
    input_border = "#b0bac8"
    plotly_tpl = "plotly_white"

# ---------------------------------------------------------
# CSS: GLASSMORPHISM & ENTERPRISE AESTHETIC
# ---------------------------------------------------------
st.markdown(f"""
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800;900&display=swap" rel="stylesheet">
<style>
    /* Main App Background */
    .stApp {{
        background: {main_bg} !important;
        font-family: 'Outfit', sans-serif !important;
        color: {text_main} !important;
    }}
    
    #MainMenu {{visibility: hidden;}}
    footer {{visibility: hidden;}}
    header {{background: transparent !important;}}
    
    /* Enhance the sidebar toggle button */
    button[kind="headerNoContext"] {{
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 8px !important;
        margin: 15px !important;
        color: white !important;
        cursor: pointer !important;
    }}
    
    /* Private Sidebar Styling */
    [data-testid="stSidebar"] {{
        background: {sidebar_bg} !important;
        border-right: 1px solid rgba(255,255,255,0.1);
        backdrop-filter: blur(20px);
    }}
    
    /* Ensure sidebar text stays readable */
    [data-testid="stSidebar"] .stMarkdown p, 
    [data-testid="stSidebar"] label, 
    [data-testid="stSidebar"] span {{
        color: {"white" if theme == "light" or theme == "dark" else text_main} !important;
    }}

    /* Specific Sidebar Input Styling (Dark theme inputs for dark sidebar) */
    [data-testid="stSidebar"] div[data-baseweb="select"] > div {{
        background-color: rgba(255, 255, 255, 0.05) !important;
        color: white !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
    }}
    
    [data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] svg {{
        fill: white !important;
    }}
    
    /* Navigation Sidebar Area */
    [data-testid="stSidebar"] [data-testid="stVerticalBlock"] > div:first-child {{
        padding-top: 1rem;
    }}
    
    /* Premium Dashboard Cards */
    .metric-card {{
        background: {card_bg};
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        display: flex;
        flex-direction: column;
        justify-content: center;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }}
    
    .metric-card:hover {{
        transform: translateY(-5px) scale(1.02);
        box-shadow: 0 15px 40px rgba(0, 212, 255, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }}
    
    .main-score-card {{
        background: {card_bg};
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 40px 20px;
        text-align: center;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        transition: all 0.5s ease;
        animation: slideInLeft 0.8s ease forwards;
    }}

    .metric-grid {{
        display: grid; 
        grid-template-columns: 1fr 1fr; 
        grid-template-rows: 1fr 1fr; 
        gap: 20px; 
        height: 100%;
    }}

    .metric-card:nth-child(1) {{ animation: fadeInUp 0.5s ease 0.1s forwards; opacity: 0; }}
    .metric-card:nth-child(2) {{ animation: fadeInUp 0.5s ease 0.2s forwards; opacity: 0; }}
    .metric-card:nth-child(3) {{ animation: fadeInUp 0.5s ease 0.3s forwards; opacity: 0; }}
    .metric-card:nth-child(4) {{ animation: fadeInUp 0.5s ease 0.4s forwards; opacity: 0; }}

    @keyframes slideInLeft {{
        from {{ opacity: 0; transform: translateX(-30px); }}
        to {{ opacity: 1; transform: translateX(0); }}
    }}

    @keyframes fadeInUp {{
        from {{ opacity: 0; transform: translateY(20px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    
    /* Custom Sidebar Modules */
    .sb-module {{
        background: {text_main}05;
        border-radius: 12px;
        padding: 15px;
        margin-bottom: 20px;
        border: 1px solid {text_main}0d;
    }}
    
    .status-dot {{
        height: 8px;
        width: 8px;
        background-color: #00ff88;
        border-radius: 50%;
        display: inline-block;
        margin-right: 8px;
        box-shadow: 0 0 10px #00ff88;
    }}
    
    /* Typography */
    .grad-text {{
        background: linear-gradient(135deg, {grad_start}, {grad_end});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 900;
    }}
    
    .stTextInput > div > div > input {{
        background: {input_bg} !important;
        border: 1px solid {input_border} !important;
        border-radius: 12px !important;
        color: {text_main} !important;
        padding: 16px 20px !important; 
        font-size: 15px !important;
        font-weight: 500 !important;
        caret-color: {text_main} !important;
    }}

    .stTextInput > label {{
        font-size: 13px !important;
        font-weight: 700 !important;
        letter-spacing: 1px !important;
        text-transform: uppercase !important;
        opacity: 0.6 !important;
        margin-bottom: 8px !important;
        color: {text_main} !important;
    }}

    .stTextInput > div > div > input::placeholder {{
        color: #64748b !important;
    }}
    
    /* Target all main-area selectboxes and dropdowns */
    [data-testid="stMain"] div[data-baseweb="select"] > div {{
        background-color: {input_bg} !important;
        color: {text_main} !important;
        border-radius: 12px !important;
        border: 1px solid {input_border} !important;
    }}
    
    [data-testid="stMain"] div[data-testid="stMarkdownContainer"] p {{
        color: {text_main} !important;
    }}

    .stTextInput > div > div > input:focus {{
        border-color: {accent} !important;
        box-shadow: 0 0 15px {accent}55 !important;
        transition: all 0.3s ease;
    }}
    
    /* Global Pointer Cursor for all buttons */
    button {{
        cursor: pointer !important;
    }}

    /* Button Styling */
    div.stButton > button {{
        background: linear-gradient(135deg, {grad_start}, {grad_end}) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 16px 30px !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 1.5px !important;
        font-size: 14px !important;
        box-shadow: 0 8px 20px {accent}33 !important;
        transition: all 0.3s ease !important;
        cursor: pointer !important;
    }}
    
    div.stButton > button:hover {{
        box-shadow: 0 12px 35px {accent}88 !important;
        transform: translateY(-2px) scale(1.02) !important;
    }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# SIDEBAR: THE COMMAND CENTER
# ---------------------------------------------------------
with st.sidebar:
    st.markdown(f"<h1 style='text-align: center; font-size: 60px; color: {accent}; margin-bottom:0;'>🛡️</h1>", unsafe_allow_html=True)
    st.markdown(f"<h2 style='text-align: center; margin-top:-10px; font-weight:800; letter-spacing:2px;'>SENTINEL <span style='color:{accent}'>ELITE</span></h2>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    L = LANG_DATA[st.session_state.lang]
    
    # Navigation Radio
    app_mode = st.radio(L['nav_title'], [L['nav_scan'], L['nav_stats'], L['nav_gov']])
    
    st.markdown("---")
    
    # System Health Module
    st.markdown(f"<p style='font-size:12px; font-weight:800; opacity:0.5; margin-bottom:10px;'>{L['sys_status']}</p>", unsafe_allow_html=True)
    with st.container():
        st.markdown(f"""
        <div class="sb-module">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                <span style="font-size:14px; opacity:0.8;">{L['health']}</span>
                <span style="color:#00ff88; font-size:12px; font-weight:700;"><span class="status-dot"></span>{L['healthy']}</span>
            </div>
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <span style="font-size:14px; opacity:0.8;">{L['dataset']}</span>
                <span style="font-weight:700;">{stats['Dataset Size']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    # Configuration Module
    st.markdown(f"<p style='font-size:12px; font-weight:800; opacity:0.5; margin-bottom:10px;'>{L['settings']}</p>", unsafe_allow_html=True)
    with st.container():
        # Language Selector with icon and callback
        st.selectbox(f"🌐 {L['lang_select']}", ["Tiếng Việt", "English"], 
                    index=0 if st.session_state.lang == "vi" else 1, 
                    key="new_lang", on_change=on_lang_change)
        
        # Theme Selector with icon and callback
        theme_options = [L['theme_dark'], L['theme_light']]
        st.selectbox(f"🎨 {L['theme_select']}", theme_options, 
                    index=0 if st.session_state.theme == "dark" else 1, 
                    key="new_theme", on_change=on_theme_change)
        
        st.markdown("<div style='margin-bottom: 20px;'></div>", unsafe_allow_html=True)
        
        selected_model = st.selectbox(f"🧠 {L['engine_select']}", list(detector.models.keys()))
        scan_speed = st.select_slider(f"⚡ {L['speed_select']}", options=["Turbo", "Normal", "Deep"], value="Normal")

    # Security Log Module (Mini)
    st.markdown(f"<p style='font-size:12px; font-weight:800; opacity:0.5; margin-bottom:10px;'>{L['logs_title']}</p>", unsafe_allow_html=True)
    log_text = "<br>".join(st.session_state.logs[::-1][:5])
    st.markdown(f"""
    <div style="background:rgba(0,0,0,0.3); border-radius:8px; padding:10px; font-family:monospace; font-size:9px; color:#7ee787; border:1px solid rgba(126,231,135,0.1);">
        {log_text}
    </div>
    """, unsafe_allow_html=True)

# ---------------------------------------------------------
# MAIN AREA
# ---------------------------------------------------------

if app_mode == L['nav_scan']:
    # Hero / Header
    st.markdown(f"""
        <div style='text-align: center; padding: 2rem 0 1rem 0;'>
            <h1 style='font-size: 48px; margin-bottom: 6px;' class='grad-text'>{L['title']}</h1>
            <p style='font-size: 16px; opacity: 0.6; color: {text_main};'>{L['subtitle']}</p>
        </div>
    """, unsafe_allow_html=True)
    
    # Input & Button inside a centered container
    col_left, col_center, col_right = st.columns([1.2, 3, 1.2])
    with col_center:
        url_input = st.text_input("🔗 TARGET URL", placeholder=L['placeholder'])

        analyze_btn = st.button(L['btn_scan'], use_container_width=True)
        
        # Status bar
        st.markdown(f"""
            <div style='display:flex; justify-content:center; gap:28px; margin-top:20px; font-size:11px; letter-spacing:1.5px; color:{text_main}; opacity:0.4; font-weight:600;'>
                <span>🛡️ {selected_model.upper()}</span>
                <span>⚡ {scan_speed.upper()}</span>
                <span>🔒 AES-256</span>
            </div>
        """, unsafe_allow_html=True)

    # State Persistence for Reruns (Theme/Lang change)
    if analyze_btn and url_input:
        st.session_state.active_url = url_input
        st.session_state.play_animation = True
    
    active_url = st.session_state.get("active_url", "")
    
    # Core Execution
    if active_url:
        if st.session_state.get("play_animation", False):
            add_log(f"Scan Initiated: {active_url}")
            
            # Professional Simulation
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            delays = {"Turbo": 0.05, "Normal": 0.1, "Deep": 0.2}
            for i in range(101):
                time.sleep(delays[scan_speed])
                progress_bar.progress(i)
                if i < 30: status_text.markdown(f"<p style='text-align:center;'>{L['status_init']} ({i}%)</p>", unsafe_allow_html=True)
                elif i < 70: status_text.markdown(f"<p style='text-align:center;'>{L['status_lexical']} ({i}%)</p>", unsafe_allow_html=True)
                else: status_text.markdown(f"<p style='text-align:center;'>{L['status_neural']} ({i}%)</p>", unsafe_allow_html=True)
            
            progress_bar.empty()
            status_text.empty()
            st.session_state.play_animation = False
            
        try:
            result, prob = detector.predict(active_url, selected_model)
            
            if result is None:
                st.error("⚠️ Hệ thống mô hình đang khởi động. Vui lòng thử lại sau.")
            else:
                url_input = active_url  # Update local reference for the heuristics below
                features = detector.extract_features(active_url)
                
                # --- REFINED THREAT INTELLIGENCE HEURISTICS ---
                from urllib.parse import urlparse
                url_lower = url_input.lower()
                heuristic_penalty = 0.0
                
                suspicious_keywords = ['login', 'verify', 'update', 'secure', 'account', 'banking', 'gift', 'free', 'wallet', 'auth']
                free_hosts = ['vercel.app', 'ngrok', 'herokuapp', 'github.io', '000webhost', 'repl.co', 'onrender', 'firebaseapp']
                
                try:
                    parsed = urlparse(url_lower)
                    domain = parsed.netloc
                    
                    is_free_host = any(host in domain for host in free_hosts)
                    has_sus_kw = any(kw in url_lower for kw in suspicious_keywords)
                    domain_hyphens = domain.count('-')
                    
                    # Smart Vercel/FreeHost Exception:
                    # Free hosts are common for devs. Only penalize if the subdomain is gibberish/long 
                    # (>32 chars), has too many hyphens, or contains phishing keywords.
                    if is_free_host:
                        if len(domain) > 32 or domain_hyphens >= 3 or has_sus_kw:
                            heuristic_penalty += 0.45  # Malicious free-host pattern
                    else:
                        if has_sus_kw:
                            heuristic_penalty += 0.30
                            
                    # Global hyphen-stuffing rule (auto-generated domains)
                    if domain_hyphens >= 4:
                        heuristic_penalty += 0.20
                        
                    if len(domain) > 40:
                        heuristic_penalty += 0.20
                        
                    # Fake/Invalid TLD check (Real TLDs like .com, .net do not contain numbers)
                    domain_parts = domain.split('.')
                    if len(domain_parts) > 1:
                        tld = domain_parts[-1]
                        if any(c.isdigit() for c in tld):
                            heuristic_penalty += 0.60  # Massive penalty for fake TLDs mixed with numbers
                        
                except Exception:
                    pass
                
                # Adjust final probability combining ML + Heuristics
                final_prob = min(0.98, prob[1] + heuristic_penalty)
                is_safe = final_prob < 0.5
                score = int((1 - final_prob) * 100)
                
                protocol = "HTTPS" if features[7] == 1 else "HTTP"
                color = "#10b981" if is_safe else "#ef4444"
                badge_bg = "rgba(16,185,129,0.1)" if is_safe else "rgba(239,68,68,0.1)"
                badge_border = "rgba(16,185,129,0.3)" if is_safe else "rgba(239,68,68,0.3)"
                
                st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)
                
                # ===== UNIFIED HTML DASHBOARD FOR PERFECT ALIGNMENT =====
                status_label = L['safe_text'] if is_safe else L['danger_text']
                status_icon = "✅" if is_safe else "⚠️"
                
                html_dashboard = f"""
<div style="display: grid; grid-template-columns: 1fr 1.5fr; gap: 20px; align-items: stretch;">
<div class="main-score-card" style="border-color: {badge_border}; box-shadow: 0 4px 30px {badge_bg};">
<p style="font-size:12px; font-weight:700; text-transform:uppercase; letter-spacing:2px; color:{text_main}; opacity:0.6; margin-bottom:16px;">{L['score_title']}</p>
<h1 style="font-size:88px; color:{color}; margin:0; line-height:1; font-weight:900;">{score}</h1>
<div style="background:{badge_bg}; border:1px solid {badge_border}; border-radius:8px; padding:6px 16px; margin-top:14px; box-shadow: 0 0 15px {badge_bg};">
<span style="color:{color}; letter-spacing:2px; font-weight:800; font-size:13px;">{status_icon} {status_label}</span>
</div>
<p style="font-size:12px; color:{text_main}; opacity:0.6; margin-top:14px; margin-bottom:0; line-height:1.5;">{L['score_desc']}</p>
</div>
<div class="metric-grid">
<div class="metric-card">
<span style="font-size:12px; color:{text_main}; opacity:0.6; margin-bottom:8px;">{L['metric_len']}</span>
<span style="font-size:28px; font-weight:800; color:{text_main}; line-height:1.2;">{features[0]} chars</span>
</div>
<div class="metric-card">
<span style="font-size:12px; color:{text_main}; opacity:0.6; margin-bottom:8px;">{L['metric_special']}</span>
<span style="font-size:28px; font-weight:800; color:{text_main}; line-height:1.2;">{features[9]}</span>
</div>
<div class="metric-card">
<span style="font-size:12px; color:{text_main}; opacity:0.6; margin-bottom:8px;">{L['metric_https']}</span>
<span style="font-size:28px; font-weight:800; color:{text_main}; line-height:1.2;">{protocol}</span>
</div>
<div class="metric-card">
<span style="font-size:12px; color:{text_main}; opacity:0.6; margin-bottom:8px;">{L['metric_prob']}</span>
<span style="font-size:28px; font-weight:800; color:{text_main}; line-height:1.2;">{final_prob:.1%}</span>
</div>
</div>
</div>
"""
                st.markdown(html_dashboard, unsafe_allow_html=True)

                radar_data = [
                    min(features[0]/150, 1),
                    min(features[1]/5, 1),
                    min(features[8]/20, 1),
                    features[7],
                    features[10]
                ]
                
                fig = go.Figure(data=go.Scatterpolar(
                  r=radar_data,
                  theta=L['radar_cats'],
                  fill='toself',
                  line=dict(color=accent, width=3),
                  fillcolor=f'rgba({int(accent[1:3], 16)}, {int(accent[3:5], 16)}, {int(accent[5:7], 16)}, 0.35)' if accent.startswith('#') else 'rgba(0, 212, 255, 0.35)',
                  marker=dict(size=6, color=accent)
                ))
                fig.update_layout(
                  polar=dict(
                    radialaxis=dict(visible=False, range=[0, 1]),
                    angularaxis=dict(
                        gridcolor="rgba(128,128,128,0.2)",
                        linecolor="rgba(128,128,128,0.2)",
                        tickfont=dict(size=14, color=text_main, family="Outfit")
                    ),
                    bgcolor="rgba(0,0,0,0)"
                  ),
                  showlegend=False,
                  paper_bgcolor="rgba(0,0,0,0)",
                  font=dict(color=text_main, size=14, family="Outfit"),
                  margin=dict(l=30, r=30, t=20, b=20),  # Adjusted margins to let it breathe
                  height=400
                )
                
                # --- PROFESSIONAL TWO-COLUMN RADAR LAYOUT ---
                L_insight_title = "KẾT LUẬN TRINH SÁT" if st.session_state.lang == "vi" else "AI RECONNAISSANCE"
                L_safe_title = "Định danh Đáng tin cậy" if st.session_state.lang == "vi" else "Trusted Identity"
                L_safe_desc = "Cấu trúc phân bổ chuẩn mực. Biểu đồ Radar cho thấy các vector rủi ro đều hội tụ an toàn ở vùng tâm tối thiểu, không có thành phần phình to bất thường." if st.session_state.lang == "vi" else "Standard structure. Radar chart shows all risk vectors safely converging at the core."
                L_danger_title = "Dấu hiệu Cảnh báo Phishing" if st.session_state.lang == "vi" else "Phishing Warning Signs"
                L_danger_desc = "Phát hiện ngưỡng rủi ro bị phá vỡ trên cấu trúc. Mảng Radar bị kéo lệch chứng tỏ sự chắp vá cấu trúc, nguy cơ cao là điểm mù lợi dụng lừa đảo." if st.session_state.lang == "vi" else "Risk thresholds breached. The distorted Radar polygon strongly signals a patched malicious structure."
                L_guide_title = "Cách đọc Ma trận Trinh sát" if st.session_state.lang == "vi" else "How to Read the Matrix"
                L_guide_desc = "Mỗi trục là một dimension đánh giá tàng hình. Khi đa giác biến dạng (kéo dài thành gai nhọn), đó là lúc hệ thống AI bóc trần được thủ đoạn nhồi nhét của hacker." if st.session_state.lang == "vi" else "Each axis is a dimension. A deformed, spiking polygon exposes the hacker's stuffing tactics."
                
                insight_icon, insight_title_text, insight_desc = ("🛡️", L_safe_title, L_safe_desc) if is_safe else ("🚨", L_danger_title, L_danger_desc)
                insight_color = "#10b981" if is_safe else "#ef4444"
                
                st.markdown("<div style='height: 50px;'></div>", unsafe_allow_html=True)
                
                col_radar, col_insight = st.columns([1.1, 1])
                with col_radar:
                    # Title alignment closer to chart
                    st.markdown(f"<p style='text-align:center; font-size:14px; font-weight:800; text-transform:uppercase; letter-spacing:3px; color:{text_main}; opacity:0.7; margin-bottom:-20px; margin-top:0px;'>{L['analysis_title']}</p>", unsafe_allow_html=True)
                    st.plotly_chart(fig, use_container_width=True)
                    
                with col_insight:
                    threat_width = max(final_prob * 100, 2)
                    html_insight = f"""
<div style="height: 100%; display: flex; flex-direction: column; justify-content: center; padding-top: 10px;">
<div class="metric-card" style="text-align:left; align-items:flex-start; padding: 36px; animation: fadeInUp 0.6s ease 0.4s forwards; opacity: 0; backdrop-filter: blur(20px);">
<h3 style="font-size:14px; font-weight:900; text-transform:uppercase; letter-spacing:2px; opacity:0.6; margin-bottom:24px; color:{text_main}; margin-top:0;">{L_insight_title}</h3>
<div style="display:flex; align-items:flex-start; margin-bottom:20px;">
<span style="font-size:28px; margin-right:16px;">{insight_icon}</span>
<div>
<strong style="color:{insight_color}; font-size:18px; letter-spacing:0.5px; line-height: 1.4;">{insight_title_text}</strong>
<p style="font-size:15px; opacity:0.85; margin-top:10px; line-height:1.7; font-weight:400; color:{text_main};">{insight_desc}</p>
</div>
</div>
<div style="background: rgba(0,0,0,0.15); border-radius: 12px; padding: 16px 20px; width: 100%; border: 1px solid rgba(255,255,255,0.05); margin-bottom: 20px;">
<div style="display:flex; justify-content: space-between; font-size: 13px; font-weight: 700; margin-bottom: 10px; letter-spacing: 1px; color:{text_main}; opacity: 0.8;">
<span>{ 'CHỈ SỐ RỦI RO CỐT LÕI' if st.session_state.lang == 'vi' else 'CORE THREAT INDEX'}</span>
<span style="color: {insight_color};">{final_prob:.1%}</span>
</div>
<div style="width: 100%; height: 8px; background: rgba(255,255,255,0.05); border-radius: 10px; overflow: hidden; border: 1px solid rgba(0,0,0,0.2);">
<div style="width: {threat_width}%; height: 100%; background: {insight_color}; box-shadow: 0 0 10px {insight_color}; transition: width 1s cubic-bezier(0.4, 0, 0.2, 1);"></div>
</div>
</div>
<div style="width:100%; height:1px; background:rgba(255,255,255,0.08); margin: 5px 0 20px 0;"></div>
<div style="display:flex; align-items:flex-start;">
<span style="font-size:22px; margin-right:16px; opacity:0.8;">🧭</span>
<div>
<strong style="color:{accent}; font-size:15px; letter-spacing:0.5px;">{L_guide_title}</strong>
<p style="font-size:14px; opacity:0.6; margin-top:8px; line-height:1.5; font-weight:300; color:{text_main}; margin-bottom:0;">{L_guide_desc}</p>
</div>
</div>
</div>
</div>
"""
                    st.markdown(html_insight, unsafe_allow_html=True)
                    
        except Exception as e:
            st.error(f"Analysis failed: {str(e)}")
            add_log(f"Error: {str(e)}")

elif app_mode == L['nav_stats']:
    st.markdown(f"<h1 class='grad-text' style='font-size:48px;'>INTELLIGENCE HUB</h1>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1.5, 1])
    
    with col1:
        st.subheader("Model Benchmark Matrix")
        if not detector.metrics.empty:
            df_plot = detector.metrics.melt(id_vars="Model", var_name="Metric", value_name="Score")
            fig = px.bar(df_plot, x="Metric", y="Score", color="Model", barmode="group",
                         template=plotly_tpl, color_discrete_sequence=[grad_start, grad_end, '#10b981'])
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        
    with col2:
        st.subheader("Feature Weights (RF)")
        feat_imp = detector.get_feature_importance()
        if feat_imp is not None:
            fig_pie = px.pie(feat_imp.head(5), values='Importance', names='Feature', 
                             hole=0.6, template=plotly_tpl, color_discrete_sequence=px.colors.sequential.Tealgrn)
            fig_pie.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0), paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_pie, use_container_width=True)
            
            for index, row in feat_imp.head(3).iterrows():
                st.markdown(f"<div style='display:flex; justify-content:space-between;'><span>{row['Feature']}</span><span style='color:{accent};'>{row['Importance']:.1%}</span></div>", unsafe_allow_html=True)

elif app_mode == L['nav_gov']:
    st.markdown(f"<h1 class='grad-text' style='font-size:48px;'>MODEL GOVERNANCE</h1>", unsafe_allow_html=True)
    
    st.markdown("### Active Models Registry")
    st.dataframe(detector.metrics, use_container_width=True)
    
    st.markdown("---")
    st.markdown("### System Log Archive")
    st.code("\n".join(st.session_state.logs), language="text")

# FOOTER
st.markdown(f"<br><br><p style='text-align:center; opacity:0.3; font-size:12px; letter-spacing:2px;'>{L['footer']}</p>", unsafe_allow_html=True)
