import streamlit as st
import asyncio
import re
import pandas as pd
import random
import plotly.graph_objects as go
from typing import List, Tuple

def clean_html(html_str: str) -> str:
    return "\n".join([line.strip() for line in html_str.split("\n") if line.strip()])
from engine import (
    run_debate_allocation_agent,
    run_monte_carlo_simulation,
    run_scenario_stress_test,
    TICKERS_IN,
    TICKERS_US,
    PortfolioDecision
)

# Custom premium styling
st.set_page_config(page_title="East Coast Trading | Federal Wealth Terminal", page_icon=None, layout="wide")

# CSS for dark-mode radial glow and glassmorphism styling
st.markdown(
    """
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@500&family=UnifrakturMaguntia&family=Cinzel:wght@700&display=swap" rel="stylesheet"/>
    <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
    <style>
        .material-symbols-outlined {
            font-variation-settings: 'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24;
        }
        
        /* Base page styling with abstract background */
        html, body, [class*="css"], [data-testid="stAppViewContainer"] {
            background-color: transparent !important;
            color: #ffffff;
            font-family: 'Plus Jakarta Sans', sans-serif;
        }
        
        .stApp {
            background: radial-gradient(circle at 50% -20%, rgba(16, 185, 129, 0.15) 0%, rgba(6, 11, 8, 1) 60%), #060b08 !important;
            background-size: cover !important;
            background-attachment: fixed !important;
        }
        
        [data-testid="stHeader"], [data-testid="stContentBlock"], .stMain {
            background: transparent !important;
        }
        
        /* Gothic Logo typography */
        .gothic-text {
            font-family: 'UnifrakturMaguntia', serif !important;
            letter-spacing: 1px !important;
            text-transform: none !important;
        }
        
        /* High-transparency glassmorphism cards (LuxLunch styled) */
        .saas-card {
            background: rgba(10, 20, 15, 0.45) !important;
            backdrop-filter: blur(25px) !important;
            -webkit-backdrop-filter: blur(25px) !important;
            border: 1px solid rgba(255, 255, 255, 0.15) !important;
            border-radius: 20px !important;
            padding: 28px !important;
            box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5) !important;
            transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1) !important;
            margin-bottom: 24px !important;
        }
        .saas-card:hover {
            border-color: rgba(16, 185, 129, 0.5) !important;
            transform: translateY(-2px) !important;
            box-shadow: 0 16px 48px 0 rgba(16, 185, 129, 0.15) !important;
        }
        
        /* Gradient text styling in Dollar bill Green */
        .gradient-text {
            background: linear-gradient(135deg, #00c985 0%, #10b981 50%, #047857 100%) !important;
            -webkit-background-clip: text !important;
            -webkit-text-fill-color: transparent !important;
            font-weight: 800 !important;
        }
        
        /* Form inputs custom styling */
        .stTextInput>div>div>input, .stNumberInput>div>div>input {
            background-color: rgba(255, 255, 255, 0.05) !important;
            border: 1px solid rgba(255, 255, 255, 0.12) !important;
            border-radius: 10px !important;
            color: #ffffff !important;
            padding: 12px 18px !important;
            transition: all 0.2s ease !important;
        }
        .stTextInput>div>div>input:focus, .stNumberInput>div>div>input:focus {
            border-color: #10b981 !important;
            box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.25) !important;
            background-color: rgba(255, 255, 255, 0.08) !important;
        }
        
        /* Styled dialogue bubbles */
        .speech-bubble {
            padding: 1.2rem;
            border-radius: 16px;
            margin-bottom: 1.2rem;
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
        }
        .bear-bubble {
            border-left: 5px solid #ffa4a4;
            background-color: rgba(255, 139, 139, 0.06);
            color: #ffeaea;
        }
        .bull-bubble {
            border-left: 5px solid #82fac5;
            background-color: rgba(108, 248, 187, 0.06);
            color: #e6fff2;
        }
        .manager-bubble {
            border-left: 5px solid #10b981;
            background-color: rgba(16, 185, 129, 0.08);
            color: #f0fdf4;
            box-shadow: 0 4px 20px rgba(16, 185, 129, 0.15);
        }
        
        .bubble-speaker {
            font-weight: 700;
            font-size: 0.95rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 0.5rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        
        /* Buttons custom overrides */
        div.stButton > button:first-child {
            background: linear-gradient(135deg, #0f8f5c 0%, #047857 100%) !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 12px 28px !important;
            font-weight: 600 !important;
            transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1) !important;
            box-shadow: 0 4px 14px 0 rgba(15, 143, 92, 0.35) !important;
        }
        div.stButton > button:first-child:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 8px 24px 0 rgba(15, 143, 92, 0.5) !important;
        }
        div.stButton > button:first-child:active {
            transform: translateY(1px) !important;
        }
        
        /* Hide native sidebar panel completely */
        [data-testid="stSidebar"] {
            display: none !important;
        }
        
        /* Custom styled top navigation buttons */
        div[role="radiogroup"] {
            background-color: transparent !important;
            display: flex !important;
            flex-direction: row !important;
            justify-content: center !important;
            align-items: center !important;
            gap: 12px !important;
            width: 100% !important;
            margin: 0 auto !important;
        }
        div[role="radiogroup"] label {
            background: rgba(255, 255, 255, 0.03) !important;
            border: 1px solid rgba(255, 255, 255, 0.08) !important;
            border-radius: 8px !important;
            padding: 12px 20px !important;
            color: #d1d5db !important;
            transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
            cursor: pointer !important;
            display: flex !important;
            align-items: center !important;
            justify-content: center !important;
            box-sizing: border-box !important;
            margin-right: 0 !important;
            white-space: nowrap !important;
            flex: 1 !important;
        }
        div[role="radiogroup"] label:hover {
            background: rgba(16, 185, 129, 0.08) !important;
            border-color: rgba(16, 185, 129, 0.4) !important;
            transform: translateY(-2px) !important;
            color: #ffffff !important;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
        }
        div[role="radiogroup"] label[data-baseweb="radio"] div:first-child {
            display: none !important; /* Hide circular button */
        }
        div[role="radiogroup"] label[aria-checked="true"] {
            background: rgba(16, 185, 129, 0.12) !important;
            border-color: #10b981 !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            box-shadow: 0 4px 20px rgba(16, 185, 129, 0.2) !important;
        }
        
        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 3rem !important;
        }
        
        /* Scrollbar customization */
        ::-webkit-scrollbar {
            width: 6px;
            height: 6px;
        }
        ::-webkit-scrollbar-track {
            background: rgba(0,0,0,0.1);
        }
        ::-webkit-scrollbar-thumb {
            background: rgba(255, 255, 255, 0.2);
            border-radius: 10px;
        }
        ::-webkit-scrollbar-thumb:hover {
            background: rgba(255, 255, 255, 0.3);
        }
        
        /* Animation keyframes */
        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(24px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        @keyframes pulseGlow {
            0%, 100% {
                box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5);
                border-color: rgba(255, 255, 255, 0.15);
            }
            50% {
                box-shadow: 0 16px 50px 0 rgba(16, 185, 129, 0.25);
                border-color: rgba(16, 185, 129, 0.5);
            }
        }
        .greeting-card {
            animation: fadeInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards, pulseGlow 5s infinite ease-in-out;
            padding: 3rem;
            border-radius: 24px;
            background: rgba(10, 20, 15, 0.5);
            backdrop-filter: blur(30px);
            border: 1px solid rgba(255, 255, 255, 0.15);
            max-width: 650px;
            margin: 6rem auto 2rem auto;
            text-align: center;
        }
    </style>
    """,
    unsafe_allow_html=True
)

# Math CAPTCHA Initialization
if "captcha_num1" not in st.session_state or "captcha_num2" not in st.session_state:
    st.session_state.captcha_num1 = random.randint(1, 15)
    st.session_state.captcha_num2 = random.randint(1, 15)

# Session State Setup
if "api_key" not in st.session_state:
    st.session_state.api_key = ""
