import streamlit as st
import hashlib
import json
import html
import pandas as pd
from datetime import datetime, date

# ==========================================
# KONFIGURASI HALAMAN
# ==========================================
st.set_page_config(
    page_title="KasChain — Blockchain Financial System",
    page_icon="K",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# LOGIKA INTI BLOCKCHAIN (SHA-256, JSON & PoW)
# ==========================================
DIFFICULTY_PREFIX = "00"


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def hitung_sha256(index: int, timestamp: str, data: dict, previous_hash: str, nonce: int = 0) -> str:
    blok_objek = {
        "index": index,
        "timestamp": timestamp,
        "data": data,
        "previous_hash": previous_hash,
        "nonce": nonce
    }
    blok_string = json.dumps(blok_objek, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blok_string.encode("utf-8")).hexdigest()


def mine_blok(index: int, timestamp: str, data: dict, previous_hash: str) -> tuple[int, str]:
    nonce = 0
    while True:
        candidate_hash = hitung_sha256(index, timestamp, data, previous_hash, nonce)
        if candidate_hash.startswith(DIFFICULTY_PREFIX):
            return nonce, candidate_hash
        nonce += 1


def buat_genesis_block() -> dict:
    index = 0
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data = {"info": "Genesis Block — Inisialisasi Buku Besar KasChain"}
    previous_hash = "0" * 64
    nonce, current_hash = mine_blok(index, timestamp, data, previous_hash)
    return {
        "index": index,
        "timestamp": timestamp,
        "data": data,
        "previous_hash": previous_hash,
        "nonce": nonce,
        "current_hash": current_hash
    }


def tambah_blok_baru(data_transaksi: dict):
    rantai = st.session_state.blockchain
    blok_sebelumnya = rantai[-1]
    index = len(rantai)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    previous_hash = blok_sebelumnya["current_hash"]
    nonce, current_hash = mine_blok(index, timestamp, data_transaksi, previous_hash)
    rantai.append({
        "index": index,
        "timestamp": timestamp,
        "data": data_transaksi,
        "previous_hash": previous_hash,
        "nonce": nonce,
        "current_hash": current_hash
    })


def cek_integritas_rantai(rantai: list) -> tuple[bool, str, set]:
    blok_rusak = set()
    pesan_error = ""
    for i in range(len(rantai)):
        blok = rantai[i]
        nonce_val = blok.get("nonce", 0)
        hash_ulang = hitung_sha256(
            blok["index"],
            blok["timestamp"],
            blok["data"],
            blok["previous_hash"],
            nonce_val
        )
        if blok["current_hash"] != hash_ulang:
            blok_rusak.add(i)
            if not pesan_error:
                pesan_error = f"Manipulasi terdeteksi pada BLOCK #{blok['index']} — hash SHA-256 tidak sesuai."
        if i > 0 and blok["previous_hash"] != rantai[i - 1]["current_hash"]:
            blok_rusak.add(i)
            if not pesan_error:
                pesan_error = f"Rantai terputus antara BLOCK #{i - 1} dan BLOCK #{i}."
    if blok_rusak:
        return False, pesan_error, blok_rusak
    return True, "SHA-256 Ledger Verified", set()


def hitung_ringkasan_kas(rantai: list) -> tuple[int, int, int]:
    masuk = sum(
        b["data"].get("jumlah_uang", 0)
        for b in rantai[1:]
        if b["data"].get("jenis_transaksi") == "Uang Masuk"
    )
    keluar = sum(
        b["data"].get("jumlah_uang", 0)
        for b in rantai[1:]
        if b["data"].get("jenis_transaksi") == "Uang Keluar"
    )
    return masuk, keluar, (masuk - keluar)


def format_rp(nominal: int) -> str:
    return f"Rp{nominal:,.0f}".replace(",", ".")


# Inisialisasi Session State
if "blockchain" not in st.session_state:
    st.session_state.blockchain = [buat_genesis_block()]

if "users_db" not in st.session_state:
    st.session_state.users_db = {
        "gibran": {
            "nama": "Gibran Ahmad",
            "role": "Bendahara Utama",
            "password_hash": hash_password("247006")
        },
        "demo": {
            "nama": "Operator Demo",
            "role": "Bendahara Kas",
            "password_hash": hash_password("demo123")
        }
    }

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"

if "show_input_panel" not in st.session_state:
    st.session_state.show_input_panel = False


# ==========================================
# HITUNG RINGKASAN & INTEGRITAS
# ==========================================
total_masuk, total_keluar, saldo_akhir = hitung_ringkasan_kas(st.session_state.blockchain)
is_valid, status_msg, corrupt_indices = cek_integritas_rantai(st.session_state.blockchain)


# ==========================================
# GLOBAL CSS (MENGATUR TEMA LOGIN & DASHBOARD)
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Newsreader:opsz,wght@6..72,500;6..72,600;6..72,700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #18181B;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: transparent;
}

