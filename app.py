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
    page_title="KasChain Explorer | Blockchain Financial Ledger",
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
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1320px;
}

/* Sembunyikan menu bawaan Streamlit agar terlihat seperti web mandiri */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Hero Header */
.hero-wrap {
    background: radial-gradient(circle at top right, #1d4ed8 0%, #0f172a 55%, #020617 100%);
    border: 1px solid rgba(56, 189, 248, 0.25);
    border-radius: 20px;
    padding: 2rem 2.25rem;
    margin-bottom: 1.5rem;
    color: #f8fafc;
    box-shadow: 0 20px 35px -15px rgba(15, 23, 42, 0.45);
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1.25rem;
}
.hero-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: rgba(14, 165, 233, 0.16);
    border: 1px solid rgba(56, 189, 248, 0.45);
    color: #7dd3fc;
    padding: 0.3rem 0.85rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.75rem;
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
    font-size: 2.15rem;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.03em;
    color: #ffffff;
    line-height: 1.15;
}
.hero-desc {
    color: #cbd5e1;
    font-size: 0.95rem;
    margin: 0.5rem 0 0 0;
    max-width: 650px;
}
.hero-meta-box {
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    backdrop-filter: blur(8px);
    border-radius: 14px;
    padding: 0.9rem 1.2rem;
    font-size: 0.82rem;
    color: #e2e8f0;
    min-width: 220px;
}
.hero-meta-row {
    display: flex;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.22rem 0;
}
.hero-meta-val {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    color: #38bdf8;
}

