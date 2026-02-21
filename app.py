import streamlit as st
import pandas as pd
import time
import os
import json

from agents import (
    configure_gemini, 
    extract_role_skills_experience, 
    generate_mock_opportunities, 
    generate_cover_letter, 
    generate_interview_questions
)
from utils import extract_text_from_pdf, send_email, enforce_rate_limit

# --- PAGE CONFIGURATION & CSS ---
st.set_page_config(
    page_title="Tops Job Agent",
    page_icon="🌊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load CSS
def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

try:
    load_css("style.css")
except FileNotFoundError:
    pass # CSS file might not be present in the execution environment yet

# --- SESSION STATE INITIALIZATION ---
if "jobs_identified" not in st.session_state:
    st.session_state.jobs_identified = 0
if "successful_dispatches" not in st.session_state:
    st.session_state.successful_dispatches = 0
if "api_fallbacks" not in st.session_state:
    st.session_state.api_fallbacks = 0
if "logs" not in st.session_state:
    st.session_state.logs = []
if "interview_questions" not in st.session_state:
    st.session_state.interview_questions = []

def log_message(msg: str, status="info"):
    """Valid statuses: info, success, error"""
    st.session_state.logs.append({"msg": msg, "status": status})

# --- UI ARCHITECTURE ---

# Dashboard Header
st.markdown("<h1 class='tops-header'>TOPS Technologies</h1>", unsafe_allow_html=True)
st.markdown("<h3 class='tops-subheader'>Agentic Job Application Ecosystem</h3>", unsafe_allow_html=True)

# Live Analytics Suite
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(label="Jobs Identified", value=st.session_state.jobs_identified)
with col2:
    st.metric(label="Successful Dispatches", value=st.session_state.successful_dispatches)
with col3:
    st.metric(label="API Fallbacks/Skips", value=st.session_state.api_fallbacks)

st.markdown("<hr/>", unsafe_allow_html=True)

# --- SIDEBAR CONFIGURATION ---
st.sidebar.markdown("### Agent Settings ⚙️")

# Security Constraint: Secret-First Approach
api_key = ""
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except (FileNotFoundError, KeyError):
    api_key = st.sidebar.text_input("Gemini API Key", type="password", help="Required for AI generation")

if api_key:
    configure_gemini(api_key)

sender_email = st.sidebar.text_input("Sender Email", placeholder="e.g., your_email@gmail.com")
app_password = st.sidebar.text_input("App Password", type="password", help="Gmail 16-character App Password")
target_location = st.sidebar.text_input("Target Location", value="Remote")
user_override_role = st.sidebar.text_input("Manual Role Override (Optional)", help="Bypass AI extraction")

# --- MAIN WORKFLOW ---

uploaded_file = st.file_uploader("Upload your Resume (PDF)", type=["pdf"])

if st.button("▶️ Initialize Agentic Workflow", type="primary", use_container_width=True):
    if not uploaded_file:
        st.error("Please upload a PDF resume to proceed.")
        st.stop()
    if not api_key:
        st.error("Please provide a Gemini API Key in the sidebar.")
        st.stop()
    if not sender_email or not app_password:
        st.warning("Sender email and app password are required for email outreach.")
        st.stop()

    st.session_state.logs = [] # Reset logs
    log_message("System initialized...", "info")
    
    with st.spinner("Processing Agentic Workflow..."):
        # STEP 1: Intelligent Parsing
        log_message("Extracting text from PDF...", "info")
        try:
            resume_text = extract_text_from_pdf(uploaded_file)
            log_message("PDF extraction successful.", "success")
        except Exception as e:
            log_message(f"PDF extraction failed: {e}", "error")
            st.stop()

        log_message("Analyzing resume profile via AI...", "info")
        extracted_profile = extract_role_skills_experience(resume_text)
        
        # Override Logic
        if user_override_role:
            target_role = user_override_role
            log_message(f"Manual role override detected: {target_role}", "info")
        else:
            target_role = extracted_profile.get("role", "Professional")
            log_message(f"AI identified role: {target_role}", "success")
            
        skills = extracted_profile.get("skills", [])
        
        # STEP 2: Simulated Discovery
        log_message(f"Simulating job discovery for {target_role} in {target_location}...", "info")
        opportunities = generate_mock_opportunities(target_role, target_location)
        
        st.session_state.jobs_identified += len(opportunities)
        log_message(f"Discovered {len(opportunities)} highly relevant opportunities.", "success")

        # Get pdf bytes for attachment
        pdf_bytes = uploaded_file.getvalue()

        # STEP 3: The Dispatch Loop
        for i, job in enumerate(opportunities):
            company = job.get('company', 'Unknown')
            job_title = job.get('job_title', target_role)
            
            log_message(f"[{i+1}/{len(opportunities)}] Preparing dispatch for {company}...", "info")
            
            # Generate cover letter
            cover_letter = generate_cover_letter(skills, company, job_title)
            
            if "Aspiring Professional" in cover_letter: # Detects if fallback was used
                st.session_state.api_fallbacks += 1
            
            subject = f"Application for {job_title} - {sender_email.split('@')[0]}"
            
            # Send Email
            success, msg = send_email(
                sender_email=sender_email,
                app_password=app_password,
                recipient_email=sender_email,  # Mocking by sending to self
                subject=subject,
                body=cover_letter,
                attachment=pdf_bytes,
                attachment_name="Resume.pdf"
            )
            
            if success:
                st.session_state.successful_dispatches += 1
                log_message(f"Success: Dispatch completed to {company}!", "success")
            else:
                log_message(f"Failed dispatch to {company}: {msg}", "error")
                if "SMTPAuthenticationError" in msg:
                    st.error("Authentication action required! App password missing or invalid.")
                    break # Stop further dispatches if auth is wrong

            if i < len(opportunities) - 1:
                log_message("Enforcing rate limiting (20s pause) to mimic human behavior...", "info")
                enforce_rate_limit(20)

        # STEP 4: Post-Process Value
        log_message("Generating interview preparation material...", "info")
        questions = generate_interview_questions(target_role)
        st.session_state.interview_questions = questions
        log_message("Workflow completed.", "success")
        st.rerun()

# --- EXECUTION LOGS TERMINAL ---
st.markdown("### Execution Terminal Logs")
terminal_html = "<div class='terminal-window'>"
for log in st.session_state.logs:
    css_class = f"terminal-{log['status']}"
    terminal_html += f"<div class='terminal-line {css_class}'>> {log['msg']}</div>"
if not st.session_state.logs:
    terminal_html += "<div class='terminal-line'>> Agent Standby. Awaiting initialization...</div>"
terminal_html += "</div>"
st.markdown(terminal_html, unsafe_allow_html=True)

# --- POST PROCESS RENDER ---
if st.session_state.interview_questions:
    st.markdown("### Tailored Interview Preparation")
    with st.expander("View 10 Tailored Questions", expanded=True):
        for idx, q in enumerate(st.session_state.interview_questions):
            st.markdown(f"**{idx+1}.** {q}")