/* Tombol Minimalis */
div.stButton > button {
    border-radius: 10px !important;
    font-size: 0.83rem !important;
    font-weight: 500 !important;
    padding: 0.46rem 0.95rem !important;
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
    background: linear-gradient(180deg, #3F3F46 0%, #18181B 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid #18181B !important;
}
div.stButton > button[kind="primary"]:hover {
    background: linear-gradient(180deg, #27272A 0%, #09090B 100%) !important;
}
div.stDownloadButton > button {
    border-radius: 10px !important;
    font-size: 0.83rem !important;
    font-weight: 500 !important;
    padding: 0.46rem 0.95rem !important;
    border: 1px solid #E4E4E7 !important;
    background-color: #FFFFFF !important;
    color: #18181B !important;
}
</style>
""", unsafe_allow_html=True)


# ==============================================================================
# TAMPILAN 1: HALAMAN LOGIN FULL-SCREEN (SESUAI REFERENSI DRIBBBLE KEDUA)
# ==============================================================================
if st.session_state.current_user is None:
    st.markdown("""
<style>
section[data-testid="stSidebar"] {
    display: none !important;
}
.stApp {
    background-color: #ECEEF2;
}
.block-container {
    padding-top: 2.2rem;
    padding-bottom: 2.5rem;
    max-width: 1060px;
}
/* Outer White Frame mimicking Dribbble shot */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border-radius: 26px !important;
    border: 1px solid #E4E4E7 !important;
    padding: 1.35rem !important;
    box-shadow: 0 24px 48px -12px rgba(15, 23, 42, 0.08) !important;
}
.login-brand-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.75rem;
    padding: 0 0.25rem;
}
.login-pill-id {
    font-size: 0.73rem;
    font-weight: 600;
    color: #52525B;
    background-color: #F4F4F5;
    border: 1px solid #E4E4E7;
    padding: 0.25rem 0.7rem;
    border-radius: 999px;
}
.auth-logo-wrap {
    display: flex;
    justify-content: center;
    margin-top: 0.5rem;
    margin-bottom: 0.9rem;
}
.auth-logo-badge {
    width: 48px;
    height: 48px;
    background: linear-gradient(180deg, #3F3F46 0%, #18181B 100%);
    border-radius: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 8px 16px rgba(24, 24, 27, 0.18);
}
.auth-heading {
    text-align: center;
    font-size: 1.45rem;
    font-weight: 700;
    color: #18181B;
    letter-spacing: -0.02em;
    margin-bottom: 0.25rem;
}
.auth-subtext {
    text-align: center;
    font-size: 0.83rem;
    color: #71717A;
    margin-bottom: 1.25rem;
}
.or-divider {
    display: flex;
    align-items: center;
    text-align: center;
    color: #A1A1AA;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    margin: 0.95rem 0;
}
.or-divider::before,
.or-divider::after {
    content: '';
    flex: 1;
    border-bottom: 1px solid #E4E4E7;
}
.or-divider:not(:empty)::before {
    margin-right: 0.8rem;
}
.or-divider:not(:empty)::after {
    margin-left: 0.8rem;
}
/* Dark Showcase Panel on Right */
.showcase-panel {
    background-color: #27272A;
    background-image:
        linear-gradient(to right, rgba(255, 255, 255, 0.045) 1px, transparent 1px),
        linear-gradient(to bottom, rgba(255, 255, 255, 0.045) 1px, transparent 1px),
        radial-gradient(circle at top left, #45454B 0%, #18181B 85%);
    background-size: 30px 30px, 30px 30px, 100% 100%;
    border-radius: 20px;
    padding: 2.1rem 1.85rem;
    color: #FFFFFF;
    min-height: 515px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.12);
}
.floating-stack {
    position: relative;
    padding-top: 0.4rem;
}
.float-card-top {
    background: #FFFFFF;
    color: #18181B;
    border-radius: 16px;
    padding: 1.05rem 1.2rem;
    width: 78%;
    box-shadow: 0 16px 32px rgba(0, 0, 0, 0.3);
}
.float-card-bottom {
    background: #FFFFFF;
    color: #18181B;
    border-radius: 16px;
    padding: 1.05rem 1.2rem;
    width: 75%;
    margin-left: auto;
    margin-top: -1.15rem;
    position: relative;
    z-index: 2;
    box-shadow: 0 18px 36px rgba(0, 0, 0, 0.38);
}
.fc-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.76rem;
    font-weight: 600;
    color: #52525B;
    margin-bottom: 0.35rem;
}
.fc-metric {
    font-size: 1.22rem;
    font-weight: 700;
    color: #18181B;
    display: flex;
    align-items: baseline;
    gap: 0.45rem;
}
.fc-badge {
    font-size: 0.68rem;
    font-weight: 600;
    color: #16A34A;
    background: #F0FDF4;
    padding: 0.12rem 0.45rem;
    border-radius: 999px;
}
.donut-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0.45rem 0;
}
.fc-legend {
    display: flex;
    justify-content: center;
    gap: 0.9rem;
    font-size: 0.68rem;
    font-weight: 600;
    color: #52525B;
    margin-top: 0.35rem;
}
.leg-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 2px;
    margin-right: 4px;
}
.showcase-footer {
    text-align: center;
    margin-top: 1.35rem;
}
.showcase-title {
    font-size: 1.32rem;
    font-weight: 700;
    color: #FFFFFF;
    margin-bottom: 0.4rem;
    letter-spacing: -0.01em;
}
.showcase-desc {
    font-size: 0.79rem;
    color: #A1A1AA;
    line-height: 1.55;
    max-width: 340px;
    margin: 0 auto 0.95rem auto;
}
.carousel-dots {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 6px;
}
.c-pill {
    width: 18px;
    height: 4px;
    border-radius: 999px;
    background-color: #FFFFFF;
}
.c-dot {
    width: 4px;
    height: 4px;
    border-radius: 50%;
    background-color: #71717A;
}
</style>
""", unsafe_allow_html=True)

    with st.container(border=True):
        col_left, col_right = st.columns([1, 1.05], gap="large")

        # SISI KIRI: FORM SIGN IN / SIGN UP
        with col_left:
            st.markdown("""
