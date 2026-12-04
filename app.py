import hashlib
import json
import os
import re
from datetime import date, timedelta

import pandas as pd
import streamlit as st

st.set_page_config(page_title="KasChain", layout="wide")

DATA_FILE = "kaschain_data.json"
GENESIS_PREV = "0" * 64
JENIS = ["Uang Masuk", "Uang Keluar"]


# ---------------------------------------------------------------
# Fungsi dasar: hash, blok, penyimpanan
# ---------------------------------------------------------------
def sha(teks):
    return hashlib.sha256(teks.encode()).hexdigest()


def hitung_hash(b):
    payload = {
        k: b[k]
        for k in ("index", "id", "nama", "jenis", "jumlah", "tanggal", "keterangan", "prev_hash")
    }
    return sha(json.dumps(payload, sort_keys=True, ensure_ascii=False))


def buat_blok(index, id_trx, nama, jenis, jumlah, tanggal, keterangan, prev_hash):
    b = {
        "index": index,
        "id": id_trx,
        "nama": nama,
        "jenis": jenis,
        "jumlah": int(jumlah),
        "tanggal": tanggal,
        "keterangan": keterangan,
        "prev_hash": prev_hash,
    }
    b["hash"] = hitung_hash(b)
    return b


def blok_genesis():
    return buat_blok(0, "GENESIS", "Sistem", "Genesis", 0, date.today().isoformat(),
                     "Blok awal", GENESIS_PREV)


def simpan_data(chain):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(chain, f, indent=2, ensure_ascii=False)
    except OSError:
        pass


def muat_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list) and data:
                return data
        except (OSError, json.JSONDecodeError):
            pass
    chain = [blok_genesis()]
    simpan_data(chain)
    return chain


def id_berikutnya(chain):
    return f"TRX{len(chain):03d}"


def validasi(chain):
    """Mengembalikan (valid, nomor_blok_bermasalah, alasan)."""
    for i, b in enumerate(chain):
        if hitung_hash(b) != b["hash"]:
            return False, i, "isi data tidak cocok dengan hash"
        if i == 0:
            if b["prev_hash"] != GENESIS_PREV:
                return False, i, "hash awal tidak sesuai"
        elif b["prev_hash"] != chain[i - 1]["hash"]:
            return False, i, "hubungan dengan blok sebelumnya terputus"
    return True, None, None


def rp(n):
    return "Rp" + f"{int(n):,}".replace(",", ".")


def pendek(h):
    return h[:12] + "..." + h[-6:]


# ---------------------------------------------------------------
# Akun pengguna: daftar dan masuk
# ---------------------------------------------------------------
USERS_FILE = "kaschain_users.json"
KODE_BENDAHARA = "KAS2026"  # kode rahasia untuk mendaftar sebagai Bendahara


def hash_password(password, salt_hex):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), 100_000
    ).hex()


def buat_akun(nama, password, role):
    salt = os.urandom(16).hex()
    return {"nama": nama, "role": role, "salt": salt, "hash": hash_password(password, salt)}


def simpan_users(users):
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users, f, indent=2, ensure_ascii=False)
    except OSError:
        pass


def muat_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and data:
                return data
        except (OSError, json.JSONDecodeError):
            pass
    users = {
        "bendahara": buat_akun("Bendahara Contoh", "bendahara123", "Bendahara"),
        "anggota": buat_akun("Anggota Contoh", "anggota123", "Anggota"),
    }
    simpan_users(users)
    return users


def cb_masuk():
    username = st.session_state.m_user.strip().lower()
    password = st.session_state.m_pass
    akun = muat_users().get(username)
    if akun and hash_password(password, akun["salt"]) == akun["hash"]:
        st.session_state.login = {"username": username, "nama": akun["nama"], "role": akun["role"]}
    else:
        st.session_state.pesan_masuk = ("error", "Username atau password salah.")


def cb_daftar():
    username = st.session_state.d_user.strip().lower()
    nama = st.session_state.d_nama.strip()
    pw = st.session_state.d_pass
    pw2 = st.session_state.d_pass2
    role = st.session_state.d_role
    kode = st.session_state.get("d_kode", "").strip()
    users = muat_users()

    if not re.fullmatch(r"[a-z0-9_]{4,20}", username):
        pesan = "Username 4 sampai 20 karakter, hanya huruf, angka, dan garis bawah."
    elif username in users:
        pesan = "Username sudah dipakai. Pilih username lain."
    elif not nama:
        pesan = "Nama lengkap wajib diisi."
    elif len(pw) < 6:
        pesan = "Password minimal 6 karakter."
    elif pw != pw2:
        pesan = "Konfirmasi password tidak sama."
    elif role == "Bendahara" and kode != KODE_BENDAHARA:
        pesan = "Kode Bendahara salah."
    else:
        users[username] = buat_akun(nama, pw, role)
        simpan_users(users)
        for k, v in (("d_user", ""), ("d_nama", ""), ("d_pass", ""), ("d_pass2", ""),
                     ("d_kode", ""), ("d_role", "Anggota")):
            st.session_state[k] = v
        st.session_state.pesan_daftar = ("success", "Akun berhasil dibuat. Silakan masuk pada tab Masuk.")
        return
    st.session_state.pesan_daftar = ("error", pesan)


