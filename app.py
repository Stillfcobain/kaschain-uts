import streamlit as st
import hashlib
import json
import html
import pandas as pd
from datetime import datetime, date

# ==========================================
# KONFIGURASI HALAMAN & CUSTOM CSS (DRIBBBLE STYLE)
# ==========================================
st.set_page_config(
    page_title="KasChain — Blockchain Financial Dashboard",
    page_icon="K",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600;6..72,700&display=swap');

/* Base Theme */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #18181B;
}

.stApp {
    background-color: #FFFFFF;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    padding-left: 2.2rem;
    padding-right: 2.2rem;
    max-width: 1380px;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: transparent;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
    background-color: #F8F9FA;
    border-right: 1px solid #EAECEF;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 1.4rem;
    padding-left: 1.1rem;
    padding-right: 1.1rem;
}

.brand-header {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    padding-bottom: 1.1rem;
    margin-bottom: 1rem;
    border-bottom: 1px solid #EAECEF;
}
.brand-logo {
    width: 30px;
    height: 30px;
    background-color: #14532D;
    color: #FFFFFF;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Newsreader', serif;
    font-weight: 700;
    font-size: 1.1rem;
}
.brand-name {
    font-family: 'Newsreader', serif;
    font-size: 1.45rem;
    font-weight: 700;
    color: #18181B;
    letter-spacing: -0.02em;
}

/* Sidebar Radio Navigation */
div[data-testid="stSidebar"] div[role="radiogroup"] > label {
    padding: 0.5rem 0.75rem;
    border-radius: 8px;
    margin-bottom: 0.2rem;
    transition: background-color 0.15s ease;
}
div[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background-color: #EFEFEF;
}

/* Sidebar Student Card */
.sidebar-meta {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 12px;
    padding: 0.85rem 0.95rem;
    margin-top: 1rem;
    font-size: 0.76rem;
    color: #52525B;
}
.sidebar-meta-title {
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #71717A;
    margin-bottom: 0.45rem;
}
.sidebar-meta-row {
    display: flex;
    justify-content: space-between;
    padding: 0.18rem 0;
    gap: 0.4rem;
}
.sidebar-meta-val {
    font-weight: 600;
    color: #18181B;
    text-align: right;
}

/* Typography Headings (Editorial Serif like Dribbble) */
.serif-h1 {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 1.95rem;
    font-weight: 600;
    color: #18181B;
    letter-spacing: -0.02em;
    margin: 0.2rem 0 0.9rem 0;
    line-height: 1.2;
}
.serif-h2 {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 1.45rem;
    font-weight: 600;
    color: #18181B;
    letter-spacing: -0.01em;
    margin: 0;
}

/* Top Bar Status */
.topbar-wrap {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 0.85rem;
    margin-bottom: 0.85rem;
    border-bottom: 1px solid #F1F5F9;
}
.page-crumb {
    font-size: 0.88rem;
    font-weight: 600;
    color: #18181B;
}
.net-status-ok {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background-color: #F0FDF4;
    border: 1px solid #BBF7D0;
    color: #15803D;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
}
.net-status-err {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    background-color: #FEF2F2;
    border: 1px solid #FECACA;
    color: #B91C1C;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
}
.dot-green {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background-color: #16A34A;
}
.dot-red {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background-color: #DC2626;
}

/* Buttons Styling (Clean Minimalist Outline & Solid Dark) */
div.stButton > button {
    border-radius: 9px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    padding: 0.42rem 0.9rem !important;
    border: 1px solid #E4E4E7 !important;
    background-color: #FFFFFF !important;
    color: #18181B !important;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03) !important;
    transition: all 0.15s ease !important;
}
div.stButton > button:hover {
    background-color: #F8F9FA !important;
    border-color: #D4D4D8 !important;
}
div.stButton > button[kind="primary"] {
    background-color: #18181B !important;
    color: #FFFFFF !important;
    border: 1px solid #18181B !important;
}
div.stButton > button[kind="primary"]:hover {
    background-color: #27272A !important;
}

div.stDownloadButton > button {
    border-radius: 9px !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
    padding: 0.42rem 0.9rem !important;
    border: 1px solid #E4E4E7 !important;
    background-color: #FFFFFF !important;
    color: #18181B !important;
}

/* Unified 3-Column Metric Box (Matches Dribbble Money In / Money Out / Portfolio) */
.summary-panel {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 16px;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    margin-top: 0.6rem;
    margin-bottom: 1.6rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
}
@media (max-width: 768px) {
    .summary-panel {
        grid-template-columns: 1fr;
    }
}
.summary-col {
    padding: 1.35rem 1.55rem;
    border-right: 1px solid #F1F5F9;
}
.summary-col:last-child {
    border-right: none;
}
.sum-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.15rem;
}
.sum-title {
    font-size: 0.88rem;
    font-weight: 600;
    color: #18181B;
}
.sum-dots {
    color: #A1A1AA;
    font-weight: 700;
    letter-spacing: 1px;
}
.sum-sub {
    font-size: 0.76rem;
    color: #7171