<div class="login-brand-top">
<span class="login-pill-id">KasChain • SIF255426</span>
<span class="login-pill-id">Gibran Ahmad (247006517022)</span>
</div>
<div class="auth-logo-wrap">
<div class="auth-logo-badge">
<svg width="24" height="24" viewBox="0 0 24 24" fill="none">
<circle cx="9" cy="12" r="5" fill="#FFFFFF"/>
<path d="M14 7.5C16.2 8.7 17.5 10.2 17.5 12C17.5 13.8 16.2 15.3 14 16.5" stroke="#A1A1AA" stroke-width="2.2" stroke-linecap="round"/>
<path d="M17.5 5.5C20.2 7.2 21.5 9.4 21.5 12C21.5 14.6 20.2 16.8 17.5 18.5" stroke="#71717A" stroke-width="2" stroke-linecap="round"/>
</svg>
</div>
</div>
""", unsafe_allow_html=True)

            if st.session_state.auth_mode == "login":
                st.markdown('<div class="auth-heading">Sign in to your account</div>', unsafe_allow_html=True)
                st.markdown('<div class="auth-subtext">Enter your details to login to KasChain Dashboard</div>', unsafe_allow_html=True)

                with st.form("login_screen_form"):
                    in_user = st.text_input("Username", placeholder="gibran atau demo")
                    in_pass = st.text_input("Password", type="password", placeholder="••••••••")

                    c_r1, c_r2 = st.columns([1.15, 1])
                    with c_r1:
                        st.checkbox("Keep me logged in", value=True)
                    with c_r2:
                        st.markdown('<div style="text-align:right; font-size:0.75rem; color:#71717A; padding-top:0.35rem;">Default: gibran / 247006</div>', unsafe_allow_html=True)

                    if st.form_submit_button("Sign in", type="primary", use_container_width=True):
                        uname = in_user.strip().lower()
                        if uname in st.session_state.users_db and st.session_state.users_db[uname]["password_hash"] == hash_password(in_pass):
                            akun = st.session_state.users_db[uname]
                            st.session_state.current_user = {
                                "username": uname,
                                "nama": akun["nama"],
                                "role": akun["role"]
                            }
                            st.rerun()
                        else:
                            st.error("Username atau password salah.")

                st.markdown('<div class="or-divider">OR</div>', unsafe_allow_html=True)

                if st.button("Quick Demo Login — Gibran Ahmad (1-Klik)", use_container_width=True):
                    st.session_state.current_user = {
                        "username": "gibran",
                        "nama": "Gibran Ahmad",
                        "role": "Bendahara Utama"
                    }
                    st.rerun()

                st.write("")
                s1, s2 = st.columns([1.55, 1])
                with s1:
                    st.markdown('<div style="text-align:right; font-size:0.82rem; color:#71717A; padding-top:0.42rem;">Don\'t have an account?</div>', unsafe_allow_html=True)
                with s2:
                    if st.button("Sign up", key="btn_to_signup"):
                        st.session_state.auth_mode = "register"
                        st.rerun()

            else:
                st.markdown('<div class="auth-heading">Create your account</div>', unsafe_allow_html=True)
                st.markdown('<div class="auth-subtext">Register a new Bendahara account for KasChain</div>', unsafe_allow_html=True)

                with st.form("signup_screen_form"):
                    reg_nama = st.text_input("Full Name", placeholder="Andi Pratama")
                    reg_user = st.text_input("Username", placeholder="andi01")
                    reg_pass = st.text_input("Password", type="password", placeholder="Min. 4 characters")

                    if st.form_submit_button("Sign up & Enter Dashboard", type="primary", use_container_width=True):
                        u_clean = reg_user.strip().lower()
                        n_clean = reg_nama.strip()
                        if not n_clean or not u_clean or " " in u_clean:
                            st.error("Nama lengkap dan username (tanpa spasi) wajib diisi.")
                        elif u_clean in st.session_state.users_db:
                            st.error("Username sudah terdaftar.")
                        elif len(reg_pass) < 4:
                            st.error("Password minimal 4 karakter.")
                        else:
                            st.session_state.users_db[u_clean] = {
                                "nama": n_clean,
                                "role": "Bendahara",
                                "password_hash": hash_password(reg_pass)
                            }
                            st.session_state.current_user = {
                                "username": u_clean,
                                "nama": n_clean,
                                "role": "Bendahara"
                            }
                            st.session_state.auth_mode = "login"
                            st.rerun()

                st.write("")
                b1, b2 = st.columns([1.55, 1])
                with b1:
                    st.markdown('<div style="text-align:right; font-size:0.82rem; color:#71717A; padding-top:0.42rem;">Already have an account?</div>', unsafe_allow_html=True)
                with b2:
                    if st.button("Sign in", key="btn_to_signin"):
                        st.session_state.auth_mode = "login"
                        st.rerun()

        # SISI KANAN: DARK SHOWCASE CARD DENGAN FLOATING METRICS
        with col_right:
            total_blok = len(st.session_state.blockchain)
            st.markdown(f"""
