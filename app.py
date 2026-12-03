import streamlit as st
import hashlib
import json
import html
import pandas as pd
from datetime import datetime, date

# ==========================================
# KONFIGURASI HALAMAN & CUSTOM CSS
# ==========================================
st.set_page_config(
    page_title="KasChain Explorer | Blockchain Financial Ledger",
    page_icon="⛓️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
/* Latar belakang utama & tipografi */
.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1280px;
}

/* Header Banner Gradasi */
.hero-banner {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 55%, #0284c7 100%);
    padding: 1.8rem 2rem;
    border-radius: 16px;
    color: #ffffff;
    margin-bottom: 1.5rem;
    box-shadow: 0 10px 25px -5px rgba(2, 132, 199, 0.25);
    border: 1px solid rgba(255, 255, 255, 0.12);
}
.hero-badge {
    display: inline-block;
    background: rgba(56, 189, 248, 0.2);
    border: 1px solid #38bdf8;
    color: #bae6fd;
    font-size: 0.75rem;
    font-weight: 700;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    letter-spacing: 0.05em;
    margin-bottom: 0.6rem;
}
.hero-title {
    font-size: 2rem;
    font-weight: 800;
    margin: 0;
    letter-spacing: -0.02em;
    color: #ffffff;
}
.hero-subtitle {
    font-size: 0.95rem;
    color: #e0f2fe;
    margin-top: 0.35rem;
    margin-bottom: 0;
}

/* Kartu Metrik KPI */
.kpi-card {
    background: var(--secondary-background-color);
    border: 1px solid rgba(128, 128, 128, 0.2);
    border-radius: 14px;
    padding: 1.1rem 1.25rem;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}