def tampilkan_pesan(kunci):
    pesan = st.session_state.pop(kunci, None)
    if pesan:
        if pesan[0] == "success":
            st.success(pesan[1])
        else:
            st.error(pesan[1])


muat_users()  # memastikan file akun ada

if "login" not in st.session_state:
    st.session_state.login = None

if st.session_state.login is None:
    st.markdown("### KasChain")
    st.caption("Sistem pencatatan kas dengan rantai hash SHA-256")
    tab_masuk, tab_daftar = st.tabs(["Masuk", "Daftar Akun"])

    with tab_masuk:
        with st.form("form_masuk"):
            st.text_input("Username", key="m_user")
            st.text_input("Password", type="password", key="m_pass")
            st.form_submit_button("Masuk", type="primary", on_click=cb_masuk)
        tampilkan_pesan("pesan_masuk")

    with tab_daftar:
        st.text_input("Username", key="d_user", placeholder="Contoh: rizky_01")
        st.text_input("Nama Lengkap", key="d_nama")
        st.text_input("Password", type="password", key="d_pass")
        st.text_input("Konfirmasi Password", type="password", key="d_pass2")
        st.radio("Peran", ["Anggota", "Bendahara"], key="d_role", horizontal=True)
        if st.session_state.d_role == "Bendahara":
            st.text_input("Kode Bendahara", type="password", key="d_kode")
        st.button("Daftar", type="primary", on_click=cb_daftar)
        tampilkan_pesan("pesan_daftar")
    st.stop()

user = st.session_state.login
is_bendahara = user["role"] == "Bendahara"


# ---------------------------------------------------------------
# Callback aksi (dijalankan sebelum halaman dimuat ulang)
# ---------------------------------------------------------------
def cb_simpan():
    nama = st.session_state.f_nama.strip()
    keterangan = st.session_state.f_ket.strip()
    jumlah = int(st.session_state.f_jumlah)
    if not nama:
        st.session_state.pesan = ("error", "Nama pengguna wajib diisi.")
        return
    if jumlah <= 0:
        st.session_state.pesan = ("error", "Jumlah harus lebih dari 0.")
        return
    if not keterangan:
        st.session_state.pesan = ("error", "Keterangan wajib diisi.")
        return
    chain = muat_data()
    blok = buat_blok(
        len(chain), id_berikutnya(chain), nama, st.session_state.f_jenis, jumlah,
        st.session_state.f_tanggal.isoformat(), keterangan, chain[-1]["hash"],
    )
    chain.append(blok)
    simpan_data(chain)
    st.session_state.f_nama = ""
    st.session_state.f_ket = ""
    st.session_state.f_jumlah = 0
    st.session_state.pesan = ("success", f"Transaksi {blok['id']} tersimpan sebagai blok #{blok['index']}.")


CONTOH = [
    ("Rizky Pratama", "Uang Masuk", 50000, 28, "Iuran anggota bulan November"),
    ("Siti Aisyah", "Uang Masuk", 50000, 27, "Iuran anggota bulan November"),
    ("Dimas Saputra", "Uang Masuk", 150000, 25, "Donasi kegiatan bakti sosial"),
    ("Bendahara", "Uang Keluar", 85000, 21, "Pembelian konsumsi rapat"),
    ("Nadia Putri", "Uang Masuk", 50000, 18, "Iuran anggota bulan November"),
    ("Bendahara", "Uang Keluar", 120000, 14, "Cetak spanduk kegiatan"),
    ("Fajar Hidayat", "Uang Masuk", 200000, 10, "Donasi alumni"),
    ("Bendahara", "Uang Keluar", 45000, 5, "Pembelian alat tulis"),
]


def cb_contoh():
    chain = muat_data()
    for nama, jenis, jumlah, hari_lalu, ket in CONTOH:
        tgl = (date.today() - timedelta(days=hari_lalu)).isoformat()
        chain.append(buat_blok(len(chain), id_berikutnya(chain), nama, jenis, jumlah,
                               tgl, ket, chain[-1]["hash"]))
    simpan_data(chain)