<div class="showcase-panel">
<div class="floating-stack">
<div class="float-card-top">
<div class="fc-header">
<span>KasChain Ledger Balance</span>
<span>•••</span>
</div>
<div class="fc-metric">
<span>{format_rp(saldo_akhir)}</span>
<span class="fc-badge">SHA-256</span>
</div>
<svg width="100%" height="58" viewBox="0 0 240 58" fill="none" style="margin-top:0.45rem;">
<defs>
<linearGradient id="loginAreaGrad" x1="0" y1="0" x2="0" y2="1">
<stop offset="0%" stop-color="#8B5CF6" stop-opacity="0.24"/>
<stop offset="100%" stop-color="#8B5CF6" stop-opacity="0.0"/>
</linearGradient>
</defs>
<path d="M4 46 Q 42 38, 76 30 T 138 25 T 195 14 L 236 8 L 236 56 L 4 56 Z" fill="url(#loginAreaGrad)"/>
<path d="M4 46 Q 42 38, 76 30 T 138 25 T 195 14 L 236 8" stroke="#7C3AED" stroke-width="2.2" fill="none" stroke-linecap="round"/>
<circle cx="138" cy="25" r="3.8" fill="#FFFFFF" stroke="#7C3AED" stroke-width="2.2"/>
</svg>
</div>
<div class="float-card-bottom">
<div class="fc-header">
<span>Chain Integrity Status</span>
<span style="font-size:0.68rem; color:#71717A; border:1px solid #E4E4E7; padding:1px 7px; border-radius:6px;">{total_blok} Blocks</span>
</div>
<div class="donut-wrap">
<svg width="96" height="96" viewBox="0 0 100 100">
<circle cx="50" cy="50" r="36" fill="none" stroke="#F4F4F5" stroke-width="11"/>
<circle cx="50" cy="50" r="36" fill="none" stroke="#7C3AED" stroke-width="11" stroke-dasharray="155 226" stroke-linecap="round" transform="rotate(-90 50 50)"/>
<circle cx="50" cy="50" r="36" fill="none" stroke="#F97316" stroke-width="11" stroke-dasharray="55 226" stroke-dashoffset="-162" stroke-linecap="round" transform="rotate(-90 50 50)"/>
<text x="50" y="48" text-anchor="middle" font-size="13" font-weight="700" fill="#18181B">100%</text>
<text x="50" y="61" text-anchor="middle" font-size="7.5" fill="#71717A">SHA-256</text>
</svg>
</div>
<div class="fc-legend">
<span><i class="leg-dot" style="background:#7C3AED;"></i>Genesis</span>
<span><i class="leg-dot" style="background:#F97316;"></i>PoW Nonce</span>
<span><i class="leg-dot" style="background:#16A34A;"></i>Verified</span>
</div>
</div>
</div>
<div class="showcase-footer">
<div class="showcase-title">Smart Tools for Smart Management</div>
<div class="showcase-desc">Kelola dan audit arus kas organisasi dengan sistem pencatatan blok kriptografi SHA-256 yang transparan dan anti-manipulasi.</div>
<div class="carousel-dots">
<span class="c-pill"></span>
<span class="c-dot"></span>
<span class="c-dot"></span>
</div>
</div>
</div>
""", unsafe_allow_html=True)


# ==============================================================================
# TAMPILAN 2: DASHBOARD & HALAMAN UTAMA (SESUAI REFERENSI DRIBBBLE PERTAMA)
# ==============================================================================
else:
    user_aktif = st.session_state.current_user

    st.markdown("""
<style>
.stApp {
    background-color: #FFFFFF;
}
.block-container {
    padding-top: 1.4rem;
    padding-bottom: 3rem;
    padding-left: 2.2rem;
    padding-right: 2.2rem;
    max-width: 1380px;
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

div[data-testid="stSidebar"] div[role="radiogroup"] > label {
    padding: 0.5rem 0.75rem;
    border-radius: 8px;
    margin-bottom: 0.2rem;
    transition: background-color 0.15s ease;
}
div[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background-color: #EFEFEF;
}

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

/* Editorial Serif Headings */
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

/* Top Bar */
.topbar-wrap {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 0.85rem;
    margin-bottom: 0.85rem;
    border-bottom: 1px solid #F1F5F9;
    flex-wrap: wrap;
    gap: 0.5rem;
}
.page-crumb {
    font-size: 0.88rem;
    font-weight: 600;
    color: #18181B;
}
.topbar-right {
    display: flex;
    align-items: center;
    gap: 0.65rem;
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
.user-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background-color: #F4F4F5;
    border: 1px solid #E4E4E7;
    color: #18181B;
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
    color: #71717A;
    margin-bottom: 1.15rem;
}
.sum-bottom {
    display: flex;
    align-items: baseline;
    gap: 0.65rem;
    flex-wrap: wrap;
}
.sum-amount {
    font-size: 1.65rem;
    font-weight: 700;
    color: #18181B;
    letter-spacing: -0.02em;
}
.trend-up {
    font-size: 0.74rem;
    font-weight: 600;
    color: #16A34A;
}
.trend-down {
    font-size: 0.74rem;
    font-weight: 600;
    color: #DC2626;
}
.trend-neutral {
    font-size: 0.74rem;
    font-weight: 500;
    color: #71717A;
}

/* Block Cards */
.block-card {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
}
.block-card.corrupt {
    border: 1.5px solid #DC2626;
    background-color: #FEF2F2;
}
.bc-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.95rem;
    flex-wrap: wrap;
    gap: 0.5rem;
}
.bc-title-wrap {
    display: flex;
    align-items: center;
    gap: 0.55rem;
}
.bc-icon {
    width: 24px;
    height: 24px;
    border-radius: 6px;
    background-color: #F4F4F5;
    border: 1px solid #E4E4E7;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    color: #18181B;
}
.bc-title {
    font-size: 0.92rem;
    font-weight: 600;
    color: #18181B;
}
.bc-muted {
    font-size: 0.78rem;
    color: #71717A;
    font-family: 'JetBrains Mono', monospace;
}
.bc-badges {
    display: flex;
    align-items: center;
    gap: 0.45rem;
}
.pill-clean {
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.2rem 0.6rem;
    border-radius: 999px;
    background-color: #F4F4F5;
    color: #3F3F46;
}
.pill-in {
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    background-color: #F0FDF4;
    color: #16A34A;
    border: 1px solid #DCFCE7;
}
.pill-out {
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    background-color: #FEF2F2;
    color: #DC2626;
    border: 1px solid #FEE2E2;
}
.bc-main-row {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    flex-wrap: wrap;
    gap: 1rem;
    margin-bottom: 1rem;
}
.bc-amount {
    font-size: 1.45rem;
    font-weight: 700;
    color: #18181B;
    letter-spacing: -0.02em;
}
.bc-meta-grid {
    display: flex;
    gap: 1.5rem;
    flex-wrap: wrap;
    font-size: 0.8rem;
    color: #52525B;
}
.bc-meta-item span {
    display: block;
    font-size: 0.7rem;
    color: #A1A1AA;
    margin-bottom: 0.1rem;
}
.bc-meta-item strong {
    color: #18181B;
    font-weight: 600;
}
.hash-strip {
    background-color: #F8F9FA;
    border: 1px solid #EAECEF;
    border-radius: 10px;
    padding: 0.65rem 0.85rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #3F3F46;
    line-height: 1.55;
}
.hash-strip div {
    word-break: break-all;
}
.hash-key {
    color: #71717A;
    font-weight: 600;
}
.preview-box {
    background-color: #F8F9FA;
    border: 1px dashed #D4D4D8;
    border-radius: 10px;
    padding: 0.75rem 0.9rem;
    margin-top: 0.5rem;
}
.preview-label {
    font-size: 0.7rem;
    font-weight: 600;
    color: #71717A;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.25rem;
}
.preview-hash {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #18181B;
    word-break: break-all;
}
</style>
""", unsafe_allow_html=True)

    # SIDEBAR NAVIGATION
    with st.sidebar:
        st.markdown("""
