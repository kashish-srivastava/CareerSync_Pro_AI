import streamlit as st
from streamlit_option_menu import option_menu
import pdfplumber
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from sentence_transformers import SentenceTransformer, util
import db_manager 
import random
from datetime import datetime

# --- ⚡ PERFORMANCE CONFIG ---
@st.cache_resource
def load_ai_model():
    return SentenceTransformer('paraphrase-MiniLM-L3-v2')

model = load_ai_model()

@st.cache_data
def extract_text_from_pdf(file):
    try:
        with pdfplumber.open(file) as pdf:
            return " ".join([page.extract_text() or "" for page in pdf.pages])
    except: return ""

# --- 🎨 UI CONFIG ---
st.set_page_config(page_title="CareerSync Pro AI", layout="wide", page_icon="🚀")

st.markdown("""
    <style>
    .hero-section {
        background: rgba(255, 255, 255, 0.03);
        padding: 60px; border-radius: 30px; border: 1px solid rgba(255, 255, 255, 0.1);
        text-align: center; margin-top: 50px; box-shadow: 0 20px 50px rgba(0,0,0,0.3);
    }
    .hero-icon { font-size: 80px; margin-bottom: 10px; filter: drop-shadow(0 0 15px #00f2fe); }
    
    .auth-container {
        background: rgba(255, 255, 255, 0.05);
        padding: 30px; border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.1);
    }
    label { font-size: 20px !important; font-weight: 500 !important; color: #e2e8f0 !important; }
    .stTabs [data-baseweb="tab"] { font-size: 18px !important; font-weight: 600 !important; }
    .stTextInput input { font-size: 16px !important; height: 45px !important; }

    .stApp { 
    background: linear-gradient(135deg, #0ea5e9 0%, #6366f1 40%, #8b5cf6 70%, #ec4899 100%);
    color: #e0e0e0; 
}
    .main-title {
        font-size: 80px !important; font-weight: 800;
        background: linear-gradient(to right, #00f2fe, #4facfe, #a855f7);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .feature-card {
        background: rgba(255, 255, 255, 0.05);
        padding: 25px; border-radius: 20px; border: 1px solid rgba(255, 255, 255, 0.1);
        text-align: center; transition: 0.3s;
    }
    .stButton>button { 
        background: linear-gradient(135deg, #00f2fe 0%, #4facfe 100%); 
        color: white; border-radius: 50px; font-weight: bold; border: none;
        padding: 12px 50px; font-size: 20px !important;
    }
    .interview-q { background: rgba(255, 255, 255, 0.07); padding: 15px; border-radius: 12px; border-left: 5px solid #a855f7; margin-bottom: 10px; }
    .roadmap-item { background: rgba(0, 242, 254, 0.1); padding: 10px; border-radius: 10px; border-left: 4px solid #00f2fe; margin-bottom: 10px; }
    .info-box { background: rgba(255, 255, 255, 0.05); padding: 20px; border-radius: 15px; border: 1px solid #4facfe; margin-top: 10px; }
    
    .profile-stat-box {
        background: rgba(255, 255, 255, 0.04);
        padding: 20px; border-radius: 15px; border-bottom: 3px solid #00f2fe;
    }
    .report-badge {
        background: #00f2fe; color: #0f172a; padding: 4px 15px; border-radius: 20px; font-size: 14px; font-weight: bold;
    }
    .report-card {
        background: rgba(255, 255, 255, 0.07); 
        padding: 40px; border-radius: 25px; 
        border: 1px solid rgba(255, 255, 255, 0.1);
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }
    </style>
    """, unsafe_allow_html=True)

db_manager.init_db()

if "page_state" not in st.session_state: st.session_state["page_state"] = "grand_welcome"
if "logged_in" not in st.session_state: st.session_state["logged_in"] = False
if "selected_skills" not in st.session_state: st.session_state["selected_skills"] = ["Python", "SQL"]
if "academic_year" not in st.session_state: st.session_state["academic_year"] = "Final Year"

# 1. WELCOME PAGE
if st.session_state["page_state"] == "grand_welcome":
    st.markdown('<div class="hero-section"><div class="hero-icon">💎</div><h1 class="main-title">CareerSync Pro AI</h1></div>', unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 0.8, 1])
    with col2:
        if st.button("Initialize Platform →"):
            st.session_state["page_state"] = "original_intro"
            st.rerun()