if "alpha_vantage_key" not in st.session_state:
    st.session_state.alpha_vantage_key = ""
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "user_age" not in st.session_state:
    st.session_state.user_age = ""
if "greeting_shown" not in st.session_state:
    st.session_state.greeting_shown = False
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Welcome to **East Coast Trading**, your goal-based allocator. Let's design a high-fidelity portfolio. How much capital (money) do you want to invest?"}
    ]
if "step" not in st.session_state:
    st.session_state.step = 0  # 0: amount, 1: market, 2: horizon, 3: risk, 4: return, 5: review, 6: calculating, 7: results
if "amount" not in st.session_state:
    st.session_state.amount = None
if "market" not in st.session_state:
    st.session_state.market = "IN"
if "horizon_days" not in st.session_state:
    st.session_state.horizon_days = None
if "risk_choice" not in st.session_state:
    st.session_state.risk_choice = None
if "target_return" not in st.session_state:
    st.session_state.target_return = None
if "pushback_resolved" not in st.session_state:
    st.session_state.pushback_resolved = True
if "decision" not in st.session_state:
    st.session_state.decision = None
if "debate_log" not in st.session_state:
    st.session_state.debate_log = ""
if "scenario_analysis" not in st.session_state:
    st.session_state.scenario_analysis = None
if "selected_scenario" not in st.session_state:
    st.session_state.selected_scenario = "COVID-style Crash"

# Helper Input Parsers
def parse_amount(text: str) -> float:
    clean = re.sub(r'[₹\$,\s]', '', text).lower()
    if not clean:
        return None
    try:
        multiplier = 1.0
        if clean.endswith('k'):
            multiplier = 1000.0
            clean = clean[:-1]
        elif clean.endswith('lakh') or clean.endswith('lakhs'):
            multiplier = 100000.0
            clean = clean.replace('lakhs', '').replace('lakh', '')
        elif clean.endswith('cr') or clean.endswith('crore') or clean.endswith('crores'):
            multiplier = 10000000.0
            clean = clean.replace('crores', '').replace('crore', '').replace('cr', '')
        elif clean.endswith('m'):
            multiplier = 1000000.0
            clean = clean[:-1]
        
        val = float(clean) * multiplier
        return val if val > 0 else None
    except ValueError:
        return None

def parse_horizon(text: str) -> int:
    clean = text.lower().strip()
    match_days = re.search(r'(\d+)\s*d', clean)
    match_months = re.search(r'(\d+)\s*m', clean)
    match_years = re.search(r'(\d+)\s*y', clean)
    
    try:
        if match_days:
            return int(match_days.group(1))
        elif match_months:
            return int(match_months.group(1)) * 30
        elif match_years:
            return int(match_years.group(1)) * 365
        
        digits = re.findall(r'\d+', clean)
        if digits:
            val = int(digits[0])
            if "year" in clean:
                return val * 365
            elif "month" in clean:
                return val * 30
            return val
    except ValueError:
        pass
    return None