<div class="brand-header">
<div class="brand-logo">K</div>
<div class="brand-name">KasChain</div>
</div>
""", unsafe_allow_html=True)

        menu_aktif = st.radio(
            "Navigasi",
            [
                "Dashboard",
                "Transactions",
                "Blockchain Explorer",
                "Lab Keamanan",
                "Arsitektur Sistem"
            ],
            label_visibility="collapsed"
        )

        st.markdown("""
<div class="sidebar-meta">
<div class="sidebar-meta-title">Identitas Akademik</div>
<div class="sidebar-meta-row"><span>Mahasiswa</span><span class="sidebar-meta-val">Gibran Ahmad</span></div>
<div class="sidebar-meta-row"><span>NIM</span><span class="sidebar-meta-val">247006517022</span></div>
<div class="sidebar-meta-row"><span>Mata Kuliah</span><span class="sidebar-meta-val">SIF255426 (R.03)</span></div>
<div class="sidebar-meta-row"><span>Dosen</span><span class="sidebar-meta-val">Agus Iskandar, M.Kom</span></div>
<div class="sidebar-meta-row"><span>Fakultas</span><span class="sidebar-meta-val">FTKI — UNAS</span></div>
</div>
""", unsafe_allow_html=True)

        st.write("")
        st.caption(f"Logged in as {user_aktif['nama']}")
        if st.button("Sign out", use_container_width=True, key="sb_signout"):
            st.session_state.current_user = None
            st.session_state.show_input_panel = False
            st.rerun()

    # TOP BAR
    status_html = (
        f'<span class="net-status-ok"><span class="dot-green"></span>{html.escape(status_msg)}</span>'
        if is_valid
        else f'<span class="net-status-err"><span class="dot-red"></span>{html.escape(status_msg)}</span>'
    )

    st.markdown(f"""
<div class="topbar-wrap">
<div class="page-crumb">{html.escape(menu_aktif)}</div>
<div class="topbar-right">
{status_html}
<span class="user-chip">{html.escape(user_aktif['nama'])} • {html.escape(user_aktif['role'])}</span>
</div>
</div>
""", unsafe_allow_html=True)

    # HELPER FORM INPUT TRANSAKSI
    def render_form_transaksi(key_prefix: str = "main"):
        with st.container(border=True):
            st.markdown('<div class="serif-h2">Catat Transaksi Baru ke Blockchain</div>', unsafe_allow_html=True)
            st.caption(f"Operator: {user_aktif['nama']} ({user_aktif['role']}) — Saldo tersedia saat ini: {format_rp(saldo_akhir)}")

            next_idx = len(st.session_state.blockchain)
            default_id = f"TRX{next_idx:03d}"

            f1, f2, f3 = st.columns(3)
            with f1:
                id_trx = st.text_input("ID Transaksi", value=default_id, key=f"{key_prefix}_id")
            with f2:
                nama_user = st.text_input("Nama Pengguna", value=user_aktif["nama"], key=f"{key_prefix}_nama")
            with f3:
                jenis_trx = st.selectbox("Jenis Transaksi", ["Uang Masuk", "Uang Keluar"], key=f"{key_prefix}_jenis")

            f4, f5, f6 = st.columns(3)
            with f4:
                nominal_trx = st.number_input("Jumlah Uang (Rp)", min_value=0, step=1000, value=10000, key=f"{key_prefix}_nom")
            with f5:
                tgl_trx = st.date_input("Tanggal Transaksi", value=date.today(), key=f"{key_prefix}_tgl")
            with f6:
                ket_trx = st.text_input("Keterangan", placeholder="Setoran kas / Pembelian Spidol", key=f"{key_prefix}_ket")

            preview_data = {
                "id_transaksi": id_trx.strip().upper(),
                "nama_pengguna": nama_user.strip(),
                "jenis_transaksi": jenis_trx,
                "jumlah_uang": int(nominal_trx),
                "tanggal_transaksi": str(tgl_trx),
                "keterangan": ket_trx.strip(),
                "dicatat_oleh": user_aktif["username"]
            }
            preview_hash = hitung_sha256(
                next_idx,
                datetime.now().strftime("%Y-%m-%d %H:%M"),
                preview_data,
                st.session_state.blockchain[-1]["current_hash"],
                0
            )

            st.markdown(f"""
