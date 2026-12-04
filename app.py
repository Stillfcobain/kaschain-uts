import streamlit as st
import hashlib
import json
import html
import pandas as pd
from datetime import datetime, date

# ==========================================
# KONFIGURASI HALAMAN & STYLING MODERN
# ==========================================
st.set_page_config(
    page_title="KasChain Explorer | Gibran Ahmad (247006517022)",
    page_icon="⛓️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 3rem;
    max-width: 1340px;
}

#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Hero Header */
.hero-wrap {
    background: radial-gradient(circle at top right, #1d4ed8 0%, #0f172a 55%, #020617 100%);
    border: 1px solid rgba(56, 189, 248, 0.28);
    border-radius: 20px;
    padding: 1.85rem 2.2rem;
    margin-bottom: 1.4rem;
    color: #f8fafc;
    box-shadow: 0 20px 35px -15px rgba(15, 23, 42, 0.45);
    display: flex;
    justify-content: space-between;
    align-items: stretch;
    flex-wrap: wrap;
    gap: 1.5rem;
}
.hero-left {
    flex: 1.4;
    min-width: 280px;
}
.hero-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: rgba(14, 165, 233, 0.16);
    border: 1px solid rgba(56, 189, 248, 0.45);
    color: #7dd3fc;
    padding: 0.28rem 0.85rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.7rem;
}
.pulse-dot {
    width: 8px;
    height: 8px;
    background-color: #22c55e;
    border-radius: 50%;
    display: inline-block;
    box-shadow: 0 0 8px #22c55e;
}
.hero-h1 {
    font-size: 2.1rem;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.03em;
    color: #ffffff;
    line-height: 1.15;
}
.hero-desc {
    color: #cbd5e1;
    font-size: 0.92rem;
    margin: 0.5rem 0 0 0;
    line-height: 1.5;
}
.student-card {
    flex: 1;
    min-width: 290px;
    background: rgba(255, 255, 255, 0.07);
    border: 1px solid rgba(255, 255, 255, 0.15);
    backdrop-filter: blur(10px);
    border-radius: 14px;
    padding: 1rem 1.25rem;
    font-size: 0.82rem;
    color: #e2e8f0;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
.student-card-header {
    font-size: 0.7rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #38bdf8;
    margin-bottom: 0.45rem;
    border-bottom: 1px solid rgba(255, 255, 255, 0.12);
    padding-bottom: 0.35rem;
}
.student-row {
    display: flex;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.2rem 0;
}
.student-label {
    color: #94a3b8;
}
.student-val {
    font-weight: 700;
    color: #ffffff;
    text-align: right;
}
.mono-accent {
    font-family: 'JetBrains Mono', monospace;
    color: #7dd3fc;
}

/* KPI Cards */
.metric-box {
    background: var(--secondary-background-color);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 16px;
    padding: 1.1rem 1.3rem;
    transition: border-color 0.15s ease;
}
.metric-box:hover {
    border-color: rgba(56, 189, 248, 0.55);
}
.metric-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.4rem;
}
.metric-title {
    font-size: 0.76rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    opacity: 0.72;
}
.metric-num {
    font-size: 1.5rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0;
}
.metric-sub {
    font-size: 0.75rem;
    opacity: 0.65;
    margin-top: 0.2rem;
}
.c-sky { color: #0284c7; }
.c-emerald { color: #16a34a; }
.c-rose { color: #e11d48; }

/* Auth & User Status Banner */
.auth-header-box {
    background: linear-gradient(135deg, rgba(2, 132, 199, 0.12), rgba(15, 23, 42, 0.06));
    border: 1px solid rgba(2, 132, 199, 0.3);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-bottom: 0.85rem;
}
.auth-title {
    font-size: 0.95rem;
    font-weight: 800;
    margin: 0 0 0.2rem 0;
}
.auth-sub {
    font-size: 0.78rem;
    opacity: 0.78;
    margin: 0;
}
.user-active-card {
    background: rgba(22, 163, 74, 0.1);
    border: 1px solid rgba(22, 163, 74, 0.35);
    border-radius: 12px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.85rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.user-active-name {
    font-weight: 800;
    font-size: 0.92rem;
    color: #16a34a;
}
.user-active-role {
    font-size: 0.75rem;
    opacity: 0.8;
}

/* Live Hash Preview Box */
.live-hash-panel {
    background: rgba(2, 132, 199, 0.07);
    border: 1px dashed rgba(2, 132, 199, 0.45);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-top: 0.5rem;
}
.live-hash-title {
    font-size: 0.73rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #0284c7;
    margin-bottom: 0.3rem;
}
.live-hash-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.73rem;
    word-break: break-all;
    opacity: 0.9;
}

/* Blockchain Explorer Cards */
.blk-card {
    background: var(--secondary-background-color);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 16px;
    padding: 1.25rem 1.45rem;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
}
.blk-card.is-genesis {
    border-top: 4px solid #8b5cf6;
}
.blk-card.is-valid-in {
    border-top: 4px solid #16a34a;
}
.blk-card.is-valid-out {
    border-top: 4px solid #e11d48;
}
.blk-card.is-corrupt {
    border: 2px solid #ef4444;
    background: rgba(239, 68, 68, 0.05);
}
.blk-head {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.75rem;
    padding-bottom: 0.85rem;
    margin-bottom: 0.95rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.2);
}
.blk-id-group {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}
.blk-num-badge {
    background: #0f172a;
    color: #38bdf8;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    font-size: 0.84rem;
    padding: 0.35rem 0.7rem;
    border-radius: 10px;
    border: 1px solid rgba(56, 189, 248, 0.35);
}
.blk-name {
    font-size: 1.06rem;
    font-weight: 800;
}
.blk-time {
    font-size: 0.76rem;
    opacity: 0.68;
}
.badge-cluster {
    display: flex;
    align-items: center;
    gap: 0.45rem;
    flex-wrap: wrap;
}
.nonce-pill {
    background: rgba(148, 163, 184, 0.14);
    border: 1px solid rgba(148, 163, 184, 0.3);
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.25rem 0.6rem;
    border-radius: 8px;
}
.status-tag {
    padding: 0.26rem 0.72rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.03em;
}
.tag-genesis {
    background: rgba(139, 92, 246, 0.14);
    color: #8b5cf6;
    border: 1px solid rgba(139, 92, 246, 0.35);
}
.tag-in {
    background: rgba(22, 163, 74, 0.14);
    color: #16a34a;
    border: 1px solid rgba(22, 163, 74, 0.35);
}
.tag-out {
    background: rgba(225, 29, 72, 0.14);
    color: #e11d48;
    border: 1px solid rgba(225, 29, 72, 0.35);
}
.tag-err {
    background: rgba(239, 68, 68, 0.18);
    color: #ef4444;
    border: 1px solid rgba(239, 68, 68, 0.5);
}
.blk-details {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.8rem 1.25rem;
    margin-bottom: 1rem;
}
.detail-cell label {
    display: block;
    font-size: 0.71rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    opacity: 0.65;
    margin-bottom: 0.12rem;
}
.detail-cell div {
    font-size: 0.93rem;
    font-weight: 600;
}
.crypto-panel {
    background: rgba(15, 23, 42, 0.05);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 10px;
    padding: 0.75rem 0.95rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    line-height: 1.6;
}
.crypto-row {
    display: flex;
    flex-direction: column;
    margin-bottom: 0.35rem;
}
.crypto-row:last-child {
    margin-bottom: 0;
}
.crypto-key {
    font-size: 0.67rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    opacity: 0.65;
}
.crypto-val {
    word-break: break-all;
}
.link-bridge {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.6rem;
    padding: 0.42rem 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.73rem;
    font-weight: 700;
    color: #0284c7;
}
.link-line {
    height: 16px;
    width: 2px;
    background: linear-gradient(to bottom, #38bdf8, #0284c7);
}
.arch-step {
    background: var(--secondary-background-color);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-left: 4px solid #0284c7;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.85rem;
}
.arch-step h4 {
    margin: 0 0 0.35rem 0;
    font-size: 0.98rem;
}
.arch-step p {
    margin: 0;
    font-size: 0.86rem;
    opacity: 0.85;
    line-height: 1.5;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# FUNGSI AUTENTIKASI & BLOCKCHAIN (SHA-256)
# ==========================================
DIFFICULTY_PREFIX = "00"


def hash_password(password: str) -> str:
    """Mengenkripsi password akun menggunakan SHA-256."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def hitung_sha256(index: int, timestamp: str, data: dict, previous_hash: str, nonce: int = 0) -> str:
    """Mengonversi atribut blok menjadi JSON terurut lalu menghasilkan hash SHA-256 (64 karakter)."""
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
    """Mencari nilai nonce agar hash SHA-256 diawali '00' (Simulasi Proof-of-Work)."""
    nonce = 0
    while True:
        candidate_hash = hitung_sha256(index, timestamp, data, previous_hash, nonce)
        if candidate_hash.startswith(DIFFICULTY_PREFIX):
            return nonce, candidate_hash
        nonce += 1


def buat_genesis_block() -> dict:
    """Membuat Block 0 (Genesis Block) sebagai fondasi awal rantai."""
    index = 0
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data = {"info": "Genesis Block – Inisialisasi Buku Besar KasChain"}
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
    """Menambang dan menambahkan blok baru yang terhubung ke blok sebelumnya."""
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
    """Memvalidasi seluruh blok dan keterkaitan hash dari Block 0 hingga blok terakhir."""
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
                pesan_error = f"PERINGATAN: Data pada BLOCK {blok['index']} telah dimodifikasi! Hash SHA-256 tidak cocok."
        if i > 0 and blok["previous_hash"] != rantai[i - 1]["current_hash"]:
            blok_rusak.add(i)
            if not pesan_error:
                pesan_error = f"PERINGATAN: Rantai terputus antara BLOCK {i - 1} dan BLOCK {i}!"
    if blok_rusak:
        return False, pesan_error, blok_rusak
    return True, "Valid & Terverifikasi: Seluruh blok asli, Proof-of-Work sah, dan rantai terhubung aman.", set()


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


# ==========================================
# HERO BANNER & IDENTITAS MAHASISWA
# ==========================================
st.markdown("""
<div class="hero-wrap">
<div class="hero-left">
<div class="hero-pill"><span class="pulse-dot"></span> SHA-256 + PROOF-OF-WORK LEDGER</div>
<h1 class="hero-h1">⛓️ KasChain Explorer</h1>
<p class="hero-desc">Sistem pencatatan dan audit arus kas berbasis teknologi Blockchain dengan akses transparan bagi publik serta otorisasi Bendahara terenkripsi SHA-256 untuk pencatatan blok baru.</p>
</div>
<div class="student-card">
<div class="student-card-header">📋 Identitas Pengembang & Mata Kuliah</div>
<div class="student-row"><span class="student-label">Mahasiswa</span><span class="student-val">Gibran Ahmad</span></div>
<div class="student-row"><span class="student-label">NIM</span><span class="student-val mono-accent">247006517022</span></div>
<div class="student-row"><span class="student-label">Mata Kuliah</span><span class="student-val">SIF255426 – Blockchain (R.03)</span></div>
<div class="student-row"><span class="student-label">Dosen Pengampu</span><span class="student-val">Agus Iskandar, S.Kom., M.Kom</span></div>
<div class="student-row"><span class="student-label">Institusi</span><span class="student-val">S1 Sistem Informasi – FTKI UNAS</span></div>
</div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# RINGKASAN METRIK KEUANGAN (KPI)
# ==========================================
total_masuk, total_keluar, saldo_akhir = hitung_ringkasan_kas(st.session_state.blockchain)
jumlah_trx = len(st.session_state.blockchain) - 1

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(f"""
<div class="metric-box">
<div class="metric-top"><span class="metric-title">Panjang Rantai</span><span>📦</span></div>
<div class="metric-num c-sky">{len(st.session_state.blockchain)} Blok</div>
<div class="metric-sub">1 Genesis + {jumlah_trx} Transaksi</div>
</div>
""", unsafe_allow_html=True)
with m2:
    st.markdown(f"""
<div class="metric-box">
<div class="metric-top"><span class="metric-title">Total Uang Masuk</span><span>📈</span></div>
<div class="metric-num c-emerald">{format_rp(total_masuk)}</div>
<div class="metric-sub">Akumulasi kas masuk</div>
</div>
""", unsafe_allow_html=True)
with m3:
    st.markdown(f"""
<div class="metric-box">
<div class="metric-top"><span class="metric-title">Total Uang Keluar</span><span>📉</span></div>
<div class="metric-num c-rose">{format_rp(total_keluar)}</div>
<div class="metric-sub">Akumulasi pengeluaran</div>
</div>
""", unsafe_allow_html=True)
with m4:
    st.markdown(f"""
<div class="metric-box">
<div class="metric-top"><span class="metric-title">Saldo Kas Bersih</span><span>💰</span></div>
<div class="metric-num">{format_rp(saldo_akhir)}</div>
<div class="metric-sub">Batas maksimal uang keluar</div>
</div>
""", unsafe_allow_html=True)

st.write("")


# ==========================================
# AREA KERJA UTAMA (KIRI: AUTH/INPUT | KANAN: EXPLORER)
# ==========================================
col_input, col_main = st.columns([1.08, 1.82], gap="large")

with col_input:
    # ------------------------------------------
    # JIKA BELUM LOGIN -> TAMPILKAN PANEL LOGIN / DAFTAR
    # ------------------------------------------
    if st.session_state.current_user is None:
        with st.container(border=True):
            st.markdown("""
<div class="auth-header-box">
<div class="auth-title">🔐 Otorisasi Bendahara / Operator</div>
<p class="auth-sub">Mode saat ini: <strong>Public Viewer (Read-Only)</strong>. Silakan masuk atau daftar akun untuk mencatat transaksi baru ke blockchain.</p>
</div>
""", unsafe_allow_html=True)

            # Tombol 1-Klik untuk Demo / Pengujian Dosen
            if st.button("⚡ Login Akun Demo (1-Klik)", type="primary", use_container_width=True):
                st.session_state.current_user = {
                    "username": "gibran",
                    "nama": "Gibran Ahmad",
                    "role": "Bendahara Utama"
                }
                st.toast("Berhasil masuk sebagai Gibran Ahmad (Bendahara Utama)!", icon="🔓")
                st.rerun()

            tab_login, tab_daftar = st.tabs(["🔑 Masuk (Login)", "📝 Daftar Akun"])

            with tab_login:
                with st.form("form_login"):
                    login_user = st.text_input("Username", placeholder="Contoh: gibran atau demo")
                    login_pass = st.text_input("Password", type="password", placeholder="Masukkan password")
                    btn_login = st.form_submit_button("Masuk ke Panel Input", use_container_width=True)

                    if btn_login:
                        uname = login_user.strip().lower()
                        if uname in st.session_state.users_db:
                            akun = st.session_state.users_db[uname]
                            if akun["password_hash"] == hash_password(login_pass):
                                st.session_state.current_user = {
                                    "username": uname,
                                    "nama": akun["nama"],
                                    "role": akun["role"]
                                }
                                st.toast(f"Selamat datang, {akun['nama']}!", icon="🔓")
                                st.rerun()
                            else:
                                st.error("❌ Password salah.")
                        else:
                            st.error("❌ Username tidak ditemukan. Silakan daftar akun terlebih dahulu.")

                st.caption("Akun bawaan: `gibran` / `247006` atau `demo` / `demo123`")

            with tab_daftar:
                with st.form("form_register", clear_on_submit=True):
                    reg_nama = st.text_input("Nama Lengkap", placeholder="Contoh: Andi Pratama")
                    reg_user = st.text_input("Username Baru", placeholder="Contoh: andi01")
                    reg_role = st.selectbox("Jabatan / Peran", ["Bendahara", "Admin Keuangan", "Auditor"])
                    reg_pass = st.text_input("Password Baru", type="password", placeholder="Minimal 4 karakter")
                    btn_reg = st.form_submit_button("Daftar & Aktifkan Akun", use_container_width=True)

                    if btn_reg:
                        u_baru = reg_user.strip().lower()
                        n_baru = reg_nama.strip()
                        if not n_baru or not u_baru:
                            st.error("❌ Nama Lengkap dan Username wajib diisi.")
                        elif " " in u_baru:
                            st.error("❌ Username tidak boleh mengandung spasi.")
                        elif u_baru in st.session_state.users_db:
                            st.error(f"❌ Username '{u_baru}' sudah terdaftar.")
                        elif len(reg_pass) < 4:
                            st.error("❌ Password minimal 4 karakter.")
                        else:
                            st.session_state.users_db[u_baru] = {
                                "nama": n_baru,
                                "role": reg_role,
                                "password_hash": hash_password(reg_pass)
                            }
                            st.session_state.current_user = {
                                "username": u_baru,
                                "nama": n_baru,
                                "role": reg_role
                            }
                            st.toast(f"Akun '{u_baru}' berhasil dibuat & otomatis login!", icon="✅")
                            st.rerun()

    # ------------------------------------------
    # JIKA SUDAH LOGIN -> TAMPILKAN FORM INPUT TRANSAKSI
    # ------------------------------------------
    else:
        user_aktif = st.session_state.current_user
        with st.container(border=True):
            st.markdown(f"""
<div class="user-active-card">
<div>
<div class="user-active-name">🟢 {html.escape(user_aktif['nama'])}</div>
<div class="user-active-role">Peran: {html.escape(user_aktif['role'])} (@{html.escape(user_aktif['username'])})</div>
</div>
</div>
""", unsafe_allow_html=True)

            if st.button("🚪 Keluar (Logout)", use_container_width=True):
                st.session_state.current_user = None
                st.toast("Anda telah keluar dari mode Bendahara.", icon="🔒")
                st.rerun()

            st.divider()
            st.subheader("📝 Input Transaksi Baru")
            st.caption("Sistem memeriksa kelengkapan data dan kecukupan saldo sebelum menambang blok baru.")

            next_idx = len(st.session_state.blockchain)
            default_id = f"TRX{next_idx:03d}"

            id_transaksi = st.text_input("ID Transaksi", value=default_id, placeholder="Contoh: TRX001")
            nama_pengguna = st.text_input("Nama Pengguna", value=user_aktif["nama"], placeholder="Contoh: Andi")
            c_f1, c_f2 = st.columns(2)
            with c_f1:
                jenis_transaksi = st.selectbox("Jenis Transaksi", ["Uang Masuk", "Uang Keluar"])
            with c_f2:
                jumlah_uang = st.number_input("Jumlah (Rp)", min_value=0, step=1000, value=10000)
            tanggal_transaksi = st.date_input("Tanggal Transaksi", value=date.today())
            keterangan = st.text_input("Keterangan", placeholder="Contoh: Setoran kas / Pembelian Spidol")

            # Live SHA-256 Preview saat mengetik
            preview_data = {
                "id_transaksi": id_transaksi.strip().upper(),
                "nama_pengguna": nama_pengguna.strip(),
                "jenis_transaksi": jenis_transaksi,
                "jumlah_uang": int(jumlah_uang),
                "tanggal_transaksi": str(tanggal_transaksi),
                "keterangan": keterangan.strip(),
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
<div class="live-hash-panel">
<div class="live-hash-title">⚡ Live SHA-256 Fingerprint Preview (Block #{next_idx})</div>
<div class="live-hash-code">{preview_hash}</div>
</div>
""", unsafe_allow_html=True)

            st.write("")
            if st.button("⛏️ Tambang & Kunci ke Blockchain", type="primary", use_container_width=True):
                id_clean = id_transaksi.strip().upper()
                nama_clean = nama_pengguna.strip()
                ket_clean = keterangan.strip()
                existing_ids = [b["data"].get("id_transaksi", "") for b in st.session_state.blockchain[1:]]

                if not id_clean:
                    st.error("❌ ID Transaksi wajib diisi.")
                elif id_clean in existing_ids:
                    st.error(f"❌ ID '{id_clean}' sudah tercatat di blockchain. Gunakan ID lain.")
                elif not nama_clean:
                    st.error("❌ Nama Pengguna wajib diisi.")
                elif jumlah_uang <= 0:
                    st.error("❌ Jumlah Uang harus lebih besar dari Rp0.")
                elif jenis_transaksi == "Uang Keluar" and int(jumlah_uang) > saldo_akhir:
                    st.error(
                        f"❌ Kontrol Bisnis: Saldo kas tidak mencukupi! "
                        f"Saldo saat ini {format_rp(saldo_akhir)}, sedangkan pengeluaran yang diminta {format_rp(int(jumlah_uang))}."
                    )
                elif not ket_clean:
                    st.error("❌ Keterangan transaksi wajib diisi.")
                else:
                    tambah_blok_baru({
                        "id_transaksi": id_clean,
                        "nama_pengguna": nama_clean,
                        "jenis_transaksi": jenis_transaksi,
                        "jumlah_uang": int(jumlah_uang),
                        "tanggal_transaksi": str(tanggal_transaksi),
                        "keterangan": ket_clean,
                        "dicatat_oleh": f"{user_aktif['nama']} ({user_aktif['role']})"
                    })
                    blok_terbaru = st.session_state.blockchain[-1]
                    st.toast(
                        f"BLOCK #{next_idx} ({id_clean}) berhasil ditambang dengan Nonce {blok_terbaru['nonce']}!",
                        icon="⛓️"
                    )
                    st.rerun()

    # ------------------------------------------
    # PANEL SIMULASI CEPAT & EKSPOR (TERSEDIA UNTUK SEMUA)
    # ------------------------------------------
    with st.container(border=True):
        st.markdown("**🎛️ Simulasi Cepat & Manajemen Ledger**")
        b1, b2 = st.columns(2)
        with b1:
            if st.button("📥 Data Contoh Soal", use_container_width=True):
                st.session_state.blockchain = [buat_genesis_block()]
                sampel = [
                    {
                        "id_transaksi": "TRX001",
                        "nama_pengguna": "Andi",
                        "jenis_transaksi": "Uang Masuk",
                        "jumlah_uang": 10000,
                        "tanggal_transaksi": str(date.today()),
                        "keterangan": "Setoran kas awal"
                    },
                    {
                        "id_transaksi": "TRX002",
                        "nama_pengguna": "Budi",
                        "jenis_transaksi": "Uang Masuk",
                        "jumlah_uang": 10000,
                        "tanggal_transaksi": str(date.today()),
                        "keterangan": "Setoran kas anggota"
                    },
                    {
                        "id_transaksi": "TRX003",
                        "nama_pengguna": "Bendahara",
                        "jenis_transaksi": "Uang Keluar",
                        "jumlah_uang": 5000,
                        "tanggal_transaksi": str(date.today()),
                        "keterangan": "Pembelian Spidol"
                    }
                ]
                for item in sampel:
                    tambah_blok_baru(item)
                st.rerun()
        with b2:
            if st.button("🔄 Reset ke Genesis", use_container_width=True):
                st.session_state.blockchain = [buat_genesis_block()]
                st.rerun()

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
        df_export = pd.DataFrame(csv_rows)

        d_col1, d_col2 = st.columns(2)
        with d_col1:
            st.download_button(
                label="💾 Unduh .JSON",
                data=json.dumps(st.session_state.blockchain, indent=2, ensure_ascii=False),
                file_name="kaschain_ledger_gibran.json",
                mime="application/json",
                use_container_width=True
            )
        with d_col2:
            st.download_button(
                label="📊 Unduh .CSV",
                data=df_export.to_csv(index=False).encode("utf-8"),
                file_name="laporan_kaschain_gibran.csv",
                mime="text/csv",
                use_container_width=True
            )

        st.markdown("---")
        uploaded_ledger = st.file_uploader(
            "📂 Pulihkan / Impor Ledger (.JSON)",
            type=["json"],
            help="Unggah file kaschain_ledger.json yang pernah diunduh sebelumnya."
        )
        if uploaded_ledger is not None:
            if st.button("⬆️ Muat Ledger dari File JSON", use_container_width=True):
                try:
                    data_impor = json.load(uploaded_ledger)
                    if isinstance(data_impor, list) and len(data_impor) > 0 and "current_hash" in data_impor[0]:
                        st.session_state.blockchain = data_impor
                        st.toast("Ledger JSON berhasil dimuat ke dalam sistem!", icon="✅")
                        st.rerun()
                    else:
                        st.error("Format file JSON tidak sesuai struktur blok KasChain.")
                except Exception as err:
                    st.error(f"Gagal membaca file JSON: {err}")


with col_main:
    is_valid, status_msg, corrupt_indices = cek_integritas_rantai(st.session_state.blockchain)
    if is_valid:
        st.success(f"🛡️ {status_msg}")
    else:
        st.error(f"🚨 {status_msg}")

    tab1, tab2, tab3, tab4 = st.tabs([
        "⛓️ Visualisasi Rantai Blok",
        "📊 Grafik & Laporan Keuangan",
        "🧪 Lab Uji Keamanan",
        "📘 Arsitektur & Alur Sistem"
    ])

    # TAB 1: EXPLORER
    with tab1:
        f_col1, f_col2 = st.columns([2, 1])
        with f_col1:
            search_query = st.text_input("🔍 Cari Blok", placeholder="Cari ID, nama pengguna, hash, atau keterangan...")
        with f_col2:
            filter_jenis = st.selectbox("Filter Tipe", ["Semua Blok", "Uang Masuk", "Uang Keluar"])

        filtered_chain = []
        for b in st.session_state.blockchain:
            if filter_jenis != "Semua Blok":
                if b["index"] == 0 or b["data"].get("jenis_transaksi") != filter_jenis:
                    continue
            if search_query.strip():
                if search_query.strip().lower() not in json.dumps(b).lower():
                    continue
            filtered_chain.append(b)

        if not filtered_chain:
            st.info("Tidak ada blok yang sesuai dengan filter pencarian.")

        for pos, blok in enumerate(filtered_chain):
            idx = blok["index"]
            is_corrupt = idx in corrupt_indices
            nonce_num = blok.get("nonce", 0)

            if idx == 0:
                card_cls = "blk-card is-corrupt" if is_corrupt else "blk-card is-genesis"
                title_txt = "Genesis Block"
                tag_html = f'<div class="badge-cluster"><span class="nonce-pill">Nonce: {nonce_num}</span><span class="status-tag tag-genesis">INITIAL BLOCK</span></div>'
                body_html = f'<div style="margin-bottom:0.9rem; font-size:0.92rem; opacity:0.85;">{html.escape(blok["data"]["info"])}</div>'
            else:
                d = blok["data"]
                id_t = html.escape(d.get("id_transaksi", "-"))
                nama_t = html.escape(d.get("nama_pengguna", "-"))
                jenis_t = d.get("jenis_transaksi", "-")
                jml_t = format_rp(d.get("jumlah_uang", 0))
                tgl_t = html.escape(d.get("tanggal_transaksi", "-"))
                ket_t = html.escape(d.get("keterangan", "-"))

                if is_corrupt:
                    card_cls = "blk-card is-corrupt"
                    status_badge = '<span class="status-tag tag-err">⚠️ DATA DIMANIPULASI</span>'
                elif jenis_t == "Uang Masuk":
                    card_cls = "blk-card is-valid-in"
                    status_badge = '<span class="status-tag tag-in">▲ UANG MASUK</span>'
                else:
                    card_cls = "blk-card is-valid-out"
                    status_badge = '<span class="status-tag tag-out">▼ UANG KELUAR</span>'

                tag_html = f'<div class="badge-cluster"><span class="nonce-pill">Nonce: {nonce_num}</span>{status_badge}</div>'
                title_txt = f"Transaksi {id_t}"
                body_html = f"""
<div class="blk-details">
<div class="detail-cell"><label>Nama Pengguna</label><div>{nama_t}</div></div>
<div class="detail-cell"><label>Jumlah Dana</label><div>{jml_t}</div></div>
<div class="detail-cell"><label>Tanggal Transaksi</label><div>{tgl_t}</div></div>
<div class="detail-cell"><label>Keterangan</label><div>{ket_t}</div></div>
</div>
"""

            st.markdown(f"""
<div class="{card_cls}">
<div class="blk-head">
<div class="blk-id-group">
<span class="blk-num-badge">BLOCK #{idx}</span>
<div>
<div class="blk-name">{title_txt}</div>
<div class="blk-time">🕒 {blok['timestamp']}</div>
</div>
</div>
{tag_html}
</div>
{body_html}
<div class="crypto-panel">
<div class="crypto-row">
<span class="crypto-key">Previous Hash</span>
<span class="crypto-val">{blok['previous_hash']}</span>
</div>
<div class="crypto-row">
<span class="crypto-key">Current Hash (SHA-256)</span>
<span class="crypto-val">{blok['current_hash']}</span>
</div>
</div>
</div>
""", unsafe_allow_html=True)

            if pos < len(filtered_chain) - 1:
                st.markdown("""
<div class="link-bridge">
<div class="link-line"></div>
<span>LINKED BY SHA-256</span>
<div class="link-line"></div>
</div>
""", unsafe_allow_html=True)

    # TAB 2: ANALISIS & GRAFIK
    with tab2:
        if len(st.session_state.blockchain) <= 1:
            st.info("Tambahkan transaksi atau klik **Data Contoh Soal** untuk menampilkan grafik arus kas.")
        else:
            g1, g2 = st.columns(2)
            with g1:
                st.markdown("**Perbandingan Masuk vs Keluar**")
                df_bar = pd.DataFrame({
                    "Kategori": ["Uang Masuk", "Uang Keluar"],
                    "Nominal": [total_masuk, total_keluar]
                }).set_index("Kategori")
                st.bar_chart(df_bar, color="#0284c7", height=240)

            with g2:
                st.markdown("**Tren Pertumbuhan Saldo Kas**")
                saldo_berjalan = 0
                titik_saldo = [{"Blok": "Block 0", "Saldo": 0}]
                for b in st.session_state.blockchain[1:]:
                    d = b["data"]
                    if d["jenis_transaksi"] == "Uang Masuk":
                        saldo_berjalan += d["jumlah_uang"]
                    else:
                        saldo_berjalan -= d["jumlah_uang"]
                    titik_saldo.append({"Blok": f"Block {b['index']}", "Saldo": saldo_berjalan})
                df_line = pd.DataFrame(titik_saldo).set_index("Blok")
                st.area_chart(df_line, color="#16a34a", height=240)

            st.markdown("**Buku Besar Transaksi (Audit Table)**")
            rows = []
            for b in st.session_state.blockchain[1:]:
                d = b["data"]
                rows.append({
                    "Blok": f"BLOCK {b['index']}",
                    "ID": d["id_transaksi"],
                    "Tanggal": d["tanggal_transaksi"],
                    "Pengguna": d["nama_pengguna"],
                    "Jenis": d["jenis_transaksi"],
                    "Jumlah": format_rp(d["jumlah_uang"]),
                    "Keterangan": d["keterangan"],
                    "Nonce": b.get("nonce", 0),
                    "SHA-256 Hash": b["current_hash"]
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    # TAB 3: LAB UJI KEAMANAN
    with tab3:
        st.markdown("### Simulasi Tamper Detection (Avalanche Effect SHA-256)")
        st.write(
            "Ubah nominal salah satu blok secara paksa untuk membuktikan bahwa **1 perubahan kecil pada data** "
            "akan menghasilkan hash SHA-256 yang sama sekali berbeda dan langsung terdeteksi tidak valid."
        )

        if st.session_state.current_user is None:
            st.warning("🔒 Fitur ini dikunci pada mode Public Viewer. Silakan klik **Login Akun Demo (1-Klik)** atau masuk melalui panel sebelah kiri untuk menguji simulasi manipulasi blok.")
        elif len(st.session_state.blockchain) <= 1:
            st.info("Minimal harus ada 1 blok transaksi untuk melakukan simulasi.")
        else:
            target_idx = st.selectbox(
                "Pilih Blok Target",
                options=[b["index"] for b in st.session_state.blockchain[1:]],
                format_func=lambda i: f"BLOCK {i} — {st.session_state.blockchain[i]['data']['id_transaksi']} ({st.session_state.blockchain[i]['data']['nama_pengguna']})"
            )
            blok_pilih = st.session_state.blockchain[target_idx]
            nominal_edit = st.number_input(
                "Ubah Nominal Transaksi Menjadi (Rp)",
                min_value=0,
                value=int(blok_pilih["data"]["jumlah_uang"]),
                step=1000
            )

            data_simulasi = dict(blok_pilih["data"])
            data_simulasi["jumlah_uang"] = int(nominal_edit)
            hash_baru_simulasi = hitung_sha256(
                blok_pilih["index"],
                blok_pilih["timestamp"],
                data_simulasi,
                blok_pilih["previous_hash"],
                blok_pilih.get("nonce", 0)
            )

            c_h1, c_h2 = st.columns(2)
            with c_h1:
                st.caption("Hash Asli Tersimpan di Blok:")
                st.code(blok_pilih["current_hash"], language="text")
            with c_h2:
                st.caption("Hash Baru Jika Data Diubah:")
                st.code(hash_baru_simulasi, language="text")

            if st.button("⚠️ Terapkan Perubahan Ilegal ke Blok", type="primary"):
                st.session_state.blockchain[target_idx]["data"]["jumlah_uang"] = int(nominal_edit)
                st.rerun()

    # TAB 4: DOKUMENTASI ARSITEKTUR & ALUR SISTEM
    with tab4:
        st.markdown("### Arsitektur Teknis KasChain")
        st.write("Alur pemrosesan data transaksi hingga menjadi blok kriptografi yang saling terhubung:")

        st.markdown("""
<div class="arch-step">
<h4>1. Otorisasi Peran & Kontrol Logika Bisnis</h4>
<p>Publik dapat mengaudit seluruh rantai blok secara terbuka, sedangkan pencatatan blok baru memerlukan autentikasi akun Bendahara (password di-hash SHA-256) serta validasi kecukupan <strong>Saldo Kas Bersih</strong>.</p>
</div>
<div class="arch-step">
<h4>2. Serialisasi Data ke Format JSON</h4>
<p>Atribut blok (<code>index</code>, <code>timestamp</code>, <code>data</code>, <code>previous_hash</code>, dan <code>nonce</code>) dikonversi menggunakan <code>json.dumps(..., sort_keys=True)</code> agar urutan kunci konsisten sebelum dilakukan hashing.</p>
</div>
<div class="arch-step">
<h4>3. Proof-of-Work Ringan & Hashing SHA-256</h4>
<p>Fungsi <code>hashlib.sha256()</code> menghitung sidik jari digital sepanjang <strong>64 karakter heksadesimal</strong> dengan mencari nilai <code>nonce</code> hingga hash diawali karakter target <code>00</code>.</p>
</div>
<div class="arch-step">
<h4>4. Keterkaitan Rantai (Cryptographic Linking)</h4>
<p>Setiap blok baru menyimpan <code>current_hash</code> milik blok sebelumnya ke dalam atribut <code>previous_hash</code>. Jika satu karakter data diubah pada blok lama, seluruh rantai setelahnya otomatis terdeteksi rusak.</p>
</div>
""", unsafe_allow_html=True)

        st.markdown("**Inspeksi Struktur Objek JSON Blok Terakhir Saat Ini:**")
        st.json(st.session_state.blockchain[-1])
