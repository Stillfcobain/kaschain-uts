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
    page_title="KasChain — Blockchain Financial Dashboard",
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
            "password_hash": hash_password("247006"),
            "recovery_pin": "247006"
        },
        "demo": {
            "nama": "Operator Demo",
            "role": "Bendahara Kas",
            "password_hash": hash_password("demo123"),
            "recovery_pin": "1234"
        }
    }

if "current_user" not in st.session_state:
    st.session_state.current_user = None

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"

if "show_input_panel" not in st.session_state:
    st.session_state.show_input_panel = False


# ==========================================
# KALKULASI DATA UTAMA
# ==========================================
total_masuk, total_keluar, saldo_akhir = hitung_ringkasan_kas(st.session_state.blockchain)
is_valid, status_msg, corrupt_indices = cek_integritas_rantai(st.session_state.blockchain)


# ==========================================
# GLOBAL BASE CSS
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #111827;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: transparent;
}
</style>
""", unsafe_allow_html=True)


# ==============================================================================
# TAMPILAN 1: HALAMAN LOGIN SPLIT-SCREEN (DENGAN LUPA SANDI & USERNAME)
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
    padding-top: 2rem;
    padding-bottom: 2.5rem;
    max-width: 1080px;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border-radius: 26px !important;
    border: 1px solid #E4E4E7 !important;
    padding: 1.35rem !important;
    box-shadow: 0 24px 48px -12px rgba(15, 23, 42, 0.08) !important;
}
div.stButton > button {
    border-radius: 10px !important;
    font-size: 0.82rem !important;
    font-weight: 600 !important;
    padding: 0.45rem 0.9rem !important;
    border: 1px solid #E4E4E7 !important;
    background-color: #FFFFFF !important;
    color: #18181B !important;
}
div.stButton > button:hover {
    background-color: #F4F4F5 !important;
}
div.stButton > button[kind="primary"] {
    background: linear-gradient(180deg, #3F3F46 0%, #18181B 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid #18181B !important;
}
.login-brand-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.65rem;
    padding: 0 0.2rem;
}
.login-pill-id {
    font-size: 0.72rem;
    font-weight: 600;
    color: #52525B;
    background-color: #F4F4F5;
    border: 1px solid #E4E4E7;
    padding: 0.24rem 0.68rem;
    border-radius: 999px;
}
.auth-logo-wrap {
    display: flex;
    justify-content: center;
    margin-top: 0.35rem;
    margin-bottom: 0.8rem;
}
.auth-logo-badge {
    width: 46px;
    height: 46px;
    background: linear-gradient(180deg, #3F3F46 0%, #18181B 100%);
    border-radius: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 8px 16px rgba(24, 24, 27, 0.18);
}
.auth-heading {
    text-align: center;
    font-size: 1.42rem;
    font-weight: 700;
    color: #18181B;
    letter-spacing: -0.02em;
    margin-bottom: 0.2rem;
}
.auth-subtext {
    text-align: center;
    font-size: 0.82rem;
    color: #71717A;
    margin-bottom: 1.1rem;
}
.or-divider {
    display: flex;
    align-items: center;
    text-align: center;
    color: #A1A1AA;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    margin: 0.85rem 0;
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
    min-height: 530px;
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

            # ------------------------------------------
            # MODE 1: SIGN IN (LOGIN)
            # ------------------------------------------
            if st.session_state.auth_mode == "login":
                st.markdown('<div class="auth-heading">Sign in to your account</div>', unsafe_allow_html=True)
                st.markdown('<div class="auth-subtext">Enter your details to login to KasChain Dashboard</div>', unsafe_allow_html=True)

                with st.form("login_screen_form"):
                    in_user = st.text_input("Username", placeholder="gibran atau demo")
                    in_pass = st.text_input("Password", type="password", placeholder="••••••••")
                    st.checkbox("Keep me logged in", value=True)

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
                            st.error("Username atau password salah. Klik 'Forgot password?' jika lupa.")

                # Baris Tombol Lupa Sandi / Username
                fp_c1, fp_c2 = st.columns([1.2, 1])
                with fp_c1:
                    st.caption("Default: `gibran` / `247006`")
                with fp_c2:
                    if st.button("Forgot password?", use_container_width=True, key="btn_forgot_pw"):
                        st.session_state.auth_mode = "reset"
                        st.rerun()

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

            # ------------------------------------------
            # MODE 2: SIGN UP (DAFTAR AKUN BARU + PIN PEMULIHAN)
            # ------------------------------------------
            elif st.session_state.auth_mode == "register":
                st.markdown('<div class="auth-heading">Create your account</div>', unsafe_allow_html=True)
                st.markdown('<div class="auth-subtext">Register a new Bendahara account with Recovery PIN</div>', unsafe_allow_html=True)

                with st.form("signup_screen_form"):
                    reg_nama = st.text_input("Full Name", placeholder="Andi Pratama")
                    r_col1, r_col2 = st.columns(2)
                    with r_col1:
                        reg_user = st.text_input("Username", placeholder="andi01")
                    with r_col2:
                        reg_pin = st.text_input("Recovery PIN (Lupa Sandi)", placeholder="Contoh: 1234", max_chars=12)
                    reg_pass = st.text_input("Password", type="password", placeholder="Min. 4 characters")

                    if st.form_submit_button("Sign up & Enter Dashboard", type="primary", use_container_width=True):
                        u_clean = reg_user.strip().lower()
                        n_clean = reg_nama.strip()
                        pin_clean = reg_pin.strip()
                        if not n_clean or not u_clean or " " in u_clean:
                            st.error("Nama lengkap dan username (tanpa spasi) wajib diisi.")
                        elif u_clean in st.session_state.users_db:
                            st.error("Username sudah terdaftar.")
                        elif len(pin_clean) < 4:
                            st.error("Recovery PIN minimal 4 karakter untuk keamanan reset sandi.")
                        elif len(reg_pass) < 4:
                            st.error("Password minimal 4 karakter.")
                        else:
                            st.session_state.users_db[u_clean] = {
                                "nama": n_clean,
                                "role": "Bendahara",
                                "password_hash": hash_password(reg_pass),
                                "recovery_pin": pin_clean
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

            # ------------------------------------------
            # MODE 3: LUPA SANDI & LUPA USERNAME
            # ------------------------------------------
            else:
                st.markdown('<div class="auth-heading">Account Recovery</div>', unsafe_allow_html=True)
                st.markdown('<div class="auth-subtext">Reset kata sandi atau cek username yang terdaftar</div>', unsafe_allow_html=True)

                tab_reset_pw, tab_find_user = st.tabs(["Reset Kata Sandi", "Cari Username"])

                with tab_reset_pw:
                    with st.form("reset_password_form"):
                        rec_id = st.text_input("Username atau Nama Lengkap", placeholder="gibran atau Gibran Ahmad")
                        rec_pin = st.text_input("Recovery PIN", type="password", placeholder="PIN pemulihan akun")
                        new_pw = st.text_input("Password Baru", type="password", placeholder="Min. 4 karakter")

                        if st.form_submit_button("Simpan Password Baru & Masuk", type="primary", use_container_width=True):
                            query_id = rec_id.strip().lower()
                            matched_uname = None

                            if query_id in st.session_state.users_db:
                                matched_uname = query_id
                            else:
                                for uname_k, udata in st.session_state.users_db.items():
                                    if udata["nama"].strip().lower() == query_id:
                                        matched_uname = uname_k
                                        break

                            if matched_uname is None:
                                st.error("Akun tidak ditemukan. Cek kembali username atau nama lengkap.")
                            elif st.session_state.users_db[matched_uname].get("recovery_pin") != rec_pin.strip():
                                st.error("Recovery PIN salah. (PIN bawaan gibran: 247006 | demo: 1234)")
                            elif len(new_pw) < 4:
                                st.error("Password baru minimal 4 karakter.")
                            else:
                                st.session_state.users_db[matched_uname]["password_hash"] = hash_password(new_pw)
                                akun_pulih = st.session_state.users_db[matched_uname]
                                st.session_state.current_user = {
                                    "username": matched_uname,
                                    "nama": akun_pulih["nama"],
                                    "role": akun_pulih["role"]
                                }
                                st.session_state.auth_mode = "login"
                                st.rerun()

                    st.caption("PIN bawaan demo: `247006` (untuk `gibran`) atau `1234` (untuk `demo`).")

                with tab_find_user:
                    with st.form("find_username_form"):
                        cari_nama = st.text_input("Masukkan Nama Lengkap", placeholder="Contoh: Gibran Ahmad")
                        if st.form_submit_button("Cek Username Terdaftar", use_container_width=True):
                            q_nama = cari_nama.strip().lower()
                            ketemu = [
                                (u_k, u_v)
                                for u_k, u_v in st.session_state.users_db.items()
                                if q_nama and q_nama in u_v["nama"].lower()
                            ]
                            if ketemu:
                                for u_k, u_v in ketemu:
                                    st.success(f"Ditemukan: **{u_v['nama']}** — Username: `{u_k}` ({u_v['role']})")
                            else:
                                st.error("Nama tersebut belum terdaftar di sistem.")

                st.write("")
                if st.button("← Back to Sign in", use_container_width=True, key="btn_back_login"):
                    st.session_state.auth_mode = "login"
                    st.rerun()

        # SISI KANAN: DARK SHOWCASE CARD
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
# TAMPILAN 2: DASHBOARD FINORA STYLE (FOREST GREEN & CLEAN SAGE-WHITE)
# ==============================================================================
else:
    user_aktif = st.session_state.current_user
    nama_depan = user_aktif["nama"].split()[0]

    st.markdown("""