def cb_reset():
    simpan_data([blok_genesis()])
    st.session_state.konfirmasi_reset = False


def cb_ubah(idx):
    chain = muat_data()
    baru = int(st.session_state[f"uji_nominal_{idx}"])
    b = chain[idx]
    if "jumlah_asli" not in b:
        b["jumlah_asli"] = b["jumlah"]
    b["jumlah"] = baru
    simpan_data(chain)


def cb_pulih():
    chain = muat_data()
    for b in chain:
        if "jumlah_asli" in b:
            b["jumlah"] = b.pop("jumlah_asli")
    simpan_data(chain)
    for k in [k for k in st.session_state.keys() if k.startswith("uji_nominal_")]:
        del st.session_state[k]


# ---------------------------------------------------------------
# Data
# ---------------------------------------------------------------
chain = muat_data()
transaksi = [b for b in chain if b["jenis"] in JENIS]
total_masuk = sum(b["jumlah"] for b in transaksi if b["jenis"] == "Uang Masuk")
total_keluar = sum(b["jumlah"] for b in transaksi if b["jenis"] == "Uang Keluar")
valid, blok_rusak, alasan = validasi(chain)

# ---------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------
with st.sidebar:
    st.markdown("### KasChain")
    st.write(f"Masuk sebagai: **{user['nama']}** ({user['role']})")
    if st.button("Keluar"):
        st.session_state.login = None
        st.rerun()
    st.divider()
    st.markdown("**Data & Ekspor**")
    st.download_button(
        "Unduh Data (JSON)",
        data=json.dumps(chain, indent=2, ensure_ascii=False),
        file_name="kaschain.json",
        mime="application/json",
    )
    if is_bendahara:
        st.button("Isi Data Contoh", on_click=cb_contoh)
        st.checkbox("Saya yakin ingin menghapus semua data", key="konfirmasi_reset")
        st.button("Reset Data", on_click=cb_reset,
                  disabled=not st.session_state.get("konfirmasi_reset", False))

# ---------------------------------------------------------------
# Header, ringkasan, status
# ---------------------------------------------------------------
st.markdown("### KasChain")
st.caption("Sistem pencatatan kas dengan rantai hash SHA-256")
st.divider()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Jumlah Blok", len(chain), help="Termasuk blok awal")
m2.metric("Total Kas Masuk", rp(total_masuk))
m3.metric("Total Pengeluaran", rp(total_keluar))
m4.metric("Saldo", rp(total_masuk - total_keluar))

if valid:
    st.success("Status rantai: valid. Seluruh blok lolos verifikasi SHA-256.")
else:
    st.error(f"Status rantai: tidak valid. Perubahan terdeteksi pada blok #{blok_rusak} ({alasan}).")


# ---------------------------------------------------------------
# Form input (khusus Bendahara)
# ---------------------------------------------------------------
def render_form():
    st.session_state.setdefault("f_nama", "")
    st.session_state.setdefault("f_ket", "")
    st.session_state.setdefault("f_jumlah", 0)
    st.session_state.setdefault("f_tanggal", date.today())

    st.subheader("Input Transaksi")
    st.caption("Isi formulir transaksi. Sistem memvalidasi input sebelum membentuk blok baru.")
    st.text_input("ID Transaksi", value=id_berikutnya(chain), disabled=True)
    st.text_input("Nama Pengguna", key="f_nama", placeholder="Contoh: Andi")
    c1, c2 = st.columns(2)
    c1.selectbox("Jenis Transaksi", JENIS, key="f_jenis")
    c2.number_input("Jumlah (Rp)", min_value=0, step=1000, key="f_jumlah")
    st.date_input("Tanggal Transaksi", key="f_tanggal")
    st.text_input("Keterangan", key="f_ket", placeholder="Contoh: Setoran kas / Pembelian spidol")

    preview = buat_blok(
        len(chain), id_berikutnya(chain), st.session_state.f_nama.strip(),
        st.session_state.f_jenis, st.session_state.f_jumlah,
        st.session_state.f_tanggal.isoformat(), st.session_state.f_ket.strip(),
        chain[-1]["hash"],
    )
    st.caption(f"Hash blok #{preview['index']} (SHA-256), berubah otomatis saat data diisi")
    st.code(preview["hash"], language=None)

    st.button("Simpan Transaksi", type="primary", on_click=cb_simpan)

    pesan = st.session_state.pop("pesan", None)
    if pesan:
        if pesan[0] == "success":
            st.success(pesan[1])
        else:
            st.error(pesan[1])