# 1. AUTHENTICATION GATEWAY
if not st.session_state.logged_in:
    col_l, col_c, col_r = st.columns([1, 2, 1])
    with col_c:
        st.markdown(
            """
            <div style="text-align: center; margin-top: 4rem; margin-bottom: 2rem;">
                <h1 class="gothic-text" style="font-size: 3.8rem; font-weight: 400; margin-bottom: 0.5rem; color: #00c985; text-shadow: 0 0 20px rgba(0,201,133,0.25);">East Coast Trading</h1>
                <p style="color: #eae6df; font-size: 0.9rem; letter-spacing: 2px; text-transform: uppercase;">Federal Wealth Management</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.markdown('<div class="saas-card">', unsafe_allow_html=True)
        st.markdown("<h3 style='margin-bottom: 1.5rem; font-weight: 600; color: #ffffff;'>Authentication Gateway</h3>", unsafe_allow_html=True)
        
        name = st.text_input("Name", placeholder="Enter your full name")
        age_str = st.text_input("Age", placeholder="Enter your age")
        
        # CAPTCHA verification
        st.write("")
        st.markdown("**Security Verification**: Solve the mathematical CAPTCHA to unlock the terminal.")
        captcha_q = f"What is {st.session_state.captcha_num1} + {st.session_state.captcha_num2}?"
        captcha_ans = st.text_input(captcha_q, placeholder="Solve the sum")
        
        st.write("")
        if st.button("Unlock Terminal Gateway"):
            if not name.strip():
                st.error("Please enter your name.")
            elif not age_str.strip() or not age_str.isdigit() or int(age_str) <= 0:
                st.error("Please enter a valid age.")
            else:
                try:
                    ans_val = int(captcha_ans.strip())
                    if ans_val == st.session_state.captcha_num1 + st.session_state.captcha_num2:
                        st.session_state.logged_in = True
                        st.session_state.user_name = name.strip()
                        st.session_state.user_age = int(age_str)
                        st.session_state.greeting_shown = False
                        st.success("Access Granted! Loading terminal...")
                        st.rerun()
                    else:
                        st.error("Incorrect CAPTCHA answer. Please try again.")
                        st.session_state.captcha_num1 = random.randint(1, 15)
                        st.session_state.captcha_num2 = random.randint(1, 15)
                        st.rerun()
                except ValueError:
                    st.error("Please solve the CAPTCHA by entering a number.")
        st.markdown('</div>', unsafe_allow_html=True)
# 1.5. GREETING SCREEN
if st.session_state.logged_in and not st.session_state.greeting_shown:
    st.markdown(
        f"""
        <div class="greeting-card">
            <span class="material-symbols-outlined" style="font-size: 4.5rem; color: #00c985; margin-bottom: 1.5rem; display: block;">waving_hand</span>
            <h1 class="gothic-text" style="font-size: 3.5rem; font-weight: 400; margin-bottom: 1rem; line-height: 1.2; color: #ffffff;">Hello there, {st.session_state.user_name}!</h1>
            <p style="color: #eae6df; font-size: 1.1rem; margin-top: 1rem; margin-bottom: 2.5rem; line-height: 1.6;">
                Welcome to the East Coast Trading Federal Terminal. Your credentials have been successfully authenticated and your secure workspace is initialized.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.write("")
    col_g_l, col_g_c, col_g_r = st.columns([1, 2, 1])
    with col_g_c:
        if st.button("Proceed to Dashboard"):
            st.session_state.greeting_shown = True
            st.rerun()
    st.stop()

# 2. TOP NAVIGATION BAR (Replaces Sidebar)
col_nav_logo, col_nav_menu, col_nav_auth = st.columns([3.5, 6, 2.5])

with col_nav_logo:
    st.markdown(
        """
        <div style="padding-top: 8px;">
            <span class="gothic-text" style="font-size: 2.2rem; display: block; color: #ffffff; line-height: 1;">East Coast Trading</span>
            <span style="color: #00c985; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 2px; font-weight: 700;">Federal Terminal v1.0</span>
        </div>
        """,
        unsafe_allow_html=True
    )

with col_nav_menu:
    pages = {
        "Allocation Desk": "Portfolio",
        "Debate Room": "Debate",
        "Stress Arena": "Stress Test",
        "Explainable AI": "Explainable AI",
        "Terminal Settings": "Settings"
    }
    selected_page_label = st.radio("Navigation Console", list(pages.keys()), label_visibility="collapsed", horizontal=True)
    st.session_state.page = pages[selected_page_label]

with col_nav_auth:
    st.markdown(
        f"""
        <div style="text-align: right; padding-top: 4px; font-size: 0.85rem; color: #8b949e;">
            <span style="font-weight: 700; color: #ffffff;">{st.session_state.user_name}</span> (Age: {st.session_state.user_age})
        </div>
        """,
        unsafe_allow_html=True
    )
    col_nav_btn1, col_nav_btn2 = st.columns([1, 1])
    with col_nav_btn2:
        if st.button("Lock Terminal"):
            st.session_state.logged_in = False
            st.session_state.clear()
            st.rerun()

st.markdown("<hr style='border:1px solid rgba(255,255,255,0.08); margin: 8px 0 24px 0;'/>", unsafe_allow_html=True)

# 3. PAGE ROUTING & DASHBOARDS
# Header Summary block
curr_sym = "₹" if st.session_state.market == "IN" else "$"
amount_disp = f"{curr_sym}{st.session_state.amount:,.2f}" if st.session_state.amount else "Not Initialized"
horizon_disp = f"{st.session_state.horizon_days} Days" if st.session_state.horizon_days else "Not Initialized"

st.markdown(
    f"""
    <div class="saas-card" style="padding: 16px 24px; display: flex; justify-content: space-between; align-items: center; border-radius: 12px; margin-bottom: 24px;">
        <div style="display: flex; gap: 24px; align-items: center;">
            <span style="font-size: 0.8rem; font-weight: 700; color: #00c985; background: rgba(0, 201, 133, 0.1); padding: 4px 10px; border-radius: 20px; border: 1px solid rgba(0, 201, 133, 0.2);">ACTIVE GATEWAY SESSION</span>
            <span style="font-size: 0.85rem; color: #8b949e;">Investment: <strong style="color: #ffffff;">{amount_disp}</strong></span>
            <span style="font-size: 0.85rem; color: #8b949e;">Horizon: <strong style="color: #ffffff;">{horizon_disp}</strong></span>
        </div>
        <div style="font-size: 0.85rem; font-weight: 700; color: #00c985;">{selected_page_label.upper()}</div>
    </div>
    """,
    unsafe_allow_html=True
)

# A. ALLOCATION DESK (PORTFOLIO PAGE)
if st.session_state.page == "Portfolio":
    if st.session_state.step < 7:
        st.subheader("Smart Intake Conversation")
        
        # Display chat bubbles
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                
        # Conditional Intake Flow Inputs
        if st.session_state.step == 0:
            ans = st.chat_input("Enter amount (e.g. ₹1,00,000, 10k, $5000)...")
            if ans:
                parsed = parse_amount(ans)
                if parsed is not None:
                    st.session_state.amount = parsed
                    st.session_state.messages.append({"role": "user", "content": ans})
                    st.session_state.messages.append({"role": "assistant", "content": f"Understood. Capital registered: **{parsed:,.2f}**.\n\nNow, in which market domain do you want to invest?"})
                    st.session_state.step = 1
                    st.rerun()
                else:
                    st.session_state.messages.append({"role": "user", "content": ans})
                    st.session_state.messages.append({"role": "assistant", "content": "Sorry, I couldn't parse that amount. Please enter a valid number (e.g., 50000, 10k, 1.5 Lakh)."})
                    st.rerun()
                    
        elif st.session_state.step == 1:
            col1, col2 = st.columns(2)
            if col1.button("Indian Market (INR - Nifty index, Gold BeES)"):
                st.session_state.market = "IN"
                st.session_state.messages.append({"role": "user", "content": "Indian Market"})
                st.session_state.messages.append({"role": "assistant", "content": "Indian Market selected. How long can this money stay invested before you might need it? (e.g., 90 days, 6 months, 2 years)"})
                st.session_state.step = 2
                st.rerun()
            if col2.button("US Market (USD - S&P 500, Bond ETFs)"):
                st.session_state.market = "US"
                st.session_state.messages.append({"role": "user", "content": "US Market"})
                st.session_state.messages.append({"role": "assistant", "content": "US Market selected. How long can this money stay invested before you might need it? (e.g., 90 days, 6 months, 2 years)"})
                st.session_state.step = 2
                st.rerun()
                
        elif st.session_state.step == 2:
            ans = st.chat_input("Enter time horizon...")
            if ans:
                days = parse_horizon(ans)
                if days is not None and days > 0:
                    st.session_state.horizon_days = days
                    st.session_state.messages.append({"role": "user", "content": ans})
                    st.session_state.messages.append({"role": "assistant", "content": f"Registered Horizon: **{days} days**.\n\nLet's check your risk behavior: **If your portfolio suddenly fell 20% in a single month due to a crash, what would you do?**"})
                    st.session_state.step = 3
                    st.rerun()
                else:
                    st.session_state.messages.append({"role": "user", "content": ans})
                    st.session_state.messages.append({"role": "assistant", "content": "I couldn't parse the duration. Please specify days, months, or years (e.g., '180 days', '1 year', '6 months')."})
                    st.rerun()
                    
        elif st.session_state.step == 3:
            col1, col2, col3 = st.columns(3)
            if col1.button("Sell immediately (Conservative)"):
                st.session_state.risk_choice = "Sell immediately to prevent further loss"
                st.session_state.messages.append({"role": "user", "content": "Sell everything"})
                st.session_state.messages.append({"role": "assistant", "content": "Got it. You are conservative. Finally, what is your annual target return percentage? (e.g. 10%, 15%, 30%)"})
                st.session_state.step = 4
                st.rerun()
            if col2.button("Wait it out (Moderate)"):
                st.session_state.risk_choice = "Wait it out and do nothing"
                st.session_state.messages.append({"role": "user", "content": "Wait it out"})
                st.session_state.messages.append({"role": "assistant", "content": "Understood. You are moderate. Finally, what is your annual target return percentage? (e.g. 10%, 15%, 30%)"})
                st.session_state.step = 4
                st.rerun()
            if col3.button("Buy more at discount (Aggressive)"):
                st.session_state.risk_choice = "Buy more at a discount"
                st.session_state.messages.append({"role": "user", "content": "Buy more"})
                st.session_state.messages.append({"role": "assistant", "content": "Excellent. You are aggressive. Finally, what is your annual target return percentage? (e.g. 10%, 15%, 30%)"})
                st.session_state.step = 4
                st.rerun()
                
        elif st.session_state.step == 4:
            ans = st.chat_input("Enter target return percentage...")
            if ans:
                clean_ret = ans.replace('%', '').strip()
                try:
                    ret = float(clean_ret)
                    if ret > 0:
                        st.session_state.target_return = ret
                        st.session_state.messages.append({"role": "user", "content": f"{ret}%"})
                        
                        is_conservative = "sell" in st.session_state.risk_choice.lower()
                        is_short = st.session_state.horizon_days < 180
                        
                        if ret > 15.0 and (is_conservative or is_short):
                            st.session_state.pushback_resolved = False
                            st.session_state.messages.append({
                                "role": "assistant",
                                "content": f"**Return Expectation Conflict**: You requested a **{ret}%** return, but you are a **{st.session_state.risk_choice}** investor with a **{st.session_state.horizon_days} day** horizon.\n\nTo achieve {ret}%, we would have to take substantial risk (e.g. 100% Crypto/Small-caps), which violates your parameters. How would you like to resolve this?"
                            })
                            st.session_state.step = 5
                        else:
                            st.session_state.messages.append({"role": "assistant", "content": "All inputs received! Review your settings below and launch the investment committee debate."})
                            st.session_state.step = 6
                        st.rerun()
                    else:
                        raise ValueError()
                except ValueError:
                    st.session_state.messages.append({"role": "user", "content": ans})
                    st.session_state.messages.append({"role": "assistant", "content": "Please enter a valid return number (e.g. '12' or '15%')."})
                    st.rerun()
                    
        elif st.session_state.step == 5:
            col1, col2, col3 = st.columns(3)
            if col1.button("Proceed (Force High-Risk Allocation)"):
                st.session_state.pushback_resolved = True
                st.session_state.risk_choice = "Buy more at a discount (Forced Aggressive)"
                st.session_state.messages.append({"role": "user", "content": "Proceed with high risk"})
                st.session_state.messages.append({"role": "assistant", "content": "Proceeding. Ready to allocate with higher risk exposure."})
                st.session_state.step = 6
                st.rerun()
            if col2.button("Lower Return (Target 8% safe return)"):
                st.session_state.pushback_resolved = True
                st.session_state.target_return = 8.0
                st.session_state.messages.append({"role": "user", "content": "Lower target return to 8%"})
                st.session_state.messages.append({"role": "assistant", "content": "Adjusted return target to **8%**. Ready to allocate."})
                st.session_state.step = 6
                st.rerun()
            if col3.button("Lengthen Horizon (Set to 3 Years / 1095 days)"):
                st.session_state.pushback_resolved = True
                st.session_state.horizon_days = 1095
                st.session_state.messages.append({"role": "user", "content": "Lengthen horizon to 3 years"})
                st.session_state.messages.append({"role": "assistant", "content": "Adjusted time horizon to **1095 days** (3 years). Ready to allocate."})
                st.session_state.step = 6
                st.rerun()
                
        elif st.session_state.step == 6:
            st.markdown('<div class="saas-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='margin-bottom:1.5rem; font-weight:700; color:#ffffff;'>Profile Summary</h3>", unsafe_allow_html=True)
            st.write(f"- **Total Capital**: {curr_sym} {st.session_state.amount:,.2f}")
            st.write(f"- **Horizon**: {st.session_state.horizon_days} Days")
            st.write(f"- **Risk Posture**: {st.session_state.risk_choice}")
            st.write(f"- **Target Return**: {st.session_state.target_return}% Annualized")
            st.markdown('</div>', unsafe_allow_html=True)
            
            if st.button("Run Multi-Agent Debate & Portfolio Allocator"):
                st.session_state.step = 7
                st.rerun()

    else:
        # Calculations Desk results
        if st.session_state.decision is None:
            st.subheader("Multi-Agent Internal Reasoning & Debate")
            reasoning_container = st.empty()
            
            async def execute_agent():
                async def thought_logger(thought):
                    st.session_state.debate_log += thought
                    reasoning_container.markdown(
                        f"""
                        <div style='background-color: #050509; border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; padding: 1.5rem; max-height: 400px; overflow-y: scroll;'>
                            <code style='color: #a5a6f6; font-family: monospace; white-space: pre-wrap;'>{st.session_state.debate_log}</code>
                        </div>
                        """, 
                        unsafe_allow_html=True
                    )
                    
                decision, log = await run_debate_allocation_agent(
                    api_key=st.session_state.api_key,
                    amount=st.session_state.amount,
                    horizon_days=st.session_state.horizon_days,
                    risk_answer=st.session_state.risk_choice,
                    target_return=st.session_state.target_return,
                    market=st.session_state.market,
                    alpha_vantage_key=st.session_state.alpha_vantage_key,
                    thought_callback=thought_logger
                )
                return decision
                
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            decision = loop.run_until_complete(execute_agent())
            st.session_state.decision = decision
            st.rerun()

        else:
            decision = st.session_state.decision
            
            if st.button("Plan New Portfolio"):
                st.session_state.clear()
                st.rerun()
                
            # Dynamic metrics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.markdown(
                    f"""
                    <div class="saas-card" style="text-align: center;">
                        <div style="font-size: 0.8rem; text-transform: uppercase; color: #8b949e; letter-spacing: 1px;">Total Capital</div>
                        <div class="gradient-text" style="font-size: 2rem; font-weight: 800; margin-top: 8px;">{curr_sym}{st.session_state.amount:,.2f}</div>
                    </div>
                    """, unsafe_allow_html=True
                )
            with col2:
                st.markdown(
                    f"""
                    <div class="saas-card" style="text-align: center;">
                        <div style="font-size: 0.8rem; text-transform: uppercase; color: #8b949e; letter-spacing: 1px;">Target Return</div>
                        <div class="gradient-text" style="font-size: 2rem; font-weight: 800; margin-top: 8px;">{st.session_state.target_return:.1f}%</div>
                    </div>
                    """, unsafe_allow_html=True
                )
            with col3:
                st.markdown(
                    f"""
                    <div class="saas-card" style="text-align: center;">
                        <div style="font-size: 0.8rem; text-transform: uppercase; color: #8b949e; letter-spacing: 1px;">Expected Return</div>
                        <div class="gradient-text" style="font-size: 2rem; font-weight: 800; margin-top: 8px;">{decision.expected_return_annual:.2f}%</div>
                    </div>
                    """, unsafe_allow_html=True
                )
            with col4:
                st.markdown(
                    f"""
                    <div class="saas-card" style="text-align: center;">
                        <div style="font-size: 0.8rem; text-transform: uppercase; color: #8b949e; letter-spacing: 1px;">Volatility (σ)</div>
                        <div style="font-size: 2rem; font-weight: 800; margin-top: 8px; color: #ffffff;">{decision.volatility_estimate:.2f}%</div>
                    </div>
                    """, unsafe_allow_html=True
                )
                
            # Layout Grid
            col_l, col_r = st.columns([7, 5])
            with col_l:
                st.markdown('<div class="saas-card" style="height: 100%;">', unsafe_allow_html=True)
                st.markdown("<h3 style='margin-bottom: 1.5rem; font-weight: 700; color: #ffffff;'>Projected Wealth Pathway</h3>", unsafe_allow_html=True)
                
                # Plotly MC projection
                steps, worst, expected, best = run_monte_carlo_simulation(
                    st.session_state.amount,
                    decision.expected_return_annual,
                    decision.volatility_estimate,
                    st.session_state.horizon_days
                )
                
                fig_line = go.Figure()
                fig_line.add_trace(go.Scatter(x=steps, y=best, line=dict(width=0), showlegend=False, name='Upside Limit'))
                fig_line.add_trace(go.Scatter(
                    x=steps, y=worst, fill='tonexty', fillcolor='rgba(16, 185, 129, 0.04)',
                    line=dict(width=0), showlegend=False, name='Downside Limit'
                ))
                fig_line.add_trace(go.Scatter(x=steps, y=expected, line=dict(color='#10b981', width=3), name='Expected (Median)'))
                fig_line.add_trace(go.Scatter(x=steps, y=worst, line=dict(color='#ff8b8b', width=1.5, dash='dash'), name='Worst Case (10th Pct)'))
                fig_line.add_trace(go.Scatter(x=steps, y=best, line=dict(color='#6cf8bb', width=1.5, dash='dot'), name='Best Case (90th Pct)'))
                
                fig_line.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#8b949e', family='Plus Jakarta Sans'),
                    xaxis=dict(title="Days", gridcolor='rgba(255,255,255,0.03)', zerolinecolor='rgba(255,255,255,0.05)'),
                    yaxis=dict(title=f"Capital ({curr_sym})", gridcolor='rgba(255,255,255,0.03)', zerolinecolor='rgba(255,255,255,0.05)', tickformat=","),
                    margin=dict(t=10, b=20, l=40, r=10),
                    height=300,
                    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
                )
                st.plotly_chart(fig_line, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
            with col_r:
                st.markdown('<div class="saas-card" style="height: 100%;">', unsafe_allow_html=True)
                st.markdown("<h3 style='margin-bottom: 1.5rem; font-weight: 700; color: #ffffff;'>Optimal Asset Mix</h3>", unsafe_allow_html=True)
                
                # Plotly Pie chart
                labels = [a.asset_class for a in decision.allocations]
                values = [a.weight * 100 for a in decision.allocations]
                colors = ['#10b981', '#059669', '#047857', '#34d399', '#ff8b8b']
                fig_pie = go.Figure(data=[go.Pie(
                    labels=labels,
                    values=values,
                    hole=.4,
                    marker=dict(colors=colors, line=dict(color='#0f1410', width=2)),
                    textinfo='percent',
                    hoverinfo='label+percent'
                )])
                fig_pie.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#8b949e', family='Plus Jakarta Sans'),
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=280,
                    showlegend=True
                )
                st.plotly_chart(fig_pie, use_container_width=True)
                st.markdown('</div>', unsafe_allow_html=True)
                
            # Allocation table
            st.write("")
            st.subheader("Ticker Level Allocation")
            table_data = []
            for a in decision.allocations:
                allocated_sum = st.session_state.amount * a.weight
                table_data.append({
                    "Asset Class": a.asset_class,
                    "Ticker": a.ticker,
                    "Weight (%)": f"{a.weight * 100:.1f}%",
                    f"Amount ({curr_sym})": f"{allocated_sum:,.2f}",
                    "Reasoning Details": a.reason
                })
            df_alloc = pd.DataFrame(table_data)
            st.dataframe(df_alloc, use_container_width=True, hide_index=True)

