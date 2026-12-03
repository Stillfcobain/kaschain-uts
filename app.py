import streamlit as st
import hashlib
import json
from datetime import datetime, date

# Konfigurasi Halaman
st.set_page_config(
    page_title="KasChain – Blockchain Explorer",
    page_icon="⛓️",
    layout="wide"
)

# ==========================================
# FUNGSI INTI BLOCKCHAIN (SHA-256 & JSON)
# ==========================================
def hitung_sha256(index: int, timestamp: str, data: dict, previous_hash: str) -> str:
    """Mengonversi atribut blok ke format JSON terurut lalu menghasilkan hash SHA-256 (64 karakter)."""
    blok_objek = {
        "index": index,
        "timestamp": timestamp,
        "data": data,
        "previous_hash": previous_hash
    }
    blok_string = json.dumps(blok_objek, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(blok_string.encode("utf-8")).hexdigest()


def buat_genesis_block() -> dict:
    """Membuat Block 0 (Genesis Block) sebagai blok pertama dalam rantai."""
    index = 0
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data = {
        "info": "Genesis Block – Inisialisasi Sistem KasChain"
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
    """Menambahkan blok transaksi baru yang terhubung dengan hash blok sebelumnya."""
    rantai = st.session_state.blockchain
    blok_sebelumnya = rantai[-1]

    index = len(rantai)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    previous_hash = blok_sebelumnya["current_hash"]
    current_hash = hitung_sha256(index, timestamp, data_transaksi, previous_hash)

    blok_baru = {
        "index": index,
        "timestamp": timestamp,
        "data": data_transaksi,
        "previous_hash": previous_hash,
        "current_hash": current_hash
    }
    rantai.append(blok_baru)


def validasi_rantai(rantai: list) -> tuple[bool, str]:
    """Memeriksa integritas seluruh blok dari Genesis Block hingga blok terakhir."""
    for i in range(len(rantai)):
        blok = rantai[i]
        hash_ulang = hitung_sha256(
            blok["index"],
            blok["timestamp"],
            blok["data"],
            blok["previous_hash"]
        )

        # Cek apakah isi blok diubah sehingga hash tidak cocok
        if blok["current_hash"] != hash_ulang:
            return False, f"ALERT: Data pada BLOCK {blok['index']} telah dimodifikasi! Hash tidak cocok."

        # Cek keterhubungan dengan blok sebelumnya
        if i > 0:
            blok_prev = rantai[i - 1]
            if blok["previous_hash"] != blok_prev["current_hash"]:
                return False, f"ALERT: Rantai terputus antara BLOCK {blok_prev['index']} dan BLOCK {blok['index']}!"

    return True, "Valid: Seluruh blok terverifikasi asli dan rantai blockchain terhubung dengan aman."


def format_rupiah(nominal: int) -> str:
    return f"Rp{nominal:,.0f}".replace(",", ".")


# Inisialisasi State Blockchain
if "blockchain" not in st.session_state:
    st.session_state.blockchain = [buat_genesis_block()]


# ==========================================
# ANTARMUKA APLIKASI (STREAMLIT UI)
# ==========================================
st.title("⛓️ KasChain – Blockchain Explorer")
st.caption("Aplikasi Pencatatan Arus Kas Berbasis Blockchain & Algoritma SHA-256")

# Hitung Ringkasan Kas
total_masuk = 0
total_keluar = 0
for b in st.session_state.blockchain[1:]:
    d = b["data"]
    if d.get("jenis_transaksi") == "Uang Masuk":
        total_masuk += d.get("jumlah_uang", 0)
    elif d.get("jenis_transaksi") == "Uang Keluar":
        total_keluar += d.get("jumlah_uang", 0)
saldo_akhir = total_masuk - total_keluar

# Kartu Metrik Ringkasan
col_m1, col_m2, col_m3, col_m4 = st.columns(4)
col_m1.metric("Total Blok", f"{len(st.session_state.blockchain)} Blok")
col_m2.metric("Total Uang Masuk", format_rupiah(total_masuk))
col_m3.metric("Total Uang Keluar", format_rupiah(total_keluar))
col_m4.metric("Saldo Kas Saat Ini", format_rupiah(saldo_akhir))

st.divider()

# Tata Letak 2 Kolom: Kiri (Form Input), Kanan (Explorer Rantai Blok)
kolom_form, kolom_explorer = st.columns([1, 1.6], gap="large")

with kolom_form:
    st.subheader("📝 Form Input Transaksi")

    nomor_otomatis = f"TRX{len(st.session_state.blockchain):03d}"

    with st.form("form_transaksi", clear_on_submit=True):
        id_transaksi = st.text_input("ID Transaksi", value=nomor_otomatis, placeholder="Contoh: TRX001")
        nama_pengguna = st.text_input("Nama Pengguna", placeholder="Contoh: Andi")
        jenis_transaksi = st.selectbox("Jenis Transaksi", ["Uang Masuk", "Uang Keluar"])
        jumlah_uang = st.number_input("Jumlah Uang (Rp)", min_value=0, step=1000, value=10000)
        tanggal_transaksi = st.date_input("Tanggal Transaksi", value=date.today())
        keterangan = st.text_area("Keterangan", placeholder="Contoh: Kas mingguan / Pembelian Spidol")

        submit_btn = st.form_submit_button("⛏️ Proses & Simpan ke Blok", use_container_width=True, type="primary")

        if submit_btn:
            # Pemeriksaan / Validasi Input
            id_bersih = id_transaksi.strip().upper()
            nama_bersih = nama_pengguna.strip()
            ket_bersih = keterangan.strip()

            daftar_id_ada = [
                b["data"].get("id_transaksi", "")
                for b in st.session_state.blockchain[1:]
            ]

            if not id_bersih:
                st.error("❌ ID Transaksi wajib diisi!")
            elif id_bersih in daftar_id_ada:
                st.error(f"❌ ID Transaksi '{id_bersih}' sudah tercatat di blockchain. Gunakan ID lain!")
            elif not nama_bersih:
                st.error("❌ Nama Pengguna wajib diisi!")
            elif jumlah_uang <= 0:
                st.error("❌ Jumlah Uang harus lebih besar dari Rp0!")
            elif not ket_bersih:
                st.error("❌ Keterangan transaksi wajib diisi!")
            else:
                data_baru = {
                    "id_transaksi": id_bersih,
                    "nama_pengguna": nama_bersih,
                    "jenis_transaksi": jenis_transaksi,
                    "jumlah_uang": int(jumlah_uang),
                    "tanggal_transaksi": str(tanggal_transaksi),
                    "keterangan": ket_bersih
                }
                tambah_blok_baru(data_baru)
                st.success(f"✅ Transaksi {id_bersih} berhasil di-hash dan ditambahkan sebagai BLOCK {len(st.session_state.blockchain)-1}!")
                st.rerun()

    # Tombol Utilitas untuk Demo / Pengujian
    st.markdown("---")
    st.markdown("**Simulasi Cepat:**")
    col_btn1, col_btn2 = st.columns(2)

    with col_btn1:
        if st.button("📥 Muat Contoh Soal", use_container_width=True):
            st.session_state.blockchain = [buat_genesis_block()]
            contoh_data = [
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
            for item in contoh_data:
                tambah_blok_baru(item)
            st.rerun()

    with col_btn2:
        if st.button("🔄 Reset Blockchain", use_container_width=True):
            st.session_state.blockchain = [buat_genesis_block()]
            st.rerun()

with kolom_explorer:
    st.subheader("🔗 Rantai Blok (Blockchain Explorer)")

    # Status Validasi Rantai
    is_valid, pesan_validasi = validasi_rantai(st.session_state.blockchain)
    if is_valid:
        st.success(f"🛡️ {pesan_validasi}")
    else:
        st.error(f"🚨 {pesan_validasi}")

    # Tampilkan Setiap Blok
    for blok in st.session_state.blockchain:
        if blok["index"] == 0:
            judul_blok = "BLOCK 0 – Genesis Block"
        else:
            id_trx = blok["data"].get("id_transaksi", "-")
            judul_blok = f"BLOCK {blok['index']} – {id_trx}"

        with st.container(border=True):
            st.markdown(f"### {judul_blok}")
            st.caption(f"🕒 Timestamp: {blok['timestamp']}")

            if blok["index"] == 0:
                st.info(blok["data"]["info"])
            else:
                d = blok["data"]
                c1, c2 = st.columns(2)
                c1.write(f"**Nama:** {d['nama_pengguna']}")
                c1.write(f"**Transaksi:** {d['jenis_transaksi']}")
                c1.write(f"**Jumlah:** {format_rupiah(d['jumlah_uang'])}")
                c2.write(f"**Tanggal:** {d['tanggal_transaksi']}")
                c2.write(f"**Keterangan:** {d['keterangan']}")

            st.text(f"Previous Hash : {blok['previous_hash']}")
            st.text(f"Current Hash  : {blok['current_hash']}")

    # Fitur Uji Coba Manipulasi Data (Membuktikan Sifat Avalanche SHA-256)
    if len(st.session_state.blockchain) > 1:
        with st.expander("🧪 Uji Keamanan: Simulasi Manipulasi Data Blok"):
            st.write("Ubah nominal pada salah satu blok tanpa menghitung ulang rantai untuk membuktikan bahwa **Current Hash** akan berubah dan merusak validasi rantai:")
            pilih_index = st.selectbox(
                "Pilih Nomor Blok yang Ingin Diubah",
                options=[b["index"] for b in st.session_state.blockchain[1:]]
            )
            nominal_palsu = st.number_input("Ubah Jumlah Uang Menjadi (Rp)", min_value=0, value=999999, step=1000)
            if st.button("⚠️ Ubah Data Blok Secara Paksa"):
                st.session_state.blockchain[pilih_index]["data"]["jumlah_uang"] = int(nominal_palsu)
                st.rerun()