<style>
.stApp {
    background-color: #F4F6F5;
}
.block-container {
    padding-top: 1.25rem;
    padding-bottom: 3rem;
    padding-left: 2rem;
    padding-right: 2rem;
    max-width: 1420px;
}

section[data-testid="stSidebar"] {
    background-color: #F8F9F8;
    border-right: 1px solid #E5E8E6;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 1.25rem;
    padding-left: 1rem;
    padding-right: 1rem;
}

.finora-brand {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.25rem 0.35rem 0.9rem 0.35rem;
}
.finora-brand-left {
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.finora-logo-circle {
    width: 30px;
    height: 30px;
    border-radius: 50%;
    background-color: #144530;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.95rem;
}
.finora-brand-text {
    font-size: 1.18rem;
    font-weight: 800;
    color: #111827;
    letter-spacing: -0.02em;
}
.workspace-pill {
    background-color: #FFFFFF;
    border: 1px solid #E2E6E4;
    border-radius: 12px;
    padding: 0.55rem 0.75rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.95rem;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02);
}
.ws-left {
    display: flex;
    align-items: center;
    gap: 0.55rem;
}
.ws-badge {
    width: 22px;
    height: 22px;
    border-radius: 6px;
    background-color: #111827;
    color: #FFFFFF;
    font-size: 0.72rem;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
}
.ws-name {
    font-size: 0.8rem;
    font-weight: 700;
    color: #111827;
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label {
    padding: 0.48rem 0.75rem;
    border-radius: 10px;
    margin-bottom: 0.15rem;
    font-size: 0.84rem;
    font-weight: 500;
    transition: all 0.15s ease;
}
div[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    background-color: #ECEFED;
}

.sb-section-lbl {
    font-size: 0.68rem;
    font-weight: 700;
    color: #9CA3AF;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    padding: 0.75rem 0.5rem 0.35rem 0.5rem;
}
.sb-acc-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.35rem 0.55rem;
    font-size: 0.78rem;
    color: #374151;
}
.sb-acc-dot-blue {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 2px;
    background-color: #1D4ED8;
    margin-right: 7px;
}
.sb-acc-dot-green {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 2px;
    background-color: #15803D;
    margin-right: 7px;
}