.kpi-label {
    font-size: 0.8rem;
    font-weight: 600;
    opacity: 0.75;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 0.3rem;
}
.kpi-value {
    font-size: 1.5rem;
    font-weight: 800;
    margin: 0;
}
.kpi-blue { color: #0284c7; }
.kpi-green { color: #16a34a; }
.kpi-red { color: #dc2626; }

/* Kartu Blok Blockchain */
.chain-card {
    background: var(--secondary-background-color);
    border: 1px solid rgba(128, 128, 128, 0.25);
    border-left: 5px solid #0284c7;
    border-radius: 12px;
    padding: 1.2rem 1.4rem;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}
.chain-card.genesis {
    border-left: 5px solid #8b5cf6;
}
.chain-card.invalid {
    border-left: 5px solid #ef4444;
    border-color: rgba(239, 68, 68, 0.5);
}
.card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    padding-bottom: 0.75rem;
    margin-bottom: 0.85rem;
    border-bottom: 1px solid rgba(128, 128, 128, 0.18);
}
.block-title {
    font-size: 1.1rem;
    font-weight: 800;
}
.pill-genesis {
    background: rgba(139, 92, 246, 0.15);
    color: #8b5cf6;
    border: 1px solid rgba(139, 92, 246, 0.4);
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
}
.pill-in {
    background: rgba(22, 163, 74, 0.15);
    color: #16a34a;
    border: 1px solid rgba(22, 163, 74, 0.4);
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
}
.pill-out {
    background: rgba(220, 38, 38, 0.15);
    color: #dc2626;
    border: 1px solid rgba(220, 38, 38, 0.4);
    padding: 0.2rem 0.65rem;
    border-radius: 999px;
    font-size: 0.78rem;
    font-weight: 700;
}
.trx-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 0.75rem;
    margin-bottom: 0.9rem;
    font-size: 0.9rem;
}
.trx-item span {
    display: block;
    font-size: 0.75rem;
    opacity: 0.7;
    margin-bottom: 0.15rem;
}
.hash-box {
    background: rgba(15, 23, 42, 0.06);
    border: 1px solid rgba(128, 128, 128, 0.2);
    border-radius: 8px;
    padding: 0.65rem 0.85rem;
    font-family: 'Courier New', Courier, monospace;
    font-size: 0.78rem;
    word-break: break-all;
    line-height: 1.5;
}
.hash-label {
    font-weight: 700;
    opacity: 0.8;
}
.chain-connector {
    text-align: center;
    padding: 0.35rem 0;
    font-size: 0.78rem;
    font-weight: 700;
    color: #0284c7;
    letter-spacing: 0.04em;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# FUNGSI INTI BLOCKCHAIN (SHA-256 & JSON)
# ==========================================
def hitung_sha256(index: int, timestamp: str, data: dict, previous_hash: str) -> str:
    """Mengonversi blok menjadi string JSON terurut lalu menghasilkan hash SHA-256 (64 karakter)."""
    blok_objek = {
        "index": index,
        "timestamp": timestamp,
        "data": data,
        "previous_hash": previous_hash
    }
    blok_string = json.dumps(blok_objek, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blok_string.encode("utf-8")).hexdigest()


def buat_genesis_block() -> dict:
    """Membuat Block 0 (Genesis Block) sebagai fondasi awal rantai."""
    index = 0
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data = {
        "info": "Genesis Block – Inisialisasi Buku Besar KasChain"
    }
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
    """Menambahkan blok baru yang terhubung secara kriptografis ke blok sebelumnya."""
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
    """Memvalidasi seluruh blok dan mengembalikan daftar indeks blok yang bermasalah."""
    blok_rusak = set()
    pesan_error = ""

    for i in range(len(rantai)):
        blok = rantai[i]
        hash_hitung_ulang = hitung_sha256(
            blok["index"],
            blok["timestamp"],
            blok["data"],
            blok["previous_hash"]
        )

        if blok["current_hash"] != hash_hitung_ulang:
            blok_rusak.add(i)
            if not pesan_error:
                pesan_error = f"Manipulasi terdeteksi pada BLOCK {blok['index']}! Hash aktual tidak sesuai dengan isi data."

        if i > 0 and blok["previous_hash"] != rantai[i - 1]["current_hash"]:
            blok_rusak.add(i)
            if not pesan_error:
                pesan_error = f"Rantai terputus antara BLOCK {i - 1} dan BLOCK {i}!"

    if blok_rusak:
        return False, pesan_error, blok_rusak
    return True, "Terverifikasi Aman: Seluruh blok asli & rantai hash terhubung sempurna.", set()


def format_rupiah(nominal: int) -> str:
    return f"Rp{nominal:,.0f}".replace(",", ".")


# Inisialisasi State
if "blockchain" not in st.session_state:
    st.session_state.blockchain = [buat_genesis_block()]


# ==========================================
# HEADER BANNER & KPI DASHBOARD
# ==========================================
st.markdown("""
<div class="hero-banner">
<div class="hero-badge">● SHA-256 CRYPTOGRAPHIC LEDGER ACTIVE</div>
<h1 class="hero-title">⛓️ KasChain – Blockchain Explorer</h1>
<p class="hero-subtitle">Sistem Pencatatan & Audit Arus Kas Transparan Berbasis Teknologi Blockchain (Python & Streamlit)</p>
</div>
""", unsafe_allow_html=True)

# Kalkulasi Saldo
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

k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f"""
<div class="kpi-card">
<div class="kpi-label">Total Blok Rantai</div>
<div class="kpi-value kpi-blue">{len(st.session_state.blockchain)} Blok</div>
</div>
""", unsafe_allow_html=True)
with k2:
    st.markdown(f"""
<div class="kpi-card">
<div class="kpi-label">Total Uang Masuk</div>
<div class="kpi-value kpi-green">{format_rupiah(total_masuk)}</div>
</div>
""", unsafe_allow_html=True)
with k3:
    st.markdown(f"""
<div class="kpi-card">
<div class="kpi-label">Total Uang Keluar</div>
<div class="kpi-value kpi-red">{format_rupiah(total_keluar)}</div>
</div>
""", unsafe_allow_html=True)
with k4:
    st.markdown(f"""
<div class="kpi-card">
<div class="kpi-label">Saldo Kas Bersih</div>
<div class="kpi-value">{format_rupiah(saldo_akhir)}</div>
</div>
""", unsafe_allow_html=True)

st.write("")

# ==========================================
# LAYOUT UTAMA (FORM KIRI | EXPLORER KANAN)
# ==========================================
kolom_kiri, kolom_kanan = st.columns([1, 1.75], gap="large")

with kolom_kiri:
    with st.container(border=True):
        st.subheader("📝 Input Transaksi Baru")
        st.caption("Setiap transaksi akan di-hash menggunakan SHA-256 dan dikunci ke dalam blok baru.")

        nomor_otomatis = f"TRX{len(st.session_state.blockchain):03d}"

        with st.form("form_transaksi", clear_on_submit=True):
            id_transaksi = st.text_input("ID Transaksi", value=nomor_otomatis, placeholder="Contoh: TRX001")
            nama_pengguna = st.text_input("Nama Pengguna", placeholder="Contoh: Andi")
            jenis_transaksi = st.selectbox("Jenis Transaksi", ["Uang Masuk", "Uang Keluar"])
            jumlah_uang = st.number_input("Jumlah Uang (Rp)", min_value=0, step=1000, value=10000)
            tanggal_transaksi = st.date_input("Tanggal Transaksi", value=date.today())
            keterangan = st.text_area("Keterangan", placeholder="Contoh: Pembelian Spidol / Kas Mingguan", height=80)

            submit = st.form_submit_button("⛏️ Tambang & Simpan Blok", use_container_width=True, type="primary")

            if submit:
                id_clean = id_transaksi.strip().upper()
                nama_clean = nama_pengguna.strip()
                ket_clean = keterangan.strip()
                id_terdaftar = [b["data"].get("id_transaksi", "") for b in st.session_state.blockchain[1:]]

                if not id_clean:
                    st.error("ID Transaksi tidak boleh kosong.")
                elif id_clean in id_terdaftar:
                    st.error(f"ID '{id_clean}' sudah digunakan. Gunakan ID lain.")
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
                    st.toast(f"Blok baru untuk {id_clean} berhasil ditambahkan!", icon="✅")
                    st.rerun()

    # Panel Kontrol & Ekspor JSON
    with st.container(border=True):
        st.markdown("**⚡ Kontrol Cepat & Ekspor**")
        c_btn1, c_btn2 = st.columns(2)
        with c_btn1:
            if st.button("📥 Contoh Soal", use_container_width=True, help="Isi otomatis dengan data contoh KasChain"):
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

        with c_btn2:
            if st.button("🔄 Reset Rantai", use_container_width=True, help="Kembalikan ke Genesis Block saja"):
                st.session_state.blockchain = [buat_genesis_block()]
                st.rerun()

        json_ledger = json.dumps(st.session_state.blockchain, indent=2, ensure_ascii=False)
        st.download_button(
            label="💾 Unduh Ledger (.JSON)",
            data=json_ledger,
            file_name="kaschain_ledger.json",
            mime="application/json",
            use_container_width=True
        )


with kolom_kanan:
    is_valid, pesan_status, indeks_rusak = cek_integritas_rantai(st.session_state.blockchain)

    if is_valid:
        st.success(f"🛡️ {pesan_status}")
    else:
        st.error(f"🚨 {pesan_status}")

    tab_explorer, tab_analisis, tab_keamanan = st.tabs([
        "⛓️ Blockchain Explorer",
        "📊 Grafik & Laporan Kas",
        "🧪 Lab Uji Keamanan"
    ])

    # TAB 1: VISUALISASI RANTAI BLOK
    with tab_explorer:
        kata_kunci = st.text_input("🔍 Cari Blok (ketik ID Transaksi, Nama, atau Keterangan)", placeholder="Kosongkan untuk menampilkan semua blok...")

        rantai_tampil = st.session_state.blockchain
        if kata_kunci.strip():
            q = kata_kunci.strip().lower()
            rantai_tampil = [
                b for b in st.session_state.blockchain
                if q in json.dumps(b).lower()
            ]

        if not rantai_tampil:
            st.warning("Tidak ada blok yang cocok dengan kata kunci pencarian.")

        for idx_list, blok in enumerate(rantai_tampil):
            idx = blok["index"]
            rusak = idx in indeks_rusak

            if idx == 0:
                kelas_kartu = "chain-card genesis"
                judul = "BLOCK 0 – Genesis Block"
                badge = '<span class="pill-genesis">GENESIS BLOCK</span>'
                isi_html = f'<div style="margin-bottom:0.8rem; font-size:0.92rem;">{html.escape(blok["data"]["info"])}</div>'
            else:
                d = blok["data"]
                id_trx = html.escape(d.get("id_transaksi", "-"))
                nama = html.escape(d.get("nama_pengguna", "-"))
                jenis = d.get("jenis_transaksi", "-")
                jumlah = format_rupiah(d.get("jumlah_uang", 0))
                tgl = html.escape(d.get("tanggal_transaksi", "-"))
                ket = html.escape(d.get("keterangan", "-"))

                kelas_kartu = "chain-card invalid" if rusak else "chain-card"
                judul = f"BLOCK {idx} – {id_trx}"
                badge = (
                    '<span class="pill-in">▲ UANG MASUK</span>'
                    if jenis == "Uang Masuk"
                    else '<span class="pill-out">▼ UANG KELUAR</span>'
                )

                isi_html = f"""
<div class="trx-grid">
<div class="trx-item"><span>Nama Pengguna</span><strong>{nama}</strong></div>
<div class="trx-item"><span>Nominal Transaksi</span><strong>{jumlah}</strong></div>
<div class="trx-item"><span>Tanggal</span><strong>{tgl}</strong></div>
<div class="trx-item"><span>Keterangan</span><strong>{ket}</strong></div>
</div>
"""

            st.markdown(f"""
<div class="{kelas_kartu}">
<div class="card-header">
<div>
<div class="block-title">{judul}</div>
<div style="font-size:0.78rem; opacity:0.7;">🕒 Timestamp: {blok['timestamp']}</div>
</div>
<div>{badge}</div>
</div>
{isi_html}
<div class="hash-box">
<div><span class="hash-label">Previous Hash :</span> {blok['previous_hash']}</div>
<div><span class="hash-label">Current Hash  :</span> {blok['current_hash']}</div>
</div>
</div>
""", unsafe_allow_html=True)

            # Tampilkan konektor rantai antarblok
            if idx_list < len(rantai_tampil) - 1:
                st.markdown('<div class="chain-connector">⬇️ TERHUBUNG VIA HASH SHA-256 ⬇️</div>', unsafe_allow_html=True)

    # TAB 2: GRAFIK & TABEL LAPORAN
    with tab_analisis:
        if len(st.session_state.blockchain) <= 1:
            st.info("Belum ada data transaksi. Tambahkan transaksi atau klik **Contoh Soal** untuk melihat grafik.")
        else:
            st.markdown("**Perbandingan Arus Kas (Uang Masuk vs Uang Keluar)**")
            df_ringkasan = pd.DataFrame({
                "Kategori": ["Uang Masuk", "Uang Keluar"],
                "Total (Rp)": [total_masuk, total_keluar]
            }).set_index("Kategori")
            st.bar_chart(df_ringkasan, color="#0284c7", height=260)

            st.markdown("**Tabel Rekapitulasi Transaksi Tercatat**")
            baris_tabel = []
            for b in st.session_state.blockchain[1:]:
                d = b["data"]
                baris_tabel.append({
                    "Block": f"#{b['index']}",
                    "ID Transaksi": d["id_transaksi"],
                    "Tanggal": d["tanggal_transaksi"],
                    "Nama": d["nama_pengguna"],
                    "Jenis": d["jenis_transaksi"],
                    "Jumlah (Rp)": d["jumlah_uang"],
                    "Keterangan": d["keterangan"],
                    "Hash (12 Digit Awal)": b["current_hash"][:12] + "..."
                })
            st.dataframe(pd.DataFrame(baris_tabel), use_container_width=True, hide_index=True)

    # TAB 3: SIMULASI MANIPULASI DATA
    with tab_keamanan:
        st.markdown("### Simulasi Uji Immutability (Anti-Manipulasi)")
        st.write(
            "Salah satu keunggulan utama blockchain adalah sifat *tamper-evident*. "
            "Jika seseorang mencoba mengubah nominal transaksi pada blok yang sudah tersimpan, "
            "hasil kalkulasi **SHA-256** akan berubah drastis dan sistem langsung mendeteksi kecurangan."
        )

        if len(st.session_state.blockchain) <= 1:
            st.warning("Tambahkan minimal 1 transaksi terlebih dahulu untuk melakukan simulasi manipulasi data.")
        else:
            with st.container(border=True):
                target_blok = st.selectbox(
                    "Pilih Blok yang Ingin Dimanipulasi",
                    options=[b["index"] for b in st.session_state.blockchain[1:]],
                    format_func=lambda x: f"BLOCK {x} ({st.session_state.blockchain[x]['data']['id_transaksi']} - {st.session_state.blockchain[x]['data']['nama_pengguna']})"
                )
                nominal_baru = st.number_input("Ubah Jumlah Uang Secara Ilegal Menjadi (Rp)", min_value=0, value=999000, step=1000)

                if st.button("⚠️ Jalankan Simulasi Manipulasi Data", type="primary"):
                    st.session_state.blockchain[target_blok]["data"]["jumlah_uang"] = int(nominal_baru)
                    st.rerun()