<div class="preview-box">
<div class="preview-label">Live SHA-256 Preview (Block #{next_idx})</div>
<div class="preview-hash">{preview_hash}</div>
</div>
""", unsafe_allow_html=True)

            st.write("")
            if st.button("Simpan & Kunci Blok Baru", type="primary", key=f"{key_prefix}_submit"):
                id_clean = id_trx.strip().upper()
                nama_clean = nama_user.strip()
                ket_clean = ket_trx.strip()
                existing_ids = [b["data"].get("id_transaksi", "") for b in st.session_state.blockchain[1:]]

                if not id_clean:
                    st.error("ID Transaksi wajib diisi.")
                elif id_clean in existing_ids:
                    st.error(f"ID '{id_clean}' sudah tercatat di blockchain.")
                elif not nama_clean:
                    st.error("Nama Pengguna wajib diisi.")
                elif nominal_trx <= 0:
                    st.error("Jumlah Uang harus lebih besar dari Rp0.")
                elif jenis_trx == "Uang Keluar" and int(nominal_trx) > saldo_akhir:
                    st.error(f"Kontrol Saldo Bisnis: Saldo kas ({format_rp(saldo_akhir)}) tidak mencukupi untuk pengeluaran {format_rp(int(nominal_trx))}.")
                elif not ket_clean:
                    st.error("Keterangan transaksi wajib diisi.")
                else:
                    tambah_blok_baru({
                        "id_transaksi": id_clean,
                        "nama_pengguna": nama_clean,
                        "jenis_transaksi": jenis_trx,
                        "jumlah_uang": int(nominal_trx),
                        "tanggal_transaksi": str(tgl_trx),
                        "keterangan": ket_clean,
                        "dicatat_oleh": f"{user_aktif['nama']} ({user_aktif['role']})"
                    })
                    st.session_state.show_input_panel = False
                    st.rerun()

    # HELPER KARTU BLOK
    def render_kartu_blok(daftar_blok: list):
        for blok in daftar_blok:
            idx = blok["index"]
            rusak = idx in corrupt_indices
            nonce_val = blok.get("nonce", 0)
            card_class = "block-card corrupt" if rusak else "block-card"

            if idx == 0:
                header_title = "Genesis Block"
                header_sub = "BLOCK #0"
                badge_html = f'<span class="pill-clean">Nonce {nonce_val}</span><span class="pill-clean">Initial Block</span>'
                main_content = f"""
<div class="bc-main-row">
<div class="bc-amount">Rp0</div>
<div class="bc-meta-grid">
<div class="bc-meta-item"><span>Keterangan Sistem</span><strong>{html.escape(blok['data']['info'])}</strong></div>
<div class="bc-meta-item"><span>Timestamp</span><strong>{html.escape(blok['timestamp'])}</strong></div>
</div>
</div>
"""
            else:
                d = blok["data"]
                id_t = html.escape(d.get("id_transaksi", "-"))
                nama_t = html.escape(d.get("nama_pengguna", "-"))
                jenis_t = d.get("jenis_transaksi", "-")
                jml_t = format_rp(d.get("jumlah_uang", 0))
                tgl_t = html.escape(d.get("tanggal_transaksi", "-"))
                ket_t = html.escape(d.get("keterangan", "-"))

                header_title = f"Transaksi {id_t}"
                header_sub = f"BLOCK #{idx}"
                if rusak:
                    status_pill = '<span class="pill-out">Hash Tidak Valid</span>'
                elif jenis_t == "Uang Masuk":
                    status_pill = '<span class="pill-in">Uang Masuk</span>'
                else:
                    status_pill = '<span class="pill-out">Uang Keluar</span>'

                badge_html = f'<span class="pill-clean">Nonce {nonce_val}</span>{status_pill}'
                main_content = f"""
<div class="bc-main-row">
<div class="bc-amount">{jml_t}</div>
<div class="bc-meta-grid">
<div class="bc-meta-item"><span>Nama Pengguna</span><strong>{nama_t}</strong></div>
<div class="bc-meta-item"><span>Tanggal</span><strong>{tgl_t}</strong></div>
<div class="bc-meta-item"><span>Keterangan</span><strong>{ket_t}</strong></div>
<div class="bc-meta-item"><span>Waktu Blok</span><strong>{html.escape(blok['timestamp'])}</strong></div>
</div>
</div>
"""

            st.markdown(f"""
<div class="{card_class}">
<div class="bc-top">
<div class="bc-title-wrap">
<span class="bc-icon">#{idx}</span>
<span class="bc-title">{header_title}</span>
<span class="bc-muted">{header_sub}</span>
</div>
<div class="bc-badges">{badge_html}</div>
</div>
{main_content}
<div class="hash-strip">
<div><span class="hash-key">Previous Hash :</span> {blok['previous_hash']}</div>
<div><span class="hash-key">Current Hash  :</span> {blok['current_hash']}</div>
</div>
</div>
""", unsafe_allow_html=True)

    # ==========================================
    # MENU 1: DASHBOARD (OVERVIEW)
    # ==========================================
    if menu_aktif == "Dashboard":
        st.markdown('<h1 class="serif-h1">Overview</h1>', unsafe_allow_html=True)

        # Baris Tombol Aksi (Mirip + Deposit, Create Invoice, Move Money di Dribbble)
        b1, b2, b3, b4, spacer, b5 = st.columns([1.2, 1.15, 0.95, 1.05, 1.25, 1.35])
        with b1:
            lbl_btn = "Tutup Form" if st.session_state.show_input_panel else "+ Deposit / Kas"
            if st.button(lbl_btn, use_container_width=True):
                st.session_state.show_input_panel = not st.session_state.show_input_panel
                st.rerun()
        with b2:
            if st.button("Contoh Soal", use_container_width=True):
                st.session_state.blockchain = [buat_genesis_block()]
                sampel = [
                    {"id_transaksi": "TRX001", "nama_pengguna": "Andi", "jenis_transaksi": "Uang Masuk", "jumlah_uang": 10000, "tanggal_transaksi": str(date.today()), "keterangan": "Setoran kas awal"},
                    {"id_transaksi": "TRX002", "nama_pengguna": "Budi", "jenis_transaksi": "Uang Masuk", "jumlah_uang": 10000, "tanggal_transaksi": str(date.today()), "keterangan": "Setoran kas anggota"},
                    {"id_transaksi": "TRX003", "nama_pengguna": "Bendahara", "jenis_transaksi": "Uang Keluar", "jumlah_uang": 5000, "tanggal_transaksi": str(date.today()), "keterangan": "Pembelian Spidol"}
                ]
                for item in sampel:
                    tambah_blok_baru(item)
                st.rerun()
        with b3:
            if st.button("Reset Rantai", use_container_width=True):
                st.session_state.blockchain = [buat_genesis_block()]
                st.rerun()
        with b4:
            st.download_button(
                label="Ekspor .JSON",
                data=json.dumps(st.session_state.blockchain, indent=2, ensure_ascii=False),
                file_name="kaschain_ledger_gibran.json",
                mime="application/json",
                use_container_width=True
            )
        with b5:
            if st.button("+ Tambah Blok Baru", type="primary", use_container_width=True):
                st.session_state.show_input_panel = True
                st.rerun()

        if st.session_state.show_input_panel:
            st.write("")
            render_form_transaksi("dash")

        # Kartu Ringkasan 3 Kolom Terpadu (Money In / Money Out / Net Balance)
        jumlah_trx = len(st.session_state.blockchain) - 1
        st.markdown(f"""
<div class="summary-panel">
<div class="summary-col">
<div class="sum-head"><span class="sum-title">Money In (Uang Masuk)</span><span class="sum-dots">•••</span></div>
<div class="sum-sub">Akumulasi penerimaan kas terverifikasi</div>
<div class="sum-bottom">
<span class="sum-amount">{format_rp(total_masuk)}</span>
<span class="trend-up">▲ Kas Masuk</span>
</div>
</div>
<div class="summary-col">
<div class="sum-head"><span class="sum-title">Money Out (Uang Keluar)</span><span class="sum-dots">•••</span></div>
<div class="sum-sub">Akumulasi pengeluaran operasional</div>
<div class="sum-bottom">
<span class="sum-amount">{format_rp(total_keluar)}</span>
<span class="trend-down">▼ Kas Keluar</span>
</div>
</div>
<div class="summary-col">
<div class="sum-head"><span class="sum-title">Net Balance (Saldo Kas)</span><span class="sum-dots">•••</span></div>
<div class="sum-sub">Kapasitas saldo aktif di rantai blok</div>
<div class="sum-bottom">
<span class="sum-amount">{format_rp(saldo_akhir)}</span>
<span class="trend-neutral">{len(st.session_state.blockchain)} Blok ({jumlah_trx} Trx)</span>
</div>
</div>
</div>
""", unsafe_allow_html=True)

        # Bagian Rantai Blok
        sec_left, sec_right = st.columns([3, 1])
        with sec_left:
            st.markdown('<h2 class="serif-h2">Blockchain Ledger</h2>', unsafe_allow_html=True)
        with sec_right:
            cari_cepat = st.text_input("Cari", placeholder="Cari ID, nama, hash...", label_visibility="collapsed")

        st.write("")
        rantai_tampil = st.session_state.blockchain
        if cari_cepat.strip():
            q = cari_cepat.strip().lower()
            rantai_tampil = [b for b in st.session_state.blockchain if q in json.dumps(b).lower()]

        if not rantai_tampil:
            st.info("Tidak ada blok yang cocok dengan pencarian.")
        else:
            render_kartu_blok(rantai_tampil)

        st.write("")
        # Bagian Laporan & Grafik (Mirip Bagian "My balance" dengan toggle Chart | Table)
        with st.container(border=True):
            b_left, b_right = st.columns([3, 1])
            with b_left:
                st.caption("My balance & Audit Report")
                st.markdown(f'<div style="font-size:1.65rem; font-weight:700; color:#18181B;">{format_rp(saldo_akhir)}</div>', unsafe_allow_html=True)
            with b_right:
                mode_laporan = st.radio("Tampilan", ["Chart", "Table"], horizontal=True, label_visibility="collapsed")

            if len(st.session_state.blockchain) <= 1:
                st.info("Klik tombol 'Contoh Soal' atau tambahkan transaksi baru untuk menampilkan grafik dan tabel audit.")
            elif mode_laporan == "Chart":
                saldo_jalan = 0
                titik = [{"Blok": "Block 0", "Saldo": 0}]
                for b in st.session_state.blockchain[1:]:
                    d = b["data"]
                    saldo_jalan += d["jumlah_uang"] if d["jenis_transaksi"] == "Uang Masuk" else -d["jumlah_uang"]
                    titik.append({"Blok": f"Block {b['index']}", "Saldo": saldo_jalan})
                df_chart = pd.DataFrame(titik).set_index("Blok")
                st.area_chart(df_chart, color="#15803D", height=230)
            else:
                rows = []
                for b in st.session_state.blockchain[1:]:
                    d = b["data"]
                    rows.append({
                        "Blok": f"BLOCK #{b['index']}",
                        "ID Transaksi": d["id_transaksi"],
                        "Tanggal": d["tanggal_transaksi"],
                        "Pengguna": d["nama_pengguna"],
                        "Jenis": d["jenis_transaksi"],
                        "Nominal": format_rp(d["jumlah_uang"]),
                        "Keterangan": d["keterangan"],
                        "Nonce": b.get("nonce", 0),
                        "Current Hash (SHA-256)": b["current_hash"]
                    })
                st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    # ==========================================
    # MENU 2: TRANSACTIONS (INPUT & BACKUP)
    # ==========================================
    elif menu_aktif == "Transactions":
        st.markdown('<h1 class="serif-h1">Transactions & Ledger Backup</h1>', unsafe_allow_html=True)
        render_form_transaksi("trx_page")

        with st.container(border=True):
            st.markdown('<div class="serif-h2">Ekspor & Pulihkan Ledger</div>', unsafe_allow_html=True)
            st.caption("Unduh data rantai blok ke file JSON/CSV atau muat kembali file ledger yang pernah disimpan.")

            csv_rows = []
            for b in st.session_state.blockchain[1:]:
                d = b["data"]
                csv_rows.append({
                    "Block_Index": b["index"],
                    "Timestamp": b["timestamp"],
                    "ID_Transaksi": d["id_transaksi"],
                    "Nama_Pengguna": d["nama_pengguna"],
                    "Jenis_Transaksi": d["jenis_transaksi"],
                    "Jumlah_Uang": d["jumlah_uang"],
                    "Tanggal_Transaksi": d["tanggal_transaksi"],
                    "Keterangan": d["keterangan"],
                    "Nonce": b.get("nonce", 0),
                    "Previous_Hash": b["previous_hash"],
                    "Current_Hash": b["current_hash"]
                })
            df_csv = pd.DataFrame(csv_rows)

            dl1, dl2 = st.columns(2)
            with dl1:
                st.download_button(
                    "Unduh Ledger (.JSON)",
                    data=json.dumps(st.session_state.blockchain, indent=2, ensure_ascii=False),
                    file_name="kaschain_ledger_gibran.json",
                    mime="application/json",
                    use_container_width=True
                )
            with dl2:
                st.download_button(
                    "Unduh Laporan (.CSV)",
                    data=df_csv.to_csv(index=False).encode("utf-8"),
                    file_name="laporan_kaschain_gibran.csv",
                    mime="text/csv",
                    use_container_width=True
                )

            file_up = st.file_uploader("Impor File Ledger (.JSON)", type=["json"])
            if file_up is not None and st.button("Muat Data JSON ke Rantai"):
                try:
                    loaded = json.load(file_up)
                    if isinstance(loaded, list) and len(loaded) > 0 and "current_hash" in loaded[0]:
                        st.session_state.blockchain = loaded
                        st.rerun()
                    else:
                        st.error("Struktur file JSON tidak valid.")
                except Exception as e:
                    st.error(f"Gagal memproses file: {e}")

    # ==========================================
    # MENU 3: BLOCKCHAIN EXPLORER
    # ==========================================
    elif menu_aktif == "Blockchain Explorer":
        st.markdown('<h1 class="serif-h1">Blockchain Explorer</h1>', unsafe_allow_html=True)
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            q_exp = st.text_input("Pencarian Blok", placeholder="Ketik ID Transaksi, Nama, Keterangan, atau Hash...")
        with c2:
            f_tipe = st.selectbox("Filter Jenis", ["Semua Blok", "Uang Masuk", "Uang Keluar"])
        with c3:
            urutan = st.selectbox("Urutan", ["Terlama ke Terbaru", "Terbaru ke Terlama"])

        hasil = []
        for b in st.session_state.blockchain:
            if f_tipe != "Semua Blok":
                if b["index"] == 0 or b["data"].get("jenis_transaksi") != f_tipe:
                    continue
            if q_exp.strip() and q_exp.strip().lower() not in json.dumps(b).lower():
                continue
            hasil.append(b)

        if urutan == "Terbaru ke Terlama":
            hasil = list(reversed(hasil))

        render_kartu_blok(hasil)

    # ==========================================
    # MENU 4: LAB KEAMANAN (TAMPER SIMULATION)
    # ==========================================
    elif menu_aktif == "Lab Keamanan":
        st.markdown('<h1 class="serif-h1">Lab Uji Integritas SHA-256</h1>', unsafe_allow_html=True)
        st.write("Simulasikan perubahan data secara paksa pada salah satu blok untuk membuktikan sifat tamper-evident dan efek avalanche pada algoritma SHA-256.")

        if len(st.session_state.blockchain) <= 1:
            st.info("Tambahkan minimal satu blok transaksi terlebih dahulu.")
        else:
            with st.container(border=True):
                target = st.selectbox(
                    "Pilih Blok Target",
                    options=[b["index"] for b in st.session_state.blockchain[1:]],
                    format_func=lambda i: f"BLOCK #{i} — {st.session_state.blockchain[i]['data']['id_transaksi']} ({st.session_state.blockchain[i]['data']['nama_pengguna']})"
                )
                blok_target = st.session_state.blockchain[target]
                nominal_ubah = st.number_input("Ubah Nominal Transaksi Menjadi (Rp)", min_value=0, value=int(blok_target["data"]["jumlah_uang"]), step=1000)

                data_sim = dict(blok_target["data"])
                data_sim["jumlah_uang"] = int(nominal_ubah)
                hash_sim = hitung_sha256(
                    blok_target["index"],
                    blok_target["timestamp"],
                    data_sim,
                    blok_target["previous_hash"],
                    blok_target.get("nonce", 0)
                )

                col_a, col_b = st.columns(2)
                with col_a:
                    st.caption("Current Hash Asli di Blok")
                    st.code(blok_target["current_hash"], language="text")
                with col_b:
                    st.caption("Hash Baru Jika Data Dimodifikasi")
                    st.code(hash_sim, language="text")

                if st.button("Terapkan Perubahan Data Paksa", type="primary"):
                    st.session_state.blockchain[target]["data"]["jumlah_uang"] = int(nominal_ubah)
                    st.rerun()

    # ==========================================
    # MENU 5: ARSITEKTUR SISTEM
    # ==========================================
    elif menu_aktif == "Arsitektur Sistem":
        st.markdown('<h1 class="serif-h1">Arsitektur & Alur Sistem</h1>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown("**1. Autentikasi Pengguna & Kontrol Logika Bisnis**")
            st.write("Pengguna harus melakukan autentikasi (password terenkripsi SHA-256) sebelum mengakses dashboard dan mencatat blok baru, disertai validasi kecukupan saldo kas bersih pada setiap transaksi Uang Keluar.")

            st.markdown("**2. Serialisasi JSON Terurut**")
            st.write("Atribut blok (index, timestamp, data, previous_hash, dan nonce) dikonversi menjadi string JSON menggunakan `json.dumps(..., sort_keys=True)` sebelum masuk ke fungsi hash.")

            st.markdown("**3. Proof-of-Work & Hashing SHA-256**")
            st.write("Library `hashlib.sha256()` menghitung sidik jari digital 64 karakter heksadesimal dengan mencari nilai `nonce` hingga hash diawali karakter `00`.")

            st.markdown("**4. Keterkaitan Kriptografis Antarblok**")
            st.write("Setiap blok baru mereferensikan `current_hash` blok sebelumnya ke dalam `previous_hash`, sehingga setiap modifikasi pada blok lama langsung memutus validitas seluruh rantai setelahnya.")

        st.write("")
        st.markdown('<div class="serif-h2">Struktur JSON Blok Terakhir</div>', unsafe_allow_html=True)
        st.json(st.session_state.blockchain[-1])
