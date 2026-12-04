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

/* Block Cards (Matches Dribbble Checking / Savings / Credit Card aesthetic) */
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

/* Live Preview Box */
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

if "show_action_drawer" not in st.session_state:
    st.session_state.show_action_drawer = False


# ==========================================
# SIDEBAR NAVIGATION (DRIBBBLE LAYOUT)
# ==========================================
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
            "Blockchain Explorer",
            "Input & Otorisasi",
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
    if st.session_state.current_user is None:
        st.caption("Status Akses: Public Viewer (Read-Only)")
        if st.button("Login Bendahara (1-Klik)", type="primary", use_container_width=True, key="sb_login"):
            st.session_state.current_user = {
                "username": "gibran",
                "nama": "Gibran Ahmad",
                "role": "Bendahara Utama"
            }
            st.rerun()
    else:
        u = st.session_state.current_user
        st.caption(f"Aktif: {u['nama']} ({u['role']})")
        if st.button("Keluar (Logout)", use_container_width=True, key="sb_logout"):
            st.session_state.current_user = None
            st.rerun()


# ==========================================
# KALKULASI DATA & TOP BAR
# ==========================================
total_masuk, total_keluar, saldo_akhir = hitung_ringkasan_kas(st.session_state.blockchain)
is_valid, status_msg, corrupt_indices = cek_integritas_rantai(st.session_state.blockchain)

status_html = (
    f'<span class="net-status-ok"><span class="dot-green"></span>{html.escape(status_msg)}</span>'
    if is_valid
    else f'<span class="net-status-err"><span class="dot-red"></span>{html.escape(status_msg)}</span>'
)