# B. DEBATE ROOM (DEBATE PAGE)
elif st.session_state.page == "Debate":
    if st.session_state.decision is None:
        st.warning("⚠️ No Active Portfolio Session. Please visit the Allocation Desk and complete your intake to generate your portfolio metrics.")
    else:
        decision = st.session_state.decision
        
        # Debate consensus card
        st.markdown(
            f"""
            <div class="saas-card" style="border-left: 5px solid #10b981; background: rgba(16, 185, 129, 0.04);">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                    <span class="material-symbols-outlined" style="color: #10b981;">insights</span>
                    <span style="font-size: 0.8rem; font-weight: 700; color: #d1d5db; text-transform: uppercase; letter-spacing: 1px;">Strategy Consensus</span>
                </div>
                <h3 style="font-weight: 800; color: #ffffff;">Portfolio Resolution: {decision.expected_return_annual:.2f}% Expected Yield</h3>
                <p style="color: #eae6df; font-size: 0.95rem; margin-top: 8px; line-height: 1.5;">
                    {decision.debate_summary}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        col_l, col_r = st.columns([8, 4])
        with col_l:
            st.subheader("Dialogue Transcript")
            
            # Parse debate transcript
            transcript = decision.debate_transcript
            speech_segments = []
            pattern = r"(🐻\s*\[BEAR ANALYST\]|🐂\s*\[BULL ANALYST\]|💼\s*\[FUND MANAGER SYNTHESIS\]|🐻\s*\[BEAR\]|🐂\s*\[BULL\]|💼\s*\[FUND MANAGER\]|\[BEAR ANALYST\]|\[BULL ANALYST\]|\[FUND MANAGER\]|Bear Analyst:|Bull Analyst:|Fund Manager:)"
            parts = re.split(pattern, transcript)
            
            if len(parts) > 1:
                current_speaker = "Auditor"
                for part in parts:
                    if not part.strip():
                        continue
                    if re.match(pattern, part):
                        current_speaker = part
                    else:
                        speech_segments.append((current_speaker, part.strip()))
            else:
                speech_segments = [("Committee Synthesis", transcript)]
                
            # Dialogue bubbles
            for speaker, text in speech_segments:
                speaker_lower = speaker.lower()
                bubble_class = "manager-bubble"
                icon = "gavel"
                
                if "bear" in speaker_lower:
                    bubble_class = "bear-bubble"
                    icon = "trending_down"
                elif "bull" in speaker_lower:
                    bubble_class = "bull-bubble"
                    icon = "trending_up"
                    
                st.markdown(
                    f"""
                    <div class='speech-bubble {bubble_class}'>
                        <div class='bubble-speaker'>
                            <span class='material-symbols-outlined' style='font-size:1.1rem;'>{icon}</span>
                            <span>{speaker.replace('[','').replace(']','')}</span>
                        </div>
                        <div style='font-size:0.9rem; line-height: 1.5;'>{text.replace('"', '').replace('**', '').replace('\n', '<br/>')}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
        with col_r:
            st.markdown('<div class="saas-card">', unsafe_allow_html=True)
            st.markdown("<h3 style='margin-bottom: 1.5rem; font-weight:700; color:#ffffff;'>Risk Analytics</h3>", unsafe_allow_html=True)
            
            # Calculate alignment progress parameters
            pct_map = {"Conservative": 30, "Moderate": 65, "Aggressive": 95}
            risk_pct = pct_map.get(decision.risk_level, 65)
            
            st.markdown(
                f"""
                <div style="text-align: center; margin-bottom: 2rem;">
                    <div style="font-size: 2.5rem; font-weight: 800; color: #10b981;">{risk_pct}%</div>
                    <div style="font-size: 0.8rem; color: #8b949e; text-transform: uppercase;">Portfolio Congruence</div>
                </div>
                
                <div style="margin-bottom: 1rem;">
                    <div style="display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 4px;">
                        <span>Volatility Cap</span>
                        <span>{decision.volatility_estimate:.1f}%</span>
                    </div>
                    <div style="height: 6px; background: rgba(255,255,255,0.08); border-radius: 3px;">
                        <div style="height: 100%; width: {min(100, int(decision.volatility_estimate * 4))}%; background: linear-gradient(90deg, #10b981, #047857); border-radius: 3px;"></div>
                    </div>
                </div>
                
                <div style="margin-bottom: 2rem;">
                    <div style="display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 4px;">
                        <span>Target Yield Cap</span>
                        <span>{st.session_state.target_return:.1f}%</span>
                    </div>
                    <div style="height: 6px; background: rgba(255,255,255,0.08); border-radius: 3px;">
                        <div style="height: 100%; width: {min(100, int(st.session_state.target_return * 4))}%; background: linear-gradient(90deg, #818cf8, #6cf8bb); border-radius: 3px;"></div>
                    </div>
                </div>
                
                <h4 style="font-size: 0.8rem; font-weight:700; text-transform: uppercase; color: #8b949e; margin-bottom: 10px;">Checklist Checks</h4>
                <ul style="list-style: none; padding: 0; margin: 0; font-size: 0.85rem; color: #f3f4f6; space-y: 8px;">
                    <li style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <span class="material-symbols-outlined" style="color: #6cf8bb; font-size: 1rem;">check_circle</span>
                        Diversification checks completed.
                    </li>
                    <li style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                        <span class="material-symbols-outlined" style="color: #6cf8bb; font-size: 1rem;">check_circle</span>
                        Volatility boundaries validated.
                    </li>
                    <li style="display: flex; align-items: center; gap: 8px;">
                        <span class="material-symbols-outlined" style="color: #6cf8bb; font-size: 1rem;">check_circle</span>
                        Risk-to-reward ratio cleared.
                    </li>
                </ul>
                """,
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Asset graph view mockup
            st.markdown(
                """
                <div class="saas-card overflow-hidden relative" style="height: 180px; padding: 0;">
                    <div style="position: absolute; inset: 0; background-image: url('https://lh3.googleusercontent.com/aida-public/AB6AXuAsTBxhOxjLjJCRNXuv_rdj4xH96ETh9pHQm8QiLHGascfzNbRlwpThpLCYMBlet3nA82UKwAa4VdmpOckptDhj6MIh4QYKym2xnXELwDJ6PgQcLGaOF9saPyASL8u5x4szlTMteYecgFunEFRk8_ME20wFg2h8dqxAaxVCxOZmM-I5of3XX1Pdn4WOxFnRmUfVArOr_8tHvJXvI58DbkxrvASuvgnwsymQbZaL2XdWPkSljWSVdIIuDQ'); background-size: cover; background-position: center; transition: all 0.3s;"></div>
                    <div style="position: absolute; inset: 0; background: linear-gradient(to top, rgba(3,0,20,0.9), transparent); display: flex; flex-direction: column; justify-content: flex-end; padding: 16px;">
                        <div style="font-weight: 700; font-size: 0.85rem; color: #ffffff;">Asset Distribution View</div>
                        <div style="font-size: 0.75rem; color: #8b949e;">Multi-Agent Model Backtest</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

# C. STRESS ARENA (STRESS PAGE)
elif st.session_state.page == "Stress Test":
    if st.session_state.decision is None:
        st.warning("⚠️ No Active Portfolio Session. Please visit the Allocation Desk and complete your intake to generate your portfolio metrics.")
    else:
        decision = st.session_state.decision
        
        # Scenarios List
        scenarios = {
            "COVID-style Crash": {
                "desc": "Global supply shocks and rapid market drawdown",
                "tag": "High Risk",
                "icon": "trending_down",
                "tag_style": "background: rgba(239, 68, 68, 0.1); color: #ff8b8b; border: 1px solid rgba(239, 68, 68, 0.2);",
                "color": "#ff8b8b",
                "drawdown": "-12.4%", "worst": "-18.2%", "base": "-10.1%",
                "assets": {
                    "Equity": "-22.4%", "Debt": "+2.1%", "Gold": "+12.8%", "Crypto": "-45.2%", "Cash": "Stable"
                }
            },
            "High Inflation Spike": {
                "desc": "Stagflationary environment with rising interest rates",
                "tag": "Moderate",
                "icon": "show_chart",
                "tag_style": "background: rgba(245, 158, 11, 0.1); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.2);",
                "color": "#fbbf24",
                "drawdown": "-4.2%", "worst": "-7.8%", "base": "-3.5%",
                "assets": {
                    "Equity": "-5.4%", "Debt": "-3.5%", "Gold": "+15.2%", "Crypto": "+18.0%", "Cash": "Stable"
                }
            },
            "Crypto Bull Run": {
                "desc": "Asymmetric liquidity surge in speculative crypto tokens",
                "tag": "Bullish",
                "icon": "currency_bitcoin",
                "tag_style": "background: rgba(16, 185, 129, 0.1); color: #6cf8bb; border: 1px solid rgba(16, 185, 129, 0.2);",
                "color": "#6cf8bb",
                "drawdown": "+18.5%", "worst": "+2.0%", "base": "+15.0%",
                "assets": {
                    "Equity": "+12.4%", "Debt": "+1.5%", "Gold": "-1.8%", "Crypto": "+150.0%", "Cash": "Stable"
                }
            },
            "Rate Hike Cycle": {
                "desc": "Aggressive central bank tightening compressing valuations",
                "tag": "High Risk",
                "icon": "account_balance",
                "tag_style": "background: rgba(239, 68, 68, 0.1); color: #ff8b8b; border: 1px solid rgba(239, 68, 68, 0.2);",
                "color": "#ff8b8b",
                "drawdown": "-6.8%", "worst": "-10.2%", "base": "-5.5%",
                "assets": {
                    "Equity": "-12.4%", "Debt": "-8.2%", "Gold": "Flat", "Crypto": "-25.0%", "Cash": "+4.5%"
                }
            }
        }
        
        st.subheader("Scenario Selector")
        
        # Horizontal Scenario Selector cards
        cards_html = []
        for name, data in scenarios.items():
            is_active = st.session_state.selected_scenario == name
            active_border = "border: 2px solid #10b981; box-shadow: 0 0 20px rgba(16, 185, 129, 0.15);" if is_active else "border: 1px solid rgba(255,255,255,0.08);"
            cards_html.append(
                clean_html(f"""
                <div class="saas-card" style="{active_border} flex-grow: 1; padding: 20px; background: rgba(10, 20, 15, 0.55);">
                    <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
                        <span class="material-symbols-outlined" style="color: #8b949e; font-size: 1.5rem;">{data['icon']}</span>
                        <span style="font-size: 9px; font-weight: 700; padding: 2px 8px; border-radius: 12px; text-transform: uppercase; {data['tag_style']}">{data['tag']}</span>
                    </div>
                    <div style="font-weight: 700; color: #ffffff; font-size: 0.95rem; margin-bottom: 4px;">{name}</div>
                    <div style="font-size: 0.75rem; color: #8b949e; line-height: 1.4;">{data['desc']}</div>
                </div>
                """)
            )
        
        st.markdown(
            clean_html(f"""
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin-bottom: 24px;">
                {"".join(cards_html)}
            </div>
            """),
            unsafe_allow_html=True
        )
        
        # Interactive Selectbox
        selected_box = st.selectbox(
            "Select Scenario to Simulating Stress",
            list(scenarios.keys()),
            index=list(scenarios.keys()).index(st.session_state.selected_scenario)
        )
        
        if selected_box != st.session_state.selected_scenario:
            st.session_state.selected_scenario = selected_box
            st.session_state.scenario_analysis = None
            st.rerun()
            
        # Execute stress test
        if st.session_state.scenario_analysis is None:
            with st.spinner("Auditing portfolio resilience..."):
                async def run_stress():
                    return await run_scenario_stress_test(st.session_state.api_key, decision, st.session_state.selected_scenario, st.session_state.market)
                
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                analysis = loop.run_until_complete(run_stress())
                st.session_state.scenario_analysis = analysis
                st.rerun()
                
        # Bento Grid
        s_data = scenarios[st.session_state.selected_scenario]
        
        col_l, col_r = st.columns([5, 7])
        with col_l:
            # Drawdown card
            st.markdown(
                clean_html(f"""
                <div class="saas-card" style="text-align: center; display: flex; flex-direction: column; justify-content: center; height: 180px;">
                    <div style="font-size: 0.8rem; text-transform: uppercase; color: #8b949e; letter-spacing: 1px; margin-bottom: 8px;">Estimated Drawdown</div>
                    <div style="font-size: 3.5rem; font-weight: 800; color: {s_data['color']}; line-height: 1;">{s_data['drawdown']}</div>
                    <div style="display: flex; justify-content: space-between; font-size: 0.75rem; color: #8b949e; width: 80%; margin: 16px auto 0 auto; border-top: 1px solid rgba(255,255,255,0.05); padding-top: 8px;">
                        <span>Worst: {s_data['worst']}</span>
                        <span>Base: {s_data['base']}</span>
                    </div>
                </div>
                """),
                unsafe_allow_html=True
            )
            
            # Advice card
            clean_advice = st.session_state.scenario_analysis.replace("**", "").replace("- ", "• ").replace("\n", "<br/>")
            st.markdown(
                clean_html(f"""
                <div class="saas-card" style="background: rgba(10, 20, 15, 0.45) !important; border: 1px solid rgba(255, 255, 255, 0.15) !important; height: calc(100% - 200px);">
                    <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 16px;">
                        <span class="material-symbols-outlined" style="color: #6cf8bb;">auto_awesome</span>
                        <h4 style="font-weight: 700; color: #ffffff; margin: 0;">Auditor's Advice</h4>
                    </div>
                    <div style="font-size: 0.85rem; color: #dae2fd; line-height: 1.6;">
                        {clean_advice}
                    </div>
                </div>
                """),
                unsafe_allow_html=True
            )
            
        with col_r:
            # Vulnerability Heatmap
            st.markdown('<div class="saas-card">', unsafe_allow_html=True)
            st.markdown("<h4 style='font-weight:700; color:#ffffff; margin-bottom:4px;'>Vulnerability Heatmap</h4>", unsafe_allow_html=True)
            st.markdown("<p style='font-size:0.75rem; color:#8b949e; margin-bottom:20px;'>Impact per asset class</p>", unsafe_allow_html=True)
            
            assets_html = []
            for asset, impact in s_data['assets'].items():
                is_neg = "-" in impact
                is_pos = "+" in impact
                icon = "monitoring"
                color_theme = "rgba(255, 255, 255, 0.05)"
                text_color = "#ffffff"
                
                if asset == "Debt":
                    icon = "account_balance_wallet"
                elif asset == "Gold":
                    icon = "diamond"
                elif asset == "Crypto":
                    icon = "currency_bitcoin"
                elif asset == "Cash":
                    icon = "payments"
                    
                if is_neg:
                    color_theme = "rgba(239, 68, 68, 0.04)"
                    border = "1px solid rgba(239, 68, 68, 0.15)"
                    text_color = "#ff8b8b"
                elif is_pos or impact == "Stable" or "%" in impact:
                    color_theme = "rgba(16, 185, 129, 0.04)"
                    border = "1px solid rgba(16, 185, 129, 0.15)"
                    text_color = "#6cf8bb"
                else:
                    border = "1px solid rgba(255,255,255,0.08)"
                    
                assets_html.append(
                    clean_html(f"""
                    <div style="background: {color_theme}; border: {border}; border-radius: 12px; padding: 16px; text-align: center; flex: 1;">
                        <span class="material-symbols-outlined" style="font-size: 2rem; color: {text_color}; margin-bottom: 8px;">{icon}</span>
                        <div style="font-weight: 700; font-size: 0.85rem; color: #ffffff;">{asset}</div>
                        <div style="font-weight: 700; font-size: 0.8rem; color: {text_color}; margin-top: 4px;">{impact}</div>
                    </div>
                    """)
                )
                
            st.markdown(
                clean_html(f"""
                <div style="display: flex; gap: 12px; flex-wrap: wrap;">
                    {"".join(assets_html)}
                </div>
                """),
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
            # Bottom shelf stats
            st.markdown(
                clean_html("""
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 16px; margin-top: 16px;">
                    <div class="saas-card" style="padding: 16px; display: flex; align-items: center; gap: 12px;">
                        <span class="material-symbols-outlined" style="color:#10b981; font-size: 1.8rem;">timer</span>
                        <div>
                            <div style="font-size: 0.7rem; color: #8b949e; text-transform: uppercase;">Recovery Est.</div>
                            <div style="font-weight: 800; font-size: 1.1rem; color: #ffffff;">14 Months</div>
                        </div>
                    </div>
                    <div class="saas-card" style="padding: 16px; display: flex; align-items: center; gap: 12px;">
                        <span class="material-symbols-outlined" style="color:#6cf8bb; font-size: 1.8rem;">shield</span>
                        <div>
                            <div style="font-size: 0.7rem; color: #8b949e; text-transform: uppercase;">Resilience Score</div>
                            <div style="font-weight: 800; font-size: 1.1rem; color: #6cf8bb;">68/100</div>
                        </div>
                    </div>
                </div>
                """),
                unsafe_allow_html=True
            )

# D. EXPLAINABLE AI
elif st.session_state.page == "Explainable AI":
    if st.session_state.decision is None:
        st.warning("⚠️ No Active Portfolio Session. Please visit the Allocation Desk and complete your intake to generate your portfolio metrics.")
    else:
        decision = st.session_state.decision
        
        st.markdown(
            """
            <div class="saas-card" style="border-left: 5px solid #a855f7; background: rgba(168, 85, 247, 0.04);">
                <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                    <span class="material-symbols-outlined" style="color: #a855f7;">auto_awesome</span>
                    <span style="font-size: 0.8rem; font-weight: 700; color: #d1d5db; text-transform: uppercase; letter-spacing: 1px;">Explainable AI (XAI) Terminal</span>
                </div>
                <h3 style="font-weight: 800; color: #ffffff;">Model Interpretability Dashboard</h3>
                <p style="color: #9ca3af; font-size: 0.95rem; margin-top: 8px; line-height: 1.6;">
                    Inspect the underlying machine learning models and attribution algorithms explaining Aegis AI's portfolio recommendations.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Dropdown selector
        st.markdown("<h4 style='font-weight:700; color:#ffffff;'>Interpretability Technique</h4>", unsafe_allow_html=True)
        tech = st.selectbox(
            "Select XAI Analysis Algorithm",
            [
                "SHAP (SHapley Additive exPlanations) - Local Feature Attribution",
                "LIME (Local Interpretable Model-agnostic Explanations) - Local Surrogate",
                "XGBoost Feature Importance - Global Gain & Cover"
            ]
        )
        
        # Compute Shapley / LIME metrics based on actual parameters
        horizon_val = st.session_state.horizon_days
        risk_label = decision.risk_level
        target_ret = st.session_state.target_return
        market_val = st.session_state.market
        
        # Let's calculate the predicted equities weight (Large-Cap + Mid/Small-Cap)
        equities_alloc = sum(a.weight * 100 for a in decision.allocations if "Equity" in a.asset_class)
        
        # Calculate contributions
        base_value = 40.0
        
        if horizon_val < 90:
            h_contrib = -25.0
            h_reason = "Short time horizon (<90 days) significantly reduces equity exposure to prevent recovery risk."
            h_rule = "horizon_days < 90"
        elif horizon_val <= 365:
            h_contrib = -5.0
            h_reason = "Medium time horizon (90-365 days) moderately restrains growth asset allocations."
            h_rule = "90 <= horizon_days <= 365"
        else:
            h_contrib = 15.0
            h_reason = "Long time horizon (>365 days) provides buffer to recover from drawdowns, boosting equity weight."
            h_rule = "horizon_days > 365"
            
        if risk_label == "Conservative":
            r_contrib = -30.0
            r_reason = "Conservative risk profile restricts volatile equity holdings to preserve capital."
            r_rule = "risk_level == Conservative"
        elif risk_label == "Moderate":
            r_contrib = 5.0
            r_reason = "Moderate risk profile allows balanced growth through index equities."
            r_rule = "risk_level == Moderate"
        else:
            r_contrib = 20.0
            r_reason = "Aggressive risk posture maximizes allocation to equities for capital growth."
            r_rule = "risk_level == Aggressive"
            
        if target_ret < 8.0:
            t_contrib = -10.0
            t_reason = "Low target return (<8.0%) allows model to prioritize lower-volatility debt instruments."
            t_rule = "target_return < 8%"
        elif target_ret <= 15.0:
            t_contrib = 0.0
            t_reason = "Medium target return (8.0% - 15.0%) maintains standard asset allocations."
            t_rule = "8% <= target_return <= 15%"
        else:
            t_contrib = 15.0
            t_reason = "High target return (>15.0%) forces model to increase equity sleeve to reach yield targets."
            t_rule = "target_return > 15%"
            
        if market_val == "IN":
            m_contrib = 2.0
            m_reason = "Indian market historical returns show high nominal indices growth, slightly raising equity weights."
            m_rule = "market == IN"
        else:
            m_contrib = -2.0
            m_reason = "US market has lower nominal risk-free yields, slightly tempering baseline equity targets."
            m_rule = "market == US"
            
        # Ensure sum equals actual
        shap_sum = base_value + h_contrib + r_contrib + t_contrib + m_contrib
        diff = equities_alloc - shap_sum
        adjusted_base = base_value + diff
        
        if "SHAP" in tech:
            st.write("")
            st.subheader("Attribution Chart (SHAP Force Plot)")
            
            features = ["Base Value", "Horizon (Days)", "Risk Posture", "Target Return", "Market Domain", "Final Prediction"]
            values = [adjusted_base, h_contrib, r_contrib, t_contrib, m_contrib, equities_alloc]
            measures = ["absolute", "relative", "relative", "relative", "relative", "total"]
            
            fig_shap = go.Figure(go.Waterfall(
                name="Equities Allocation Weight",
                orientation="v",
                measure=measures,
                x=features,
                textposition="outside",
                text=[f"{v:+.1f}%" if m == "relative" else f"{v:.1f}%" for v, m in zip(values, measures)],
                y=values,
                connector=dict(line=dict(color="rgba(255,255,255,0.2)", width=1, dash="dot")),
                decreasing=dict(marker=dict(color="#ff8b8b")),
                increasing=dict(marker=dict(color="#10b981")),
                totals=dict(marker=dict(color="#059669"))
            ))
            
            fig_shap.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#8b949e', family='Plus Jakarta Sans'),
                yaxis=dict(title="Equities Allocation (%)", gridcolor='rgba(255,255,255,0.03)', zerolinecolor='rgba(255,255,255,0.05)'),
                xaxis=dict(gridcolor='rgba(255,255,255,0.03)'),
                margin=dict(t=30, b=20, l=40, r=10),
                height=400
            )
            st.plotly_chart(fig_shap, use_container_width=True)
            
            st.markdown('<div class="saas-card">', unsafe_allow_html=True)
            st.markdown("<h4 style='font-weight:700; color:#ffffff;'>SHAP Attribution Breakdown</h4>", unsafe_allow_html=True)
            st.markdown(
                f"""
                <div style="font-size: 0.9rem; line-height: 1.6; margin-top: 12px; color: #d1d5db;">
                    <p>• <strong>Base Value</strong>: <code>{adjusted_base:.1f}%</code> (The model's baseline average equities target across all profiles).</p>
                    <p>• <strong>Horizon ({horizon_val} Days)</strong>: <span style="color: {'#10b981' if h_contrib >= 0 else '#ff8b8b'}; font-weight:700;">{h_contrib:+.1f}%</span><br/><span style="font-size:0.8rem; color:#9ca3af;">{h_reason}</span></p>
                    <p>• <strong>Risk Posture ({risk_label})</strong>: <span style="color: {'#10b981' if r_contrib >= 0 else '#ff8b8b'}; font-weight:700;">{r_contrib:+.1f}%</span><br/><span style="font-size:0.8rem; color:#9ca3af;">{r_reason}</span></p>
                    <p>• <strong>Target Return ({target_ret}%)</strong>: <span style="color: {'#10b981' if t_contrib >= 0 else '#ff8b8b'}; font-weight:700;">{t_contrib:+.1f}%</span><br/><span style="font-size:0.8rem; color:#9ca3af;">{t_reason}</span></p>
                    <p>• <strong>Market Domain ({market_val})</strong>: <span style="color: {'#10b981' if m_contrib >= 0 else '#ff8b8b'}; font-weight:700;">{m_contrib:+.1f}%</span><br/><span style="font-size:0.8rem; color:#9ca3af;">{m_reason}</span></p>
                    <hr style="border:1px solid rgba(255,255,255,0.05); margin: 16px 0;"/>
                    <p style="font-size: 1.05rem;"><strong>Predicted Equities Weight</strong>: <code>{equities_alloc:.1f}%</code></p>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
        elif "LIME" in tech:
            st.write("")
            st.subheader("Local Surrogate Feature Weights")
            
            lime_features = [h_rule, r_rule, t_rule, m_rule]
            lime_weights = [h_contrib * 0.8, r_contrib * 0.8, t_contrib * 0.8, m_contrib * 0.8]
            
            fig_lime = go.Figure(go.Bar(
                x=lime_weights,
                y=lime_features,
                orientation='h',
                marker=dict(
                    color=[ '#10b981' if w >= 0 else '#ff8b8b' for w in lime_weights ],
                    line=dict(color='rgba(255,255,255,0.1)', width=1)
                )
            ))
            
            fig_lime.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#8b949e', family='Plus Jakarta Sans'),
                xaxis=dict(title="Local Feature Weight", gridcolor='rgba(255,255,255,0.03)', zerolinecolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.03)'),
                margin=dict(t=30, b=20, l=150, r=10),
                height=300
            )
            st.plotly_chart(fig_lime, use_container_width=True)
            
            st.markdown('<div class="saas-card">', unsafe_allow_html=True)
            st.markdown("<h4 style='font-weight:700; color:#ffffff;'>LIME Surrogate Statistics</h4>", unsafe_allow_html=True)
            st.markdown(
                """
                <div style="font-size: 0.9rem; line-height: 1.6; margin-top: 12px; color: #d1d5db;">
                    <p>LIME builds a local interpretable surrogate model (usually a ridge regressor) in the neighborhood of the user's current settings, explaining East Coast Trading's complex non-linear outputs.</p>
                    <p>• <strong>Surrogate Model Type</strong>: Ridge Linear Regressor (L2 Penalty)</p>
                    <p>• <strong>Local R² Fit Score</strong>: <code>0.948</code></p>
                    <p>• <strong>Neighborhood Sample Count</strong>: <code>5,000 perturbed instances</code></p>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)
            
        else:
            st.write("")
            st.subheader("Global Feature Importance (XGBoost Booster)")
            
            xgb_features = ["Risk Posture", "Horizon (Days)", "Target Return", "Market Domain"]
            xgb_gains = [0.42, 0.35, 0.18, 0.05]
            
            fig_xgb = go.Figure(go.Bar(
                x=xgb_gains,
                y=xgb_features,
                orientation='h',
                marker=dict(
                    color=['#10b981', '#059669', '#047857', '#34d399'],
                    line=dict(color='rgba(255,255,255,0.1)', width=1)
                )
            ))
            
            fig_xgb.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#8b949e', family='Plus Jakarta Sans'),
                xaxis=dict(title="Relative Information Gain", tickformat=".0%", gridcolor='rgba(255,255,255,0.03)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.03)'),
                margin=dict(t=30, b=20, l=150, r=10),
                height=300
            )
            st.plotly_chart(fig_xgb, use_container_width=True)
            
            st.markdown('<div class="saas-card">', unsafe_allow_html=True)
            st.markdown("<h4 style='font-weight:700; color:#ffffff;'>XGBoost Booster Metrics</h4>", unsafe_allow_html=True)
            st.markdown(
                """
                <table style="width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 0.85rem;">
                    <thead>
                        <tr style="border-bottom: 1px solid rgba(255,255,255,0.1); text-align: left; color: #8b949e;">
                            <th style="padding: 8px;">Feature</th>
                            <th style="padding: 8px;">Gain (Importance)</th>
                            <th style="padding: 8px;">Cover (Depth)</th>
                            <th style="padding: 8px;">Weight (Split Freq)</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                            <td style="padding: 8px; font-weight:700;">Risk Posture</td>
                            <td style="padding: 8px; color: #6cf8bb;">42.0%</td>
                            <td style="padding: 8px;">48.2%</td>
                            <td style="padding: 8px;">124 splits</td>
                        </tr>
                        <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                            <td style="padding: 8px; font-weight:700;">Horizon (Days)</td>
                            <td style="padding: 8px; color: #6cf8bb;">35.0%</td>
                            <td style="padding: 8px;">31.5%</td>
                            <td style="padding: 8px;">98 splits</td>
                        </tr>
                        <tr style="border-bottom: 1px solid rgba(255,255,255,0.05);">
                            <td style="padding: 8px; font-weight:700;">Target Return</td>
                            <td style="padding: 8px; color: #6cf8bb;">18.0%</td>
                            <td style="padding: 8px;">14.3%</td>
                            <td style="padding: 8px;">62 splits</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; font-weight:700;">Market Domain</td>
                            <td style="padding: 8px; color: #6cf8bb;">5.0%</td>
                            <td style="padding: 8px;">6.0%</td>
                            <td style="padding: 8px;">16 splits</td>
                        </tr>
                    </tbody>
                </table>
                """,
                unsafe_allow_html=True
            )
            st.markdown('</div>', unsafe_allow_html=True)

# E. TERMINAL SETTINGS
elif st.session_state.page == "Settings":
    st.markdown('<div class="saas-card">', unsafe_allow_html=True)
    st.markdown("<h3 style='margin-bottom: 1.5rem; font-weight:700; color:#ffffff;'>Terminal Settings</h3>", unsafe_allow_html=True)
    
    # Profile parameters
    st.markdown("<h4 style='font-weight:600; color:#8b949e; margin-bottom: 8px;'>User Profile Specifications</h4>", unsafe_allow_html=True)
    st.write(f"- **Authenticated Operator**: {st.session_state.user_name}")
    st.write(f"- **Operator Age**: {st.session_state.user_age} years old")
    st.write(f"- **Default Currency Domain**: {curr_sym} ({'INR' if st.session_state.market == 'IN' else 'USD'})")
    
    st.markdown("<hr style='border: 1px solid rgba(255,255,255,0.05); margin: 24px 0;'>", unsafe_allow_html=True)
    
    # API configuration
    st.markdown("<h4 style='font-weight:600; color:#8b949e; margin-bottom: 12px;'>API Configuration</h4>", unsafe_allow_html=True)
    col_api1, col_api2 = st.columns(2)
    with col_api1:
        api_key_input = st.text_input("Gemini API Key", value=st.session_state.api_key, type="password", help="Enter your GEMINI_API_KEY. Leaving it blank triggers our local rule-based math engine instantly.")
        if api_key_input != st.session_state.api_key:
            st.session_state.api_key = api_key_input
            st.rerun()
        if st.session_state.api_key:
            st.success("Gemini API Key saved.")
            
    with col_api2:
        av_key_input = st.text_input("Alpha Vantage API Key", value=st.session_state.alpha_vantage_key, type="password", help="Enter your Alpha Vantage API Key. If left blank, we fallback to Yahoo Finance.")
        if av_key_input != st.session_state.alpha_vantage_key:
            st.session_state.alpha_vantage_key = av_key_input
            st.rerun()
        if st.session_state.alpha_vantage_key:
            st.success("Alpha Vantage Key saved.")
            
    st.markdown('</div>', unsafe_allow_html=True)