# 2. INTRO PAGE
elif st.session_state["page_state"] == "original_intro":
    st.markdown('<div style="text-align:center; padding-top:50px;"><h1 class="main-title">CareerSync Pro AI</h1><h3>Next-Gen AI Career Intelligence</h3></div>', unsafe_allow_html=True)
    if st.button("Launch Platform 🚀"):
        st.session_state["page_state"] = "auth"
        st.rerun()
    col_f1, col_f2, col_f3 = st.columns(3)
    with col_f1: st.markdown('<div class="feature-card"><h3>🎯</h3><h4>Smart Analysis</h4></div>', unsafe_allow_html=True)
    with col_f2: st.markdown('<div class="feature-card"><h3>📊</h3><h4>Growth Tracking</h4></div>', unsafe_allow_html=True)
    with col_f3: st.markdown('<div class="feature-card"><h3>🏢</h3><h4>Recruiter Hub</h4></div>', unsafe_allow_html=True)

# 3. SECURE PORTAL
elif st.session_state["page_state"] == "auth" and not st.session_state["logged_in"]:
    col1, col2, col3 = st.columns([1, 1.5, 1])
    with col2:
        st.markdown('<div class="auth-container"><h2 style="text-align:center;">🔐 Secure Portal</h2>', unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["🔑 LOGIN", "📝 REGISTER"])
        with tab1:
            u, p = st.text_input("Username", key="l_u"), st.text_input("Password", type="password", key="l_p")
            if st.button("ACCESS DASHBOARD"):
                if db_manager.login_user(u, p):
                    st.session_state.update({"logged_in": True, "username": u, "page_state": "app"})
                    st.rerun()
        with tab2:
            nu, np = st.text_input("New Username", key="r_u"), st.text_input("New Password", type="password", key="r_p")
            if st.button("REGISTER NOW"):
                if db_manager.add_user(nu, np): st.success("Account Created!")
        st.markdown('</div>', unsafe_allow_html=True)