st.markdown(f"""
<div class="topbar-wrap">
<div class="page-crumb">{html.escape(menu_aktif)}</div>
<div>{status_html}</div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# KOMPONEN REUSABLE: PANEL AUTH & INPUT TRANSAKSI
# ==========================================
def render_auth_dan_input():
    if st.session_state.current_user is None:
        with st.container(border=True):
            st.markdown('<div class="serif-h2">Otorisasi Bendahara</div>', unsafe_allow_html=True)
            st.caption("Mode saat ini adalah Public Viewer. Masuk atau daftar akun Bendahara untuk mencatat blok transaksi baru.")

            c_demo, _ = st.columns([1, 2])
            with c_demo:
                if st.button("Masuk dengan Akun Demo (1-Klik)", type="primary", use_container_width=True, key="main_demo_btn"):
                    st.session_state.current_user = {
                        "username": "gibran",
                        "nama": "Gibran Ahmad",
                        "role": "Bendahara Utama"
                    }
                    st.rerun()

            t_in, t_reg = st.tabs(["Masuk (Login)", "Daftar Akun Baru"])
            with t_in:
                with st.form("form_login_main"):
                    col_l1, col_l2 = st.columns(2)
                    with col_l1:
                        in_user = st.text_input("Username", placeholder="gibran atau demo")
                    with col_l2:
                        in_pass = st.text_input("Password", type="password", placeholder="Password akun")
                    if st.form_submit_button("Masuk ke Sistem", type="primary"):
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
                            st.error("Username atau password tidak sesuai. (Default: gibran / 247006)")

            with t_reg:
                with st.form("form_reg_main", clear_on_submit=True):
                    r1, r2, r3 = st.columns(3)
                    with r1:
                        reg_nama = st.text_input("Nama Lengkap", placeholder="Andi Pratama")
                    with r2:
                        reg_user = st.text_input("Username", placeholder="andi01")
                    with r3:
                        reg_pass = st.text_input("Password", type="password", placeholder="Min. 4 karakter")
                    if st.form_submit_button("Daftar & Masuk", type="primary"):
                        u_clean = reg_user.strip().lower()
                        n_clean = reg_nama.strip()
                        if not n_clean or not u_clean or " " in u_clean:
                            st.error("Nama dan username (tanpa spasi) wajib diisi.")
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
                            st.rerun()
    else:
        user_aktif = st.session_state.current_user
        with st.container(border=True):
            h_col1, h_col2 = st.columns([3, 1])
            with h_col1:
                st.markdown('<div class="serif-h2">Catat Transaksi Baru ke Blockchain</div>', unsafe_allow_html=True)
                st.caption(f"Operator aktif: {user_aktif['nama']} ({user_aktif['role']}) — Saldo tersedia: {format_rp(saldo_akhir)}")
            with h_col2:
                if st.button("Keluar Akun", use_container_width=True, key="drawer_logout"):
                    st.session_state.current_user = None
                    st.rerun()

            next_idx = len(st.session_state.blockchain)
            default_id = f"TRX{next_idx:03d}"

            f1, f2, f3 = st.columns(3)
            with f1:
                id_trx = st.text_input("ID Transaksi", value=default_id)
            with f2:
                nama_user = st.text_input("Nama Pengguna", value=user_aktif["nama"])
            with f3:
                jenis_trx = st.selectbox("Jenis Transaksi", ["Uang Masuk", "Uang Keluar"])

            f4, f5, f6 = st.columns(3)
            with f4:
                nominal_trx = st.number_input("Jumlah Uang (Rp)", min_value=0, step=1000, value=10000)
            with f5:
                tgl_trx = st.date_input("Tanggal Transaksi", value=date.today())
            with f6:
                ket_trx = st.text_input("Keterangan", placeholder="Setoran kas / Pembelian Spidol")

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
            if st.button("Simpan & Kunci Blok Baru", type="primary", key="btn_submit_blok"):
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
                    st.session_state.show_action_drawer = False
                    st.rerun()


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
# HALAMAN 1: DASHBOARD (UTAMA)
# ==========================================
if menu_aktif == "Dashboard":
    st.markdown('<h1 class="serif-h1">Overview</h1>', unsafe_allow_html=True)

    # Baris Tombol Aksi (Mirip + Deposit, Create Invoice, Move Money di Dribbble)
    b1, b2, b3, b4, spacer, b5 = st.columns([1.25, 1.15, 0.95, 1.05, 1.2, 1.35])
    with b1:
        label_drawer = "Tutup Panel Input" if st.session_state.show_action_drawer else "+ Input Transaksi"
        if st.button(label_drawer, use_container_width=True):
            st.session_state.show_action_drawer = not st.session_state.show_action_drawer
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
        if st.session_state.current_user is None:
            if st.button("Login Bendahara", type="primary", use_container_width=True):
                st.session_state.show_action_drawer = True
                st.rerun()
        else:
            if st.button("+ Tambah Blok Baru", type="primary", use_container_width=True):
                st.session_state.show_action_drawer = True
                st.rerun()

    # Panel Login / Input muncul jika tombol di atas diklik
    if st.session_state.show_action_drawer:
        st.write("")
        render_auth_dan_input()

    # Kartu Ringkasan 3 Kolom Terpadu (Money In / Money Out / Net Balance)
    jumlah_trx = len(st.session_state.blockchain) - 1
    st.markdown(f"""
<div class="summary-panel">
<div class="summary-col">
<div class="sum-head"><span class="sum-title">Uang Masuk</span><span class="sum-dots">•••</span></div>
<div class="sum-sub">Akumulasi penerimaan kas terverifikasi</div>
<div class="sum-bottom">
<span class="sum-amount">{format_rp(total_masuk)}</span>
<span class="trend-up">▲ Kas Masuk</span>
</div>
</div>
<div class="summary-col">
<div class="sum-head"><span class="sum-title">Uang Keluar</span><span class="sum-dots">•••</span></div>
<div class="sum-sub">Akumulasi pengeluaran operasional</div>
<div class="sum-bottom">
<span class="sum-amount">{format_rp(total_keluar)}</span>
<span class="trend-down">▼ Kas Keluar</span>
</div>
</div>
<div class="summary-col">
<div class="sum-head"><span class="sum-title">Saldo Kas Bersih</span><span class="sum-dots">•••</span></div>
<div class="sum-sub">Kapasitas saldo aktif saat ini</div>
<div class="sum-bottom">
<span class="sum-amount">{format_rp(saldo_akhir)}</span>
<span class="trend-neutral">{len(st.session_state.blockchain)} Blok ({jumlah_trx} Trx)</span>
</div>
</div>
</div>
""", unsafe_allow_html=True)

    # Bagian Rantai Blok (Mirip Bagian "Accounts" di Dribbble)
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
            st.caption("Laporan Arus Kas & Audit")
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
# HALAMAN 2: BLOCKCHAIN EXPLORER LENGKAP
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
# HALAMAN 3: INPUT & OTORISASI BENDAHARA
# ==========================================
elif menu_aktif == "Input & Otorisasi":
    st.markdown('<h1 class="serif-h1">Input & Otorisasi Bendahara</h1>', unsafe_allow_html=True)
    render_auth_dan_input()

    with st.container(border=True):
        st.markdown('<div class="serif-h2">Cadangkan & Pulihkan Ledger</div>', unsafe_allow_html=True)
        st.caption("Simpan rantai blok ke file JSON/CSV atau muat kembali file ledger yang sudah tersimpan.")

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
# HALAMAN 4: LAB KEAMANAN (TAMPER SIMULATION)
# ==========================================
elif menu_aktif == "Lab Keamanan":
    st.markdown('<h1 class="serif-h1">Lab Uji Integritas SHA-256</h1>', unsafe_allow_html=True)
    st.write("Simulasikan perubahan data secara paksa pada salah satu blok untuk membuktikan sifat tamper-evident dan efek avalanche pada algoritma SHA-256.")

    if st.session_state.current_user is None:
        st.warning("Silakan login sebagai Bendahara terlebih dahulu melalui sidebar atau menu Input & Otorisasi untuk menjalankan simulasi.")
    elif len(st.session_state.blockchain) <= 1:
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
    st.markdown('<h1 class="serif-h1">Arsitektur & Alur Sistem</h1>', unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("**1. Otorisasi & Kontrol Logika Bisnis**")
        st.write("Publik dapat memeriksa seluruh riwayat transaksi secara transparan, sedangkan penambahan blok baru membutuhkan autentikasi Bendahara (password terenkripsi SHA-256) serta validasi kecukupan saldo kas bersih.")

        st.markdown("**2. Serialisasi JSON Terurut**")
        st.write("Atribut blok (index, timestamp, data, previous_hash, dan nonce) dikonversi menjadi string JSON menggunakan `json.dumps(..., sort_keys=True)` sebelum masuk ke fungsi hash.")

        st.markdown("**3. Proof-of-Work & Hashing SHA-256**")
        st.write("Library `hashlib.sha256()` menghitung sidik jari digital 64 karakter heksadesimal dengan mencari nilai `nonce` hingga hash diawali karakter `00`.")

        st.markdown("**4. Keterkaitan Kriptografis Antarblok**")
        st.write("Setiap blok baru mereferensikan `current_hash` blok sebelumnya ke dalam `previous_hash`, sehingga setiap modifikasi pada blok lama langsung memutus validitas seluruh rantai setelahnya.")

    st.write("")
    st.markdown('<div class="serif-h2">Struktur JSON Blok Terakhir</div>', unsafe_allow_html=True)
    st.json(st.session_state.blockchain[-1])