/* KPI Cards */
.metric-box {
    background: var(--secondary-background-color);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 16px;
    padding: 1.15rem 1.35rem;
    transition: transform 0.15s ease, border-color 0.15s ease;
}
.metric-box:hover {
    border-color: rgba(56, 189, 248, 0.55);
}
.metric-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 0.45rem;
}
.metric-title {
    font-size: 0.78rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    opacity: 0.72;
}
.metric-icon {
    font-size: 1.1rem;
}
.metric-num {
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    margin: 0;
}
.metric-sub {
    font-size: 0.76rem;
    opacity: 0.65;
    margin-top: 0.25rem;
}
.c-sky { color: #0284c7; }
.c-emerald { color: #16a34a; }
.c-rose { color: #e11d48; }

/* Live Hash Preview Box */
.live-hash-panel {
    background: rgba(2, 132, 199, 0.07);
    border: 1px dashed rgba(2, 132, 199, 0.45);
    border-radius: 12px;
    padding: 0.85rem 1rem;
    margin-top: 0.5rem;
}
.live-hash-title {
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #0284c7;
    margin-bottom: 0.35rem;
}
.live-hash-code {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    word-break: break-all;
    opacity: 0.9;
}

/* Blockchain Explorer Cards */
.blk-card {
    background: var(--secondary-background-color);
    border: 1px solid rgba(148, 163, 184, 0.25);
    border-radius: 16px;
    padding: 1.3rem 1.5rem;
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.04);
    position: relative;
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
    padding-bottom: 0.9rem;
    margin-bottom: 1rem;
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
    font-size: 0.85rem;
    padding: 0.35rem 0.7rem;
    border-radius: 10px;
    border: 1px solid rgba(56, 189, 248, 0.35);
}
.blk-name {
    font-size: 1.08rem;
    font-weight: 800;
}
.blk-time {
    font-size: 0.77rem;
    opacity: 0.68;
}
.status-tag {
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
    font-size: 0.75rem;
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
    gap: 0.85rem 1.25rem;
    margin-bottom: 1.05rem;
}
.detail-cell label {
    display: block;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    opacity: 0.65;
    margin-bottom: 0.15rem;
}
.detail-cell div {
    font-size: 0.94rem;
    font-weight: 600;
}
.crypto-panel {
    background: rgba(15, 23, 42, 0.05);
    border: 1px solid rgba(148, 163, 184, 0.22);
    border-radius: 10px;
    padding: 0.75rem 0.95rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.75rem;
    line-height: 1.65;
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
    font-size: 0.68rem;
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
    padding: 0.45rem 0;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    color: #0284c7;
}
.link-line {
    height: 18px;
    width: 2px;
    background: linear-gradient(to bottom, #38bdf8, #0284c7);
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# LOGIKA INTI BLOCKCHAIN (SHA-256 & JSON)
# ==========================================
def hitung_sha256(index: int, timestamp: str, data: dict, previous_hash: str) -> str:
    blok_objek = {
        "index": index,
        "timestamp": timestamp,
        "data": data,
        "previous_hash": previous_hash
    }
    blok_string = json.dumps(blok_objek, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blok_string.encode("utf-8")).hexdigest()


def buat_genesis_block() -> dict:
    index = 0
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data = {"info": "Genesis Block – Inisialisasi Sistem KasChain"}
    previous_hash = "0" * 64
    current_hash = hitung_sha256(index, timestamp, data, previous_hash)
    return {
        "index": index,
        "timestamp": timestamp,
        "data": data,
        "previous_hash": previous_hash,
        "current_hash": current_hash
    }


def tambah_blok_baru(data_transaksi: dict):
    rantai = st.session_state.blockchain
    blok_sebelumnya = rantai[-1]
    index = len(rantai)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    previous_hash = blok_sebelumnya["current_hash"]
    current_hash = hitung_sha256(index, timestamp, data_transaksi, previous_hash)
    rantai.append({
        "index": index,
        "timestamp": timestamp,
        "data": data_transaksi,
        "previous_hash": previous_hash,
        "current_hash": current_hash
    })


def cek_integritas_rantai(rantai: list) -> tuple[bool, str, set]:
    blok_rusak = set()
    pesan_error = ""
    for i in range(len(rantai)):
        blok = rantai[i]
        hash_ulang = hitung_sha256(
            blok["index"],
            blok["timestamp"],
            blok["data"],
            blok["previous_hash"]
        )
        if blok["current_hash"] != hash_ulang:
            blok_rusak.add(i)
            if not pesan_error:
                pesan_error = f"PERINGATAN: Isi data pada BLOCK {blok['index']} telah diubah! Hash SHA-256 tidak cocok."
        if i > 0 and blok["previous_hash"] != rantai[i - 1]["current_hash"]:
            blok_rusak.add(i)
            if not pesan_error:
                pesan_error = f"PERINGATAN: Rantai terputus antara BLOCK {i - 1} dan BLOCK {i}!"
    if blok_rusak:
        return False, pesan_error, blok_rusak
    return True, "Valid & Terkunci: Seluruh blok terverifikasi asli dengan SHA-256.", set()


def format_rp(nominal: int) -> str:
    return f"Rp{nominal:,.0f}".replace(",", ".")


if "blockchain" not in st.session_state:
    st.session_state.blockchain = [buat_genesis_block()]


# ==========================================
# HERO BANNER
# ==========================================
latest_hash_short = st.session_state.blockchain[-1]["current_hash"][:14] + "..."

st.markdown(f"""
<div class="hero-wrap">
<div>
<div class="hero-pill"><span class="pulse-dot"></span> SHA-256 IMMUTABLE LEDGER</div>
<h1 class="hero-h1">⛓️ KasChain Explorer</h1>
<p class="hero-desc">Platform pencatatan arus kas berbasis struktur blok kriptografi untuk transparansi, auditabilitas, dan integritas data keuangan.</p>
</div>
<div class="hero-meta-box">
<div class="hero-meta-row"><span>Algoritma</span><span class="hero-meta-val">SHA-256</span></div>
<div class="hero-meta-row"><span>Format Blok</span><span class="hero-meta-val">JSON / UTF-8</span></div>
<div class="hero-meta-row"><span>Latest Hash</span><span class="hero-meta-val">{latest_hash_short}</span></div>
</div>
</div>
""", unsafe_allow_html=True)


# ==========================================
# RINGKASAN METRIK KEUANGAN (KPI)
# ==========================================
total_masuk = sum(
    b["data"].get("jumlah_uang", 0)
    for b in st.session_state.blockchain[1:]
    if b["data"].get("jenis_transaksi") == "Uang Masuk"
)
total_keluar = sum(
    b["data"].get("jumlah_uang", 0)
    for b in st.session_state.blockchain[1:]
    if b["data"].get("jenis_transaksi") == "Uang Keluar"
)
saldo_akhir = total_masuk - total_keluar
jumlah_trx = len(st.session_state.blockchain) - 1

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.markdown(f"""
<div class="metric-box">
<div class="metric-top"><span class="metric-title">Panjang Rantai</span><span class="metric-icon">📦</span></div>
<div class="metric-num c-sky">{len(st.session_state.blockchain)} Blok</div>
<div class="metric-sub">1 Genesis + {jumlah_trx} Transaksi</div>
</div>
""", unsafe_allow_html=True)
with m2:
    st.markdown(f"""
<div class="metric-box">
<div class="metric-top"><span class="metric-title">Total Uang Masuk</span><span class="metric-icon">📈</span></div>
<div class="metric-num c-emerald">{format_rp(total_masuk)}</div>
<div class="metric-sub">Akumulasi kas masuk</div>
</div>
""", unsafe_allow_html=True)
with m3:
    st.markdown(f"""
<div class="metric-box">
<div class="metric-top"><span class="metric-title">Total Uang Keluar</span><span class="metric-icon">📉</span></div>
<div class="metric-num c-rose">{format_rp(total_keluar)}</div>
<div class="metric-sub">Akumulasi pengeluaran</div>
</div>
""", unsafe_allow_html=True)
with m4:
    st.markdown(f"""
<div class="metric-box">
<div class="metric-top"><span class="metric-title">Saldo Kas Bersih</span><span class="metric-icon">💰</span></div>
<div class="metric-num">{format_rp(saldo_akhir)}</div>
<div class="metric-sub">Selisih masuk & keluar</div>
</div>
""", unsafe_allow_html=True)

st.write("")


# ==========================================
# AREA KERJA UTAMA (KIRI: INPUT | KANAN: EXPLORER)
# ==========================================
col_input, col_main = st.columns([1.05, 1.85], gap="large")

with col_input:
    with st.container(border=True):
        st.subheader("📝 Tambah Transaksi ke Blok")
        st.caption("Isi formulir transaksi. Sistem memvalidasi input sebelum membentuk blok baru.")

        next_idx = len(st.session_state.blockchain)
        default_id = f"TRX{next_idx:03d}"

        id_transaksi = st.text_input("ID Transaksi", value=default_id, placeholder="Contoh: TRX001")
        nama_pengguna = st.text_input("Nama Pengguna", placeholder="Contoh: Andi")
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
            "keterangan": keterangan.strip()
        }
        preview_hash = hitung_sha256(
            next_idx,
            datetime.now().strftime("%Y-%m-%d %H:%M"),
            preview_data,
            st.session_state.blockchain[-1]["current_hash"]
        )

        st.markdown(f"""
<div class="live-hash-panel">
<div class="live-hash-title">⚡ Live SHA-256 Preview (Block #{next_idx})</div>
<div class="live-hash-code">{preview_hash}</div>
</div>
""", unsafe_allow_html=True)

        st.write("")
        if st.button("⛏️ Proses & Kunci ke Blockchain", type="primary", use_container_width=True):
            id_clean = id_transaksi.strip().upper()
            nama_clean = nama_pengguna.strip()
            ket_clean = keterangan.strip()
            existing_ids = [b["data"].get("id_transaksi", "") for b in st.session_state.blockchain[1:]]

            if not id_clean:
                st.error("ID Transaksi wajib diisi.")
            elif id_clean in existing_ids:
                st.error(f"ID '{id_clean}' sudah tercatat di rantai blok.")
            elif not nama_clean:
                st.error("Nama Pengguna wajib diisi.")
            elif jumlah_uang <= 0:
                st.error("Jumlah Uang harus lebih dari Rp0.")
            elif not ket_clean:
                st.error("Keterangan transaksi wajib diisi.")
            else:
                tambah_blok_baru({
                    "id_transaksi": id_clean,
                    "nama_pengguna": nama_clean,
                    "jenis_transaksi": jenis_transaksi,
                    "jumlah_uang": int(jumlah_uang),
                    "tanggal_transaksi": str(tanggal_transaksi),
                    "keterangan": ket_clean
                })
                st.toast(f"Blok #{next_idx} ({id_clean}) berhasil dikunci!", icon="⛓️")
                st.rerun()

    with st.container(border=True):
        st.markdown("**🎛️ Simulasi Cepat & Ekspor Ledger**")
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

        st.download_button(
            label="💾 Unduh Data Blockchain (.JSON)",
            data=json.dumps(st.session_state.blockchain, indent=2, ensure_ascii=False),
            file_name="kaschain_blockchain.json",
            mime="application/json",
            use_container_width=True
        )


with col_main:
    is_valid, status_msg, corrupt_indices = cek_integritas_rantai(st.session_state.blockchain)
    if is_valid:
        st.success(f"🛡️ {status_msg}")
    else:
        st.error(f"🚨 {status_msg}")

    tab1, tab2, tab3 = st.tabs([
        "⛓️ Visualisasi Rantai Blok",
        "📊 Grafik & Laporan Keuangan",
        "🧪 Lab Uji Integritas (Hack Simulation)"
    ])

    # TAB 1: EXPLORER
    with tab1:
        f_col1, f_col2 = st.columns([2, 1])
        with f_col1:
            search_query = st.text_input("🔍 Cari Blok", placeholder="Cari ID, nama pengguna, atau keterangan...")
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

            if idx == 0:
                card_cls = "blk-card is-corrupt" if is_corrupt else "blk-card is-genesis"
                title_txt = "Genesis Block"
                tag_html = '<span class="status-tag tag-genesis">INITIAL BLOCK</span>'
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
                    tag_html = '<span class="status-tag tag-err">⚠️ DATA DIMANIPULASI</span>'
                elif jenis_t == "Uang Masuk":
                    card_cls = "blk-card is-valid-in"
                    tag_html = '<span class="status-tag tag-in">▲ UANG MASUK</span>'
                else:
                    card_cls = "blk-card is-valid-out"
                    tag_html = '<span class="status-tag tag-out">▼ UANG KELUAR</span>'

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
<div>{tag_html}</div>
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

            st.markdown("**Buku Besar Transaksi (Ledger Table)**")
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

        if len(st.session_state.blockchain) <= 1:
            st.warning("Minimal harus ada 1 blok transaksi untuk melakukan simulasi.")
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

            # Simulasi perbandingan hash secara langsung
            data_simulasi = dict(blok_pilih["data"])
            data_simulasi["jumlah_uang"] = int(nominal_edit)
            hash_baru_simulasi = hitung_sha256(
                blok_pilih["index"],
                blok_pilih["timestamp"],
                data_simulasi,
                blok_pilih["previous_hash"]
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