# 4. MAIN APP
elif st.session_state["logged_in"]:
    skills_count = len(st.session_state["selected_skills"])
    maturity_score = 50 + (skills_count * 5) 
    if maturity_score > 100: maturity_score = 100

    with st.sidebar:
        st.markdown(f"### 👋 Hi, {st.session_state['username']}")
        selected = option_menu(
            "Main Menu", 
            ["Profile Management", "Skill Assessment", "Reports", "Dashboard", "AI Interview Prep", "Recruiter Hub", "History"], 
            icons=['person-badge', 'clipboard-check', 'file-earmark-medical', 'speedometer2', 'chat-dots', 'people', 'clock-history'],
            menu_icon="cast", default_index=3
        )
        if st.button("Logout"):
            st.session_state.update({"logged_in": False, "page_state": "grand_welcome"})
            st.rerun()

    if selected == "Profile Management":
        st.title("👤 Advanced Portfolio Core")
        st.write("Manage your digital professional identity.")
        c1, c2, c3 = st.columns(3)
        with c1: st.markdown(f'<div class="profile-stat-box"><h4>Profile Maturity</h4><h2 style="color:#00f2fe;">{maturity_score}%</h2></div>', unsafe_allow_html=True)
        with c2: st.markdown(f'<div class="profile-stat-box"><h4>Academic Status</h4><h2 style="color:#a855f7;">{st.session_state["academic_year"]}</h2></div>', unsafe_allow_html=True)
        with c3: st.markdown(f'<div class="profile-stat-box"><h4>Skill Verified</h4><h2 style="color:#4facfe;">{skills_count} Tags</h2></div>', unsafe_allow_html=True)

        with st.container():
            st.markdown("### 🛠️ Professional Identity Configuration")
            col_a, col_b = st.columns(2)
            with col_a:
                st.text_input("Canonical Name", value=st.session_state['username'])
                st.text_input("Primary University", value="BCA Institute of Technology")
                updated_skills = st.multiselect("Core Tech Stack", ["Python", "Flask", "Django", "SQL", "Streamlit", "React", "Cloud", "Pandas", "PowerBI"], default=st.session_state["selected_skills"])
            with col_b:
                st.text_area("Bio/Objective", "Final year BCA student specializing in Full Stack Development and Data Science...", height=115)
                updated_year = st.selectbox("Academic Year", ["1st Year", "2nd Year", "3rd Year", "Final Year"], index=["1st Year", "2nd Year", "3rd Year", "Final Year"].index(st.session_state["academic_year"]))
            
            if st.button("Synchronize Profile ✅"):
                st.session_state["selected_skills"] = updated_skills
                st.session_state["academic_year"] = updated_year
                st.toast("Profile data synced with AI Core!")
                st.rerun()

    elif selected == "Skill Assessment":
        st.title("🧠 Cognitive & Technical Assessment")
        col_q, col_v = st.columns([1, 1])
        with col_q:
            st.subheader("Assessment Matrix")
            logic = st.select_slider("1. Logical Reasoning & Problem Solving", options=["Beginner", "Intermediate", "Advanced", "Elite"])
            coding = st.select_slider("2. System Design & Coding Speed", options=["Beginner", "Intermediate", "Advanced", "Elite"])
            soft_skills = st.select_slider("3. Communication & Leadership", options=["Beginner", "Intermediate", "Advanced", "Elite"])
            if st.button("Finalize Assessment ⚡"): st.balloons()
        with col_v:
            st.subheader("Your Competency Radar")
            lvl_map = {"Beginner": 25, "Intermediate": 55, "Advanced": 80, "Elite": 100}
            fig = go.Figure(data=go.Scatterpolar(r=[lvl_map[logic], lvl_map[coding], lvl_map[soft_skills], 70, 60], theta=['Logic', 'Coding', 'Communication', 'Database', 'Frontend'], fill='toself', line_color='#00f2fe'))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 100])), paper_bgcolor="rgba(0,0,0,0)", font_color="white", height=350)
            st.plotly_chart(fig, use_container_width=True)

    elif selected == "Reports":
        st.title("📄 Professional Career Analytics")
        report_id = f"#CS-2026-{random.randint(1000, 9999)}"
        st.markdown(f"""
        <div class="report-card">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <h2 style="color:#00f2fe; margin:0;">Career Audit Report</h2>
                <span class="report-badge">STATUS: VERIFIED</span>
            </div>
            <p style="color:#94a3b8; font-family:monospace; margin-top:5px;">Report ID: {report_id}</p>
            <hr style="opacity:0.1; margin:25px 0;">
            <div style="display:flex; gap:50px;">
                <div style="flex:1;">
                    <p style="margin-bottom:5px; color:#cbd5e1; font-size:12px; letter-spacing:1px;">CANDIDATE</p>
                    <h3 style="margin:0;">{st.session_state['username'].upper()}</h3>
                </div>
                <div style="flex:1;">
                    <p style="margin-bottom:5px; color:#cbd5e1; font-size:12px; letter-spacing:1px;">MAJOR FOCUS</p>
                    <h3 style="margin:0;">Full Stack & AI Engineering</h3>
                </div>
            </div>
            <div style="display:flex; gap:20px; margin-top:40px;">
                <div style="text-align:center; flex:1; background:rgba(0,242,254,0.05); padding:25px; border-radius:20px; border:1px solid rgba(0,242,254,0.2);">
                    <p style="font-size:13px; color:#00f2fe; margin:0; letter-spacing:1px;">PLACEMENT READINESS</p>
                    <h1 style="margin:10px 0; font-size:48px;">{maturity_score}%</h1>
                </div>
                <div style="text-align:center; flex:1; background:rgba(168,85,247,0.05); padding:25px; border-radius:20px; border:1px solid rgba(168,85,247,0.2);">
                    <p style="font-size:13px; color:#a855f7; margin:0; letter-spacing:1px;">VERIFIED SKILLS</p>
                    <h1 style="margin:10px 0; font-size:48px;">{skills_count}</h1>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        report_text = f"Report ID: {report_id}\nCandidate: {st.session_state['username']}\nReadiness: {maturity_score}%\nSkills: {skills_count}"
        st.download_button(label="Download Career Audit (TXT) 📥", data=report_text, file_name=f"Career_Audit_{st.session_state['username']}.txt")

    elif selected == "Dashboard":
        st.title("🎯 AI Career Insights")
        c1, c2 = st.columns([1, 1.3], gap="large")
        with c1:
            file = st.file_uploader("Upload Resume (PDF)", type="pdf")
            jd = st.text_area("Job Description", height=200)
            btn = st.button("Deep Scan Profile ✨")
        
        if file and jd and btn:
            text = extract_text_from_pdf(file)
            score = float(util.pytorch_cos_sim(model.encode(text), model.encode(jd))) * 100
            db_manager.add_history(st.session_state["username"], round(score, 2))
            with c2:
                fig = go.Figure(go.Indicator(mode="gauge+number", value=score, title={'text': "Match %"}))
                st.plotly_chart(fig, use_container_width=True)
                if score >= 80: st.success("🎯 Ready for Role.")
                elif score >= 50: st.warning("⚖️ Fit for Intern.")
                else: st.error("📉 Needs Prep.")

            st.divider()
            cola, colb = st.columns([1, 1.5])
            test_skills = ["python", "sql", "machine learning", "flutter", "react", "java", "django", "flask"]
            skill_analysis, missing_list = [], []
            for s in test_skills:
                is_present = s.lower() in text.lower()
                skill_analysis.append({"Skill": s.upper(), "Status": "Present" if is_present else "Missing", "Value": 1})
                if not is_present: missing_list.append(s.upper())
            
            with cola:
                st.subheader("🚩 Missing")
                for ms in missing_list: st.error(f"❌ {ms}")
            with colb:
                st.subheader("📊 Skill Map")
                st.plotly_chart(px.bar(pd.DataFrame(skill_analysis), x="Value", y="Skill", color="Status", orientation='h'), use_container_width=True)
            
            if missing_list:
                st.subheader("🚀 Roadmap")
                for skill in missing_list:
                    st.markdown(f'<div class="roadmap-item"><b>{skill}</b>: <a href="https://www.youtube.com/results?search_query={skill}+tutorial">Learn Here</a></div>', unsafe_allow_html=True)

    elif selected == "AI Interview Prep":
        st.title("🤖 Dynamic Interview Generator")
        up_file = st.file_uploader("Upload Resume to Generate Questions", type="pdf")
        if up_file:
            resume_text = extract_text_from_pdf(up_file).lower()
            
            # --- Dynamic Question Bank ---
            master_q_bank = {
                "python": ["What is PEP8?", "Explain GIL.", "How is memory managed in Python?", "What are decorators?"],
                "sql": ["What is ACID?", "Explain Joins.", "What is a window function?", "Normalization vs Denormalization?"],
                "flask": ["What is a WSGI server?", "Explain Flask Blueprint.", "How to handle sessions in Flask?"],
                "django": ["Explain the MVT architecture.", "What is Django ORM?", "How do middleware work in Django?"],
                "machine learning": ["Overfitting vs Underfitting?", "Explain Bias-Variance tradeoff.", "What is Random Forest?"],
                "react": ["What is Virtual DOM?", "React Hooks (useState vs useEffect)?", "State vs Props?"]
            }
            
            found_any = False
            for skill, questions in master_q_bank.items():
                if skill in resume_text:
                    found_any = True
                    with st.expander(f"Expert Questions for {skill.upper()}"):
                        # Randomly pick 3 questions if available to keep it fresh
                        display_qs = random.sample(questions, min(len(questions), 3))
                        for q in display_qs:
                            st.markdown(f'<div class="interview-q">❓ {q}</div>', unsafe_allow_html=True)
            
            if not found_any:
                st.info("I could not find specific tech skills in this resume. Showing General HR questions.")
                with st.expander("HR & Behavioral Questions"):
                    hr_qs = ["Tell me about yourself.", "What is your biggest technical challenge?", "Where do you see yourself in 5 years?"]
                    for q in hr_qs: st.markdown(f'<div class="interview-q">👥 {q}</div>', unsafe_allow_html=True)

    elif selected == "Recruiter Hub":
        st.title("🏢 Batch Ranking")
        m_files = st.file_uploader("Resumes", type="pdf", accept_multiple_files=True)
        r_jd = st.text_area("Target JD")
        if m_files and r_jd:
            results = [{"Candidate": f.name, "Score %": round(float(util.pytorch_cos_sim(model.encode(extract_text_from_pdf(f)), model.encode(r_jd))) * 100, 2)} for f in m_files]
            st.table(pd.DataFrame(results).sort_values("Score %", ascending=False))

    elif selected == "History":
        st.title("📈 Growth Analytics")
        data = db_manager.get_history(st.session_state["username"])
        if data: st.plotly_chart(px.line(pd.DataFrame(data, columns=["Score", "Date"]), x="Date", y="Score", markers=True))