.sb-pro-card {
    background: linear-gradient(155deg, #164A34 0%, #0C2B1E 100%);
    border-radius: 14px;
    padding: 0.95rem 1rem;
    color: #FFFFFF;
    margin-top: 0.85rem;
    box-shadow: 0 8px 18px rgba(12, 43, 30, 0.18);
}
.sb-pro-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.25rem;
}
.sb-pro-title {
    font-size: 0.84rem;
    font-weight: 700;
}
.sb-pro-tag {
    background-color: rgba(255, 255, 255, 0.16);
    border: 1px solid rgba(255, 255, 255, 0.25);
    font-size: 0.64rem;
    font-weight: 700;
    padding: 0.12rem 0.45rem;
    border-radius: 6px;
    letter-spacing: 0.04em;
}
.sb-pro-sub {
    font-size: 0.72rem;
    color: #A7F3D0;
    margin-bottom: 0.65rem;
}
.sb-pro-meta {
    display: flex;
    justify-content: space-between;
    font-size: 0.7rem;
    color: #D1FAE5;
    margin-bottom: 0.3rem;
}
.sb-pro-bar-bg {
    width: 100%;
    height: 5px;
    background-color: rgba(255, 255, 255, 0.18);
    border-radius: 999px;
    overflow: hidden;
}
.sb-pro-bar-fill {
    width: 100%;
    height: 100%;
    background-color: #4ADE80;
    border-radius: 999px;
}

div.stButton > button {
    border-radius: 10px !important;
    font-size: 0.81rem !important;
    font-weight: 600 !important;
    padding: 0.44rem 0.88rem !important;
    border: 1px solid #E2E6E4 !important;
    background-color: #FFFFFF !important;
    color: #111827 !important;
    box-shadow: 0 1px 2px rgba(0, 0, 0, 0.02) !important;
    transition: all 0.15s ease !important;
}
div.stButton > button:hover {
    background-color: #F3F5F4 !important;
    border-color: #CBD5E1 !important;
}
div.stButton > button[kind="primary"] {
    background-color: #144530 !important;
    color: #FFFFFF !important;
    border: 1px solid #144530 !important;
}
div.stButton > button[kind="primary"]:hover {
    background-color: #0E3323 !important;
}
div.stDownloadButton > button {
    border-radius: 10px !important;
    font-size: 0.81rem !important;
    font-weight: 600 !important;
    padding: 0.44rem 0.88rem !important;
    border: 1px solid #E2E6E4 !important;
    background-color: #FFFFFF !important;
    color: #111827 !important;
}

.finora-crumb {
    font-size: 0.76rem;
    color: #6B7280;
    margin-bottom: 0.2rem;
}
.finora-crumb strong {
    color: #111827;
}
.finora-welcome {
    font-size: 1.78rem;
    font-weight: 700;
    color: #111827;
    letter-spacing: -0.025em;
    margin: 0;
    line-height: 1.2;
}
.finora-substatus {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.78rem;
    color: #6B7280;
    margin-top: 0.3rem;
}
.dot-live-green {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background-color: #16A34A;
    display: inline-block;
}
.dot-live-red {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background-color: #DC2626;
    display: inline-block;
}