# ---------------------------------------------------------------
# Tab
# ---------------------------------------------------------------
def tab_rantai():
    baris = []
    for i, b in enumerate(chain):
        ok = hitung_hash(b) == b["hash"] and (
            b["prev_hash"] == (GENESIS_PREV if i == 0 else chain[i - 1]["hash"])
        )
        baris.append({
            "Blok": i,
            "ID": b["id"],
            "Tanggal": b["tanggal"],
            "Nama": b["nama"],
            "Jenis": b["jenis"],
            "Jumlah": rp(b["jumlah"]) if b["jenis"] in JENIS else "-",
            "Keterangan": b["keterangan"],
            "Hash Sebelumnya": pendek(b["prev_hash"]),
            "Hash Blok": pendek(b["hash"]),
            "Status": "Valid" if ok else "Rusak",
        })
    st.dataframe(pd.DataFrame(baris), hide_index=True)

    st.markdown("**Detail hash lengkap**")
    i = st.selectbox(
        "Pilih blok",
        options=list(range(len(chain))),
        format_func=lambda x: f"Blok #{x} - {chain[x]['id']}",
        key="detail_blok",
    )
    st.caption("Hash sebelumnya")
    st.code(chain[i]["prev_hash"], language=None)
    st.caption("Hash blok")
    st.code(chain[i]["hash"], language=None)


def tab_laporan():
    if not transaksi:
        st.info("Belum ada transaksi.")
        return
    df = pd.DataFrame(transaksi)
    df["tanggal"] = pd.to_datetime(df["tanggal"])

    st.markdown("**Kas masuk dan keluar per tanggal**")
    harian = df.pivot_table(index="tanggal", columns="jenis", values="jumlah",
                            aggfunc="sum", fill_value=0)
    st.bar_chart(harian)

    st.markdown("**Perkembangan saldo**")
    df = df.sort_values("index")
    df["saldo"] = df.apply(lambda r: r["jumlah"] if r["jenis"] == "Uang Masuk" else -r["jumlah"],
                           axis=1).cumsum()
    st.line_chart(df.set_index("index")["saldo"])

    st.markdown("**Rekap transaksi**")
    rekap = df[["id", "tanggal", "nama", "jenis", "jumlah", "keterangan"]].copy()
    rekap["tanggal"] = rekap["tanggal"].dt.strftime("%Y-%m-%d")
    rekap["jumlah"] = rekap["jumlah"].apply(rp)
    rekap.columns = ["ID", "Tanggal", "Nama", "Jenis", "Jumlah", "Keterangan"]
    st.dataframe(rekap, hide_index=True)


def tab_uji():
    st.subheader("Uji Perubahan Data")
    st.write(
        "Ubah nominal salah satu blok untuk melihat bagaimana hash berubah "
        "dan rantai terdeteksi tidak valid."
    )
    if not transaksi:
        st.info("Minimal harus ada 1 blok transaksi untuk melakukan pengujian.")
        return

    idx = st.selectbox(
        "Pilih blok",
        options=[b["index"] for b in transaksi],
        format_func=lambda x: f"Blok #{x} - {chain[x]['id']} ({rp(chain[x]['jumlah'])})",
        key="uji_blok",
    )
    b = chain[idx]
    baru = st.number_input("Nominal baru (Rp)", min_value=0, step=1000,
                           value=int(b["jumlah"]), key=f"uji_nominal_{idx}")

    hash_baru = hitung_hash({**b, "jumlah": int(baru)})
    st.caption("Hash tersimpan pada blok")
    st.code(b["hash"], language=None)
    st.caption("Hash jika dihitung ulang dengan nominal baru")
    st.code(hash_baru, language=None)
    selisih = sum(1 for x, y in zip(b["hash"], hash_baru) if x != y)
    st.write(f"Karakter hash yang berbeda: {selisih} dari 64")

    c1, c2 = st.columns(2)
    c1.button("Terapkan Perubahan Data", on_click=cb_ubah, args=(idx,))
    c2.button("Pulihkan Data Asli", on_click=cb_pulih)
    if any("jumlah_asli" in x for x in chain):
        st.warning("Ada data yang sedang diubah. Status rantai di atas akan menunjukkan blok yang rusak.")


def render_main():
    nama_tab = ["Rantai Blok", "Laporan Keuangan"]
    if is_bendahara:
        nama_tab.append("Uji Integritas")
    tabs = st.tabs(nama_tab)
    with tabs[0]:
        tab_rantai()
    with tabs[1]:
        tab_laporan()
    if is_bendahara:
        with tabs[2]:
            tab_uji()


if is_bendahara:
    kol_form, kol_utama = st.columns([1, 2])
    with kol_form:
        render_form()
    with kol_utama:
        render_main()
else:
    render_main()