.kpi-grid-4 {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-top: 1rem;
    margin-bottom: 1.15rem;
}
@media (max-width: 1024px) {
    .kpi-grid-4 {
        grid-template-columns: repeat(2, 1fr);
    }
}
@media (max-width: 640px) {
    .kpi-grid-4 {
        grid-template-columns: 1fr;
    }
}
.f-kpi-dark {
    background: linear-gradient(135deg, #0D2219 0%, #173D2D 100%);
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    color: #FFFFFF;
    box-shadow: 0 10px 24px -8px rgba(13, 34, 25, 0.35);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.f-kpi-light {
    background-color: #FFFFFF;
    border: 1px solid #E5E8E6;
    border-radius: 16px;
    padding: 1.15rem 1.25rem;
    color: #111827;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.f-kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.7rem;
}
.f-kpi-label-wrap {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    font-size: 0.82rem;
    font-weight: 600;
}
.f-kpi-icon-dark {
    width: 22px;
    height: 22px;
    border-radius: 6px;
    background-color: rgba(255,255,255,0.12);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.72rem;
}
.f-kpi-icon-light {
    width: 22px;
    height: 22px;
    border-radius: 6px;
    background-color: #F3F5F4;
    border: 1px solid #E5E8E6;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 0.72rem;
    color: #144530;
}
.f-kpi-arrow {
    font-size: 0.8rem;
    opacity: 0.6;
}
.f-kpi-body {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    gap: 0.5rem;
}
.f-kpi-val {
    font-size: 1.48rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    line-height: 1.15;
    margin-bottom: 0.35rem;
}
.f-kpi-trend-up {
    font-size: 0.72rem;
    font-weight: 600;
    color: #4ADE80;
}
.f-kpi-trend-green {
    font-size: 0.72rem;
    font-weight: 600;
    color: #16A34A;
}
.f-kpi-trend-red {
    font-size: 0.72rem;
    font-weight: 600;
    color: #DC2626;
}

.finora-card {
    background-color: #FFFFFF;
    border: 1px solid #E5E8E6;
    border-radius: 16px;
    padding: 1.25rem 1.35rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
    height: 100%;
}
.fc-head-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.5rem;
}
.fc-card-title {
    font-size: 0.92rem;
    font-weight: 700;
    color: #111827;
}
.fc-pill-green {
    background-color: #ECFDF5;
    border: 1px solid #A7F3D0;
    color: #144530;
    font-size: 0.7rem;
    font-weight: 700;
    padding: 0.2rem 0.6rem;
    border-radius: 8px;
}
.fc-big-num {
    font-size: 1.7rem;
    font-weight: 800;
    color: #111827;
    letter-spacing: -0.025em;
}

.prog-item {
    margin-bottom: 0.85rem;
}
.prog-top {
    display: flex;
    justify-content: space-between;
    font-size: 0.8rem;
    font-weight: 600;
    color: #374151;
    margin-bottom: 0.3rem;
}
.prog-track {
    width: 100%;
    height: 7px;
    background-color: #F3F4F6;
    border-radius: 999px;
    overflow: hidden;
}
.prog-fill-dark {
    height: 100%;
    background-color: #144530;
    border-radius: 999px;
}
.prog-fill-mid {
    height: 100%;
    background-color: #4B5563;
    border-radius: 999px;
}
.prog-fill-light {
    height: 100%;
    background-color: #9CA3AF;
    border-radius: 999px;
}

.mini-blk-featured {
    background: linear-gradient(135deg, #144530 0%, #0E3323 100%);
    color: #FFFFFF;
    border-radius: 12px;
    padding: 0.75rem 0.9rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.65rem;
}
.mini-blk-row {
    background-color: #F9FAFB;
    border: 1px solid #F1F5F9;
    border-radius: 12px;
    padding: 0.7rem 0.9rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.55rem;
}
.date-sq-dark {
    background-color: rgba(255,255,255,0.14);
    border-radius: 8px;
    padding: 0.3rem 0.5rem;
    text-align: center;
    font-size: 0.68rem;
    font-weight: 700;
    line-height: 1.15;
    min-width: 42px;
}
.date-sq-light {
    background-color: #FFFFFF;
    border: 1px solid #E5E7EB;
    border-radius: 8px;
    padding: 0.3rem 0.5rem;
    text-align: center;
    font-size: 0.68rem;
    font-weight: 700;
    color: #111827;
    line-height: 1.15;
    min-width: 42px;
}
.verify-chip {
    background-color: #FFFFFF;
    color: #144530;
    font-size: 0.68rem;
    font-weight: 700;
    padding: 0.18rem 0.55rem;
    border-radius: 6px;
}

.ledger-card {
    background-color: #FFFFFF;
    border: 1px solid #E5E8E6;
    border-radius: 16px;
    padding: 1.2rem 1.35rem;
    margin-bottom: 0.75rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
}
.ledger-card.corrupt {
    border: 1.5px solid #DC2626;
    background-color: #FEF2F2;
}
.lc-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.85rem;
    flex-wrap: wrap;
    gap: 0.5rem;
}
.lc-left {
    display: flex;
    align-items: center;
    gap: 0.6rem;
}
.lc-badge-idx {
    background-color: #144530;
    color: #FFFFFF;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    padding: 0.25rem 0.6rem;
    border-radius: 7px;
}
.lc-title {
    font-size: 0.94rem;
    font-weight: 700;
    color: #111827;
}
.lc-sub {
    font-size: 0.76rem;
    color: #6B7280;
    font-family: 'JetBrains Mono', monospace;
}
.pill-in {
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    background-color: #ECFDF5;
    color: #15803D;
    border: 1px solid #BBF7D0;
}
.pill-out {
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    background-color: #FEF2F2;
    color: #DC2626;
    border: 1px solid #FECACA;
}
.pill-neutral {
    font-size: 0.72rem;
    font-weight: 600;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    background-color: #F3F4F6;
    color: #374151;
}
.lc-grid {
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    flex-wrap: wrap;
    gap: 1rem;
    margin-bottom: 0.9rem;
}
.lc-amount {
    font-size: 1.4rem;
    font-weight: 800;
    color: #111827;
    letter-spacing: -0.02em;
}
.lc-meta {
    display: flex;
    gap: 1.4rem;
    flex-wrap: wrap;
    font-size: 0.8rem;
}
.lc-meta div span {
    display: block;
    font-size: 0.69rem;
    color: #9CA3AF;
    margin-bottom: 0.1rem;
}
.lc-meta div strong {
    color: #111827;
    font-weight: 600;
}
.hash-box-finora {
    background-color: #F8F9F8;
    border: 1px solid #E5E8E6;
    border-radius: 10px;
    padding: 0.65rem 0.85rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #374151;
    line-height: 1.55;
}
.hash-box-finora div {
    word-break: break-all;
}
.hash-lbl {
    color: #144530;
    font-weight: 700;
}
.preview-box {
    background-color: #F8F9F8;
    border: 1px dashed #144530;
    border-radius: 10px;
    padding: 0.75rem 0.9rem;
    margin-top: 0.5rem;
}
.preview-label {
    font-size: 0.7rem;
    font-weight: 700;
    color: #144530;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.25rem;
}
.preview-hash {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: #111827;
    word-break: break-all;
}
</style>
""", unsafe_allow_html=True)

    with st.sidebar:
        st.markdown("""
<div class="finora-brand">
<div class="finora-brand-left">
<div class="finora-logo-circle">K</div>
<span class="finora-brand-text">KasChain</span>
</div>
<span style="color:#9CA3AF; font-size:0.85rem;">◫</span>
</div>
<div class="workspace-pill">
<div class="ws-left">
<span class="ws-badge">U</span>
<span class="ws-name">FTKI UNAS • R.03</span>
</div>
<span style="color:#6B7280; font-size:0.75rem;">⌄</span>
</div>
""", unsafe_allow_html=True)

        trx_count = len(st.session_state.blockchain) - 1
        menu_aktif = st.radio(
            "Menu Utama",
            [
                "Overview",
                f"Transactions ({trx_count})",
                "Blockchain Explorer",
                "Lab Keamanan",
                "Arsitektur Sistem"
            ],
            label_visibility="collapsed"
        )

        st.markdown("""
<div class="sb-section-lbl">Accounts & Nodes</div>
<div class="sb-acc-row"><span><i class="sb-acc-dot-blue"></i>Kas Utama</span><span style="color:#9CA3AF; font-family:monospace;">••022</span></div>
<div class="sb-acc-row"><span><i class="sb-acc-dot-green"></i>SHA-256 Node</span><span style="color:#9CA3AF; font-family:monospace;">••256</span></div>
<div class="sb-pro-card">
<div class="sb-pro-top">
<span class="sb-pro-title">Gibran Ahmad</span>
<span class="sb-pro-tag">UTS</span>
</div>
<div class="sb-pro-sub">NIM: 247006517022 • SIF255426</div>
<div class="sb-pro-meta">
<span>Dosen: Agus Iskandar</span>
<span>Active</span>
</div>
<div class="sb-pro-bar-bg">
<div class="sb-pro-bar-fill"></div>
</div>
</div>
""", unsafe_allow_html=True)

        st.write("")
        if st.button("Sign out", use_container_width=True, key="sb_signout_finora"):
            st.session_state.current_user = None
            st.session_state.show_input_panel = False
            st.rerun()

    def render_form_transaksi(key_prefix: str = "main"):
        with st.container(border=True):
            st.markdown("### Catat Transaksi Baru ke Blockchain")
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

    def render_kartu_blok(daftar_blok: list):
        for blok in daftar_blok:
            idx = blok["index"]
            rusak = idx in corrupt_indices
            nonce_val = blok.get("nonce", 0)
            card_cls = "ledger-card corrupt" if rusak else "ledger-card"

            if idx == 0:
                title_txt = "Genesis Block"
                sub_txt = "Initial Chain Anchor"
                badges = f'<span class="pill-neutral">Nonce {nonce_val}</span> <span class="pill-in">Genesis</span>'
                grid_html = f"""
<div class="lc-grid">
<div class="lc-amount">Rp0</div>
<div class="lc-meta">
<div><span>Deskripsi Sistem</span><strong>{html.escape(blok['data']['info'])}</strong></div>
<div><span>Timestamp</span><strong>{html.escape(blok['timestamp'])}</strong></div>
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

                title_txt = f"Transaksi {id_t}"
                sub_txt = f"Dicatat oleh {nama_t}"
                if rusak:
                    pill_st = '<span class="pill-out">Hash Tidak Valid</span>'
                elif jenis_t == "Uang Masuk":
                    pill_st = '<span class="pill-in">▲ Uang Masuk</span>'
                else:
                    pill_st = '<span class="pill-out">▼ Uang Keluar</span>'

                badges = f'<span class="pill-neutral">Nonce {nonce_val}</span> {pill_st}'
                grid_html = f"""
<div class="lc-grid">
<div class="lc-amount">{jml_t}</div>
<div class="lc-meta">
<div><span>Nama Pengguna</span><strong>{nama_t}</strong></div>
<div><span>Tanggal Transaksi</span><strong>{tgl_t}</strong></div>
<div><span>Keterangan</span><strong>{ket_t}</strong></div>
<div><span>Timestamp Blok</span><strong>{html.escape(blok['timestamp'])}</strong></div>
</div>
</div>
"""

            st.markdown(f"""
<div class="{card_cls}">
<div class="lc-head">
<div class="lc-left">
<span class="lc-badge-idx">BLOCK #{idx}</span>
<div>
<div class="lc-title">{title_txt}</div>
<div class="lc-sub">{sub_txt}</div>
</div>
</div>
<div>{badges}</div>
</div>
{grid_html}
<div class="hash-box-finora">
<div><span class="hash-lbl">Previous Hash :</span> {blok['previous_hash']}</div>
<div><span class="hash-lbl">Current Hash  :</span> {blok['current_hash']}</div>
</div>
</div>
""", unsafe_allow_html=True)

    # ==========================================
    # HALAMAN 1: OVERVIEW (FINORA DASHBOARD)
    # ==========================================
    if menu_aktif == "Overview":
        top_left, top_right = st.columns([1.4, 1.35])
        with top_left:
            dot_cls = "dot-live-green" if is_valid else "dot-live-red"
            st.markdown(f"""
<div class="finora-crumb">Dashboard  /  <strong>Overview</strong></div>
<h1 class="finora-welcome">Welcome back, {html.escape(nama_depan)}</h1>
<div class="finora-substatus">
<span class="{dot_cls}"></span>
<span>Financial Overview • {html.escape(status_msg)}</span>
</div>
""", unsafe_allow_html=True)

        with top_right:
            st.write("")
            act1, act2, act3, act4 = st.columns([1.05, 0.85, 0.95, 1.3])
            with act1:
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
            with act2:
                if st.button("Reset", use_container_width=True):
                    st.session_state.blockchain = [buat_genesis_block()]
                    st.rerun()
            with act3:
                st.download_button(
                    label="Ekspor .JSON",
                    data=json.dumps(st.session_state.blockchain, indent=2, ensure_ascii=False),
                    file_name="kaschain_ledger_gibran.json",
                    mime="application/json",
                    use_container_width=True
                )
            with act4:
                btn_lbl = "Close Form" if st.session_state.show_input_panel else "Add Transaction +"
                if st.button(btn_lbl, type="primary", use_container_width=True):
                    st.session_state.show_input_panel = not st.session_state.show_input_panel
                    st.rerun()

        if st.session_state.show_input_panel:
            st.write("")
            render_form_transaksi("overview_drawer")

        dot_svg_dark = """
<svg width="64" height="34" viewBox="0 0 64 34" fill="none">
<circle cx="6" cy="28" r="2.2" fill="#4ADE80"/><circle cx="6" cy="21" r="2.2" fill="#4ADE80"/><circle cx="6" cy="14" r="2.2" fill="#22543D"/>
<circle cx="15" cy="28" r="2.2" fill="#4ADE80"/><circle cx="15" cy="21" r="2.2" fill="#4ADE80"/><circle cx="15" cy="14" r="2.2" fill="#4ADE80"/><circle cx="15" cy="7" r="2.2" fill="#22543D"/>
<circle cx="24" cy="28" r="2.2" fill="#4ADE80"/><circle cx="24" cy="21" r="2.2" fill="#4ADE80"/><circle cx="24" cy="14" r="2.2" fill="#22543D"/>
<circle cx="33" cy="28" r="2.2" fill="#4ADE80"/><circle cx="33" cy="21" r="2.2" fill="#4ADE80"/><circle cx="33" cy="14" r="2.2" fill="#4ADE80"/><circle cx="33" cy="7" r="2.2" fill="#4ADE80"/>
<circle cx="42" cy="28" r="2.2" fill="#4ADE80"/><circle cx="42" cy="21" r="2.2" fill="#4ADE80"/><circle cx="42" cy="14" r="2.2" fill="#4ADE80"/>
<circle cx="51" cy="28" r="2.2" fill="#4ADE80"/><circle cx="51" cy="21" r="2.2" fill="#4ADE80"/><circle cx="51" cy="14" r="2.2" fill="#4ADE80"/><circle cx="51" cy="7" r="2.2" fill="#4ADE80"/>
</svg>
"""
        dot_svg_green = """
<svg width="64" height="34" viewBox="0 0 64 34" fill="none">
<circle cx="6" cy="28" r="2.2" fill="#144530"/><circle cx="6" cy="21" r="2.2" fill="#D1D5DB"/>
<circle cx="15" cy="28" r="2.2" fill="#144530"/><circle cx="15" cy="21" r="2.2" fill="#144530"/><circle cx="15" cy="14" r="2.2" fill="#D1D5DB"/>
<circle cx="24" cy="28" r="2.2" fill="#144530"/><circle cx="24" cy="21" r="2.2" fill="#144530"/><circle cx="24" cy="14" r="2.2" fill="#144530"/>
<circle cx="33" cy="28" r="2.2" fill="#144530"/><circle cx="33" cy="21" r="2.2" fill="#144530"/><circle cx="33" cy="14" r="2.2" fill="#D1D5DB"/>
<circle cx="42" cy="28" r="2.2" fill="#144530"/><circle cx="42" cy="21" r="2.2" fill="#144530"/><circle cx="42" cy="14" r="2.2" fill="#144530"/><circle cx="42" cy="7" r="2.2" fill="#144530"/>
<circle cx="51" cy="28" r="2.2" fill="#144530"/><circle cx="51" cy="21" r="2.2" fill="#144530"/><circle cx="51" cy="14" r="2.2" fill="#144530"/><circle cx="51" cy="7" r="2.2" fill="#144530"/>
</svg>
"""
        dot_svg_red = """
<svg width="64" height="34" viewBox="0 0 64 34" fill="none">
<circle cx="6" cy="28" r="2.2" fill="#374151"/><circle cx="6" cy="21" r="2.2" fill="#374151"/><circle cx="6" cy="14" r="2.2" fill="#374151"/>
<circle cx="15" cy="28" r="2.2" fill="#374151"/><circle cx="15" cy="21" r="2.2" fill="#374151"/><circle cx="15" cy="14" r="2.2" fill="#E5E7EB"/>
<circle cx="24" cy="28" r="2.2" fill="#374151"/><circle cx="24" cy="21" r="2.2" fill="#374151"/><circle cx="24" cy="14" r="2.2" fill="#374151"/>
<circle cx="33" cy="28" r="2.2" fill="#374151"/><circle cx="33" cy="21" r="2.2" fill="#E5E7EB"/>
<circle cx="42" cy="28" r="2.2" fill="#374151"/><circle cx="42" cy="21" r="2.2" fill="#374151"/>
<circle cx="51" cy="28" r="2.2" fill="#DC2626"/><circle cx="51" cy="21" r="2.2" fill="#E5E7EB"/>
</svg>
"""

        st.markdown(f"""
<div class="kpi-grid-4">
<div class="f-kpi-dark">
<div class="f-kpi-top">
<span class="f-kpi-label-wrap"><span class="f-kpi-icon-dark">▣</span> Total Balance</span>
<span class="f-kpi-arrow">↗</span>
</div>
<div class="f-kpi-body">
<div>
<div class="f-kpi-val">{format_rp(saldo_akhir)}</div>
<div class="f-kpi-trend-up">▲ Saldo Kas Bersih</div>
</div>
<div>{dot_svg_dark}</div>
</div>
</div>

<div class="f-kpi-light">
<div class="f-kpi-top">
<span class="f-kpi-label-wrap"><span class="f-kpi-icon-light">$</span> Uang Masuk</span>
<span class="f-kpi-arrow">↗</span>
</div>
<div class="f-kpi-body">
<div>
<div class="f-kpi-val">{format_rp(total_masuk)}</div>
<div class="f-kpi-trend-green">▲ Penerimaan Kas</div>
</div>
<div>{dot_svg_green}</div>
</div>
</div>

<div class="f-kpi-light">
<div class="f-kpi-top">
<span class="f-kpi-label-wrap"><span class="f-kpi-icon-light">↘</span> Uang Keluar</span>
<span class="f-kpi-arrow">↗</span>
</div>
<div class="f-kpi-body">
<div>
<div class="f-kpi-val">{format_rp(total_keluar)}</div>
<div class="f-kpi-trend-red">▼ Pengeluaran Kas</div>
</div>
<div>{dot_svg_red}</div>
</div>
</div>

<div class="f-kpi-light">
<div class="f-kpi-top">
<span class="f-kpi-label-wrap"><span class="f-kpi-icon-light">#</span> Panjang Rantai</span>
<span class="f-kpi-arrow">↗</span>
</div>
<div class="f-kpi-body">
<div>
<div class="f-kpi-val">{len(st.session_state.blockchain)} Blok</div>
<div class="f-kpi-trend-green">▲ {trx_count} Transaksi Aktif</div>
</div>
<div>{dot_svg_green}</div>
</div>
</div>
</div>
""", unsafe_allow_html=True)

        mid_left, mid_right = st.columns([1.85, 1], gap="medium")

        with mid_left:
            with st.container(border=True):
                h_l, h_r = st.columns([2, 1])
                with h_l:
                    st.markdown('<div class="fc-card-title">Cash Flow & Balance Trend</div>', unsafe_allow_html=True)
                    st.markdown(f'<div class="fc-big-num">{format_rp(saldo_akhir)}</div>', unsafe_allow_html=True)
                with h_r:
                    st.markdown('<div style="text-align:right; padding-top:0.35rem;"><span class="fc-pill-green">SHA-256 Verified 100%</span></div>', unsafe_allow_html=True)

                if len(st.session_state.blockchain) <= 1:
                    st.info("Klik 'Contoh Soal' di kanan atas atau tambahkan transaksi baru untuk melihat grafik pertumbuhan saldo.")
                else:
                    saldo_jalan = 0
                    titik = [{"Blok": "Block 0", "Saldo Kas": 0}]
                    for b in st.session_state.blockchain[1:]:
                        d = b["data"]
                        saldo_jalan += d["jumlah_uang"] if d["jenis_transaksi"] == "Uang Masuk" else -d["jumlah_uang"]
                        titik.append({"Blok": f"Block {b['index']}", "Saldo Kas": saldo_jalan})
                    df_area = pd.DataFrame(titik).set_index("Blok")
                    st.area_chart(df_area, color="#144530", height=215)

        with mid_right:
            total_volume = max(total_masuk + total_keluar, 1)
            pct_masuk = int((total_masuk / total_volume) * 100) if (total_masuk + total_keluar) > 0 else 0
            pct_keluar = int((total_keluar / total_volume) * 100) if (total_masuk + total_keluar) > 0 else 0
            pct_saldo = int((saldo_akhir / max(total_masuk, 1)) * 100) if total_masuk > 0 else 0

            st.markdown(f"""
<div class="finora-card">
<div class="fc-head-row">
<span class="fc-card-title">Distribusi Arus Kas</span>
<span style="color:#9CA3AF;">↗</span>
</div>
<div style="font-size:0.75rem; color:#6B7280; margin-bottom:1.1rem;">Proporsi volume transaksi tercatat di ledger</div>

<div class="prog-item">
<div class="prog-top"><span>● Uang Masuk ({pct_masuk}%)</span><span>{format_rp(total_masuk)}</span></div>
<div class="prog-track"><div class="prog-fill-dark" style="width:{pct_masuk}%;"></div></div>
</div>

<div class="prog-item">
<div class="prog-top"><span>● Uang Keluar ({pct_keluar}%)</span><span>{format_rp(total_keluar)}</span></div>
<div class="prog-track"><div class="prog-fill-mid" style="width:{pct_keluar}%;"></div></div>
</div>

<div class="prog-item">
<div class="prog-top"><span>● Rasio Saldo Tersisa ({pct_saldo}%)</span><span>{format_rp(saldo_akhir)}</span></div>
<div class="prog-track"><div class="prog-fill-light" style="width:{pct_saldo}%;"></div></div>
</div>

<div style="margin-top:1.15rem; padding-top:0.85rem; border-top:1px solid #F1F5F9; display:flex; justify-content:space-between; font-size:0.76rem; color:#6B7280;">
<span>Algoritma Hash</span>
<strong style="color:#144530; font-family:'JetBrains Mono', monospace;">SHA-256 (64-Hex)</strong>
</div>
</div>
""", unsafe_allow_html=True)

        st.write("")

        b_col1, b_col2, b_col3 = st.columns(3, gap="medium")

        with b_col1:
            rasio_efisiensi = 100 - pct_keluar if (total_masuk + total_keluar) > 0 else 100
            st.markdown(f"""
<div class="finora-card">
<div class="fc-head-row">
<span class="fc-card-title">Rasio Kas & Pengeluaran</span>
<span style="color:#9CA3AF;">↗</span>
</div>
<div style="font-size:0.74rem; color:#6B7280; margin-bottom:0.85rem;">Total Volume: {format_rp(total_masuk + total_keluar)}</div>
<svg width="100%" height="28" viewBox="0 0 240 28" style="margin-bottom:0.85rem;">
<rect x="0" y="2" width="240" height="24" rx="6" fill="#F3F4F6"/>
<rect x="0" y="2" width="{max(int(240 * (pct_masuk/100)), 8)}" height="24" rx="6" fill="#144530"/>
</svg>
<div style="display:grid; grid-template-columns:1fr 1fr; gap:0.65rem; font-size:0.78rem;">
<div><span style="color:#6B7280;">● Uang Masuk</span><br><strong>{pct_masuk}%</strong></div>
<div><span style="color:#6B7280;">● Uang Keluar</span><br><strong>{pct_keluar}%</strong></div>
<div><span style="color:#6B7280;">● Retensi Kas</span><br><strong>{rasio_efisiensi}%</strong></div>
<div><span style="color:#6B7280;">● Proof-of-Work</span><br><strong>Prefix 00</strong></div>
</div>
</div>
""", unsafe_allow_html=True)

        with b_col2:
            valid_pct = 100 if is_valid else 0
            st.markdown(f"""
<div class="finora-card">
<div class="fc-head-row">
<span class="fc-card-title">Audit & Kapasitas Ledger</span>
<span style="color:#9CA3AF;">↗</span>
</div>
<div style="font-size:0.74rem; color:#6B7280; margin-bottom:0.9rem;">{len(st.session_state.blockchain)} blok terverifikasi kriptografi</div>

<div class="prog-item">
<div class="prog-top"><span>Integritas Hash SHA-256</span><span>{valid_pct}%</span></div>
<div class="prog-track"><div class="prog-fill-dark" style="width:{valid_pct}%;"></div></div>
</div>

<div class="prog-item">
<div class="prog-top"><span>Ketersediaan Saldo Kas</span><span>{pct_saldo}%</span></div>
<div class="prog-track"><div class="prog-fill-mid" style="width:{pct_saldo}%;"></div></div>
</div>

<div class="prog-item" style="margin-bottom:0;">
<div class="prog-top"><span>Kontrol Anti-Defisit</span><span>100%</span></div>
<div class="prog-track"><div class="prog-fill-dark" style="width:100%;"></div></div>
</div>
</div>
""", unsafe_allow_html=True)

        with b_col3:
            blok_terbaru_list = list(reversed(st.session_state.blockchain))[:3]
            items_html = ""
            for idx_item, b_item in enumerate(blok_terbaru_list):
                b_idx = b_item["index"]
                if b_idx == 0:
                    b_name = "Genesis Block"
                    b_sub = f"Hash: {b_item['current_hash'][:12]}..."
                    b_val = "Rp0"
                else:
                    b_name = f"{b_item['data']['id_transaksi']} • {b_item['data']['nama_pengguna']}"
                    b_sub = b_item['data']['keterangan'][:22]
                    b_val = format_rp(b_item['data']['jumlah_uang'])

                if idx_item == 0:
                    items_html += f"""
<div class="mini-blk-featured">
<div style="display:flex; align-items:center; gap:0.65rem;">
<div class="date-sq-dark">BLK<br>#{b_idx}</div>
<div>
<div style="font-size:0.8rem; font-weight:700;">{html.escape(b_name)}</div>
<div style="font-size:0.69rem; color:#A7F3D0;">{html.escape(b_sub)}</div>
</div>
</div>
<div style="text-align:right;">
<div style="font-size:0.8rem; font-weight:700; margin-bottom:2px;">{b_val}</div>
<span class="verify-chip">Verified</span>
</div>
</div>
"""
                else:
                    items_html += f"""
<div class="mini-blk-row">
<div style="display:flex; align-items:center; gap:0.65rem;">
<div class="date-sq-light">BLK<br>#{b_idx}</div>
<div>
<div style="font-size:0.8rem; font-weight:700; color:#111827;">{html.escape(b_name)}</div>
<div style="font-size:0.69rem; color:#6B7280;">{html.escape(b_sub)}</div>
</div>
</div>
<div style="font-size:0.8rem; font-weight:700; color:#111827;">{b_val}</div>
</div>
"""

            st.markdown(f"""
<div class="finora-card">
<div class="fc-head-row">
<span class="fc-card-title">Blok Terbaru di Rantai</span>
<span style="color:#9CA3AF;">↗</span>
</div>
<div style="font-size:0.74rem; color:#6B7280; margin-bottom:0.75rem;">Urutan blok terkini yang dikunci SHA-256</div>
{items_html}
</div>
""", unsafe_allow_html=True)

        st.write("")

        with st.container(border=True):
            rt_l, rt_m, rt_r = st.columns([1.8, 1.2, 1])
            with rt_l:
                st.markdown("### Recent Transactions & Blockchain Ledger")
            with rt_m:
                cari_dash = st.text_input("Cari", placeholder="Search ID, user, or hash...", label_visibility="collapsed")
            with rt_r:
                filter_dash = st.selectbox("Filter", ["All Blocks", "Uang Masuk", "Uang Keluar"], label_visibility="collapsed")

            rantai_filtered = []
            for b in st.session_state.blockchain:
                if filter_dash != "All Blocks":
                    if b["index"] == 0 or b["data"].get("jenis_transaksi") != filter_dash:
                        continue
                if cari_dash.strip() and cari_dash.strip().lower() not in json.dumps(b).lower():
                    continue
                rantai_filtered.append(b)

            if not rantai_filtered:
                st.info("Tidak ada blok yang sesuai dengan kata kunci pencarian.")
            else:
                render_kartu_blok(rantai_filtered)

    # ==========================================
    # HALAMAN 2: TRANSACTIONS (INPUT & BACKUP)
    # ==========================================
    elif menu_aktif.startswith("Transactions"):
        st.markdown('<div class="finora-crumb">Dashboard  /  <strong>Transactions</strong></div>', unsafe_allow_html=True)
        st.markdown('<h1 class="finora-welcome">Transactions & Ledger Backup</h1>', unsafe_allow_html=True)
        st.write("")
        render_form_transaksi("trx_page")

        with st.container(border=True):
            st.markdown("### Ekspor & Pulihkan Ledger")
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
    # HALAMAN 3: BLOCKCHAIN EXPLORER
    # ==========================================
    elif menu_aktif == "Blockchain Explorer":
        st.markdown('<div class="finora-crumb">Dashboard  /  <strong>Blockchain Explorer</strong></div>', unsafe_allow_html=True)
        st.markdown('<h1 class="finora-welcome">Blockchain Explorer</h1>', unsafe_allow_html=True)
        st.write("")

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
    # HALAMAN 4: LAB KEAMANAN (TAMPER SIMULATION)
    # ==========================================
    elif menu_aktif == "Lab Keamanan":
        st.markdown('<div class="finora-crumb">Dashboard  /  <strong>Lab Keamanan</strong></div>', unsafe_allow_html=True)
        st.markdown('<h1 class="finora-welcome">Lab Uji Integritas SHA-256</h1>', unsafe_allow_html=True)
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
    # HALAMAN 5: ARSITEKTUR SISTEM
    # ==========================================
    elif menu_aktif == "Arsitektur Sistem":
        st.markdown('<div class="finora-crumb">Dashboard  /  <strong>Arsitektur Sistem</strong></div>', unsafe_allow_html=True)
        st.markdown('<h1 class="finora-welcome">Arsitektur & Alur Sistem</h1>', unsafe_allow_html=True)
        st.write("")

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
        st.markdown("### Struktur JSON Blok Terakhir")
        st.json(st.session_state.blockchain[-1])
