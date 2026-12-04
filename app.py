import hashlib
import html
import json
import os
import re
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import streamlit as st

from blockchain import (
    GENESIS_PREV, JENIS, blok_genesis, buat_data_transaksi, cek_blok, hari_ini,
    ratakan, tambah_blok, validasi, validasi_input, waktu_sekarang,
)
from blockchain import sha256 as sha
from blockchain import hitung_hash, buat_blok

st.set_page_config(page_title="KasChain", layout="wide")

# ---------------------------------------------------------------
# Tampilan (CSS)
# ---------------------------------------------------------------
CSS = """
<style>
[data-testid="stToolbar"], [data-testid="stDecoration"], #MainMenu, footer {display: none !important;}
[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1280px;}
html, body, [class*="css"] {font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;}

section[data-testid="stSidebar"] {background: #0F2A43;}
section[data-testid="stSidebar"] * {color: #E6EEF5;}
section[data-testid="stSidebar"] button {background: transparent; border: 1px solid #3F5F7F;}
section[data-testid="stSidebar"] hr {border-color: #274A68;}
section[data-testid="stSidebar"] [role="radiogroup"] label {padding: 7px 10px; border-radius: 6px; width: 100%;}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {background: #1B4468;}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background: #1F5C8F;}
.brand {font-size: 22px; font-weight: 700; color: #FFFFFF; letter-spacing: -0.01em;}
.brand-sub {font-size: 12px; color: #9FB7CC; margin-bottom: 14px;}
.user-card {background: #153B5C; border-radius: 8px; padding: 10px 12px; margin-bottom: 14px; font-size: 13px;}
.user-card .nm {font-weight: 600; font-size: 14px;}
.user-card .rl {color: #9FB7CC; font-size: 12px;}

.hal-judul {font-size: 26px; font-weight: 700; color: #1F2933; letter-spacing: -0.01em;}
.hal-sub {font-size: 14px; color: #6B7785; margin-bottom: 18px;}

button[kind="primary"], [data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"] {
    background-color: #1F4E79 !important; border-color: #1F4E79 !important; color: #FFFFFF !important;}
button[kind="primary"]:hover, [data-testid="stBaseButton-primary"]:hover,
[data-testid="stBaseButton-primaryFormSubmit"]:hover {background-color: #173B5C !important;}

.kartu {background: #FFFFFF; border: 1px solid #E1E6EC; border-radius: 8px; padding: 14px 18px; margin-bottom: 14px;}
.kartu .lbl {font-size: 12px; color: #6B7785; text-transform: uppercase; letter-spacing: 0.04em;}
.kartu .val {font-size: 26px; font-weight: 600; color: #1F2933; margin-top: 4px;}
.kartu .val.kecil {font-size: 15px; font-family: Consolas, monospace; margin-top: 10px;}
.kartu .ket {font-size: 12px; color: #6B7785; margin-top: 2px;}
.kartu.biru {border-left: 4px solid #1F4E79;}
.kartu.ok {border-left: 4px solid #2E7D32;}
.kartu.bad {border-left: 4px solid #C62828;}

.rantai {display: flex; overflow-x: auto; padding: 6px 2px 16px;}
.blok {min-width: 220px; max-width: 220px; background: #FFFFFF; border: 1px solid #D5DBE1;
       border-top: 4px solid #2E7D32; border-radius: 6px; padding: 10px 12px; font-size: 12px; color: #1F2933;}
.blok.bad {border-top-color: #C62828;}
.blok .jud {font-weight: 600; font-size: 13px;}
.blok .sub {color: #6B7785; margin-bottom: 6px;}
.blok .lb {color: #6B7785; margin-top: 6px; font-size: 11px;}
.blok code {font-size: 11px; word-break: break-all; color: #1F2933; background: #F4F6F8; padding: 1px 4px;}
.panah {align-self: center; padding: 0 8px; color: #8A97A5; font-size: 20px;}
.login-judul {font-size: 32px; font-weight: 700; color: #1F2933; letter-spacing: -0.01em;}
.login-sub {font-size: 14px; color: #6B7785; margin-bottom: 18px;}

.topbrand {font-size: 24px; font-weight: 700; color: #1F4E79; letter-spacing: -0.01em;}
.topbrand span {font-size: 12px; font-weight: 400; color: #6B7785; margin-left: 10px;}
.topuser {text-align: right; font-size: 13px; color: #1F2933; line-height: 1.35;}
div[data-testid="stRadio"] [role="radiogroup"] {gap: 8px; flex-wrap: wrap;}
div[data-testid="stRadio"] [role="radiogroup"] > label {background: #FFFFFF; border: 1px solid #D5DBE1;
    border-radius: 999px; padding: 5px 14px; margin: 0;}
div[data-testid="stRadio"] [role="radiogroup"] > label:hover {border-color: #1F4E79;}
div[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) {background: #1F4E79; border-color: #1F4E79;}
div[data-testid="stRadio"] [role="radiogroup"] > label:has(input:checked) * {color: #FFFFFF;}

.ex {background: #FFFFFF; border: 1px solid #D5DBE1; border-left: 4px solid #2E7D32; border-radius: 6px;
     padding: 12px 16px; margin-bottom: 10px; color: #1F2933;}
.ex.bad {border-left-color: #C62828;}
.ex h4 {margin: 0 0 6px; font-size: 15px;}
.ex .row {font-size: 13px; margin: 3px 0;}
.ex code {word-break: break-all; font-size: 12px; background: #F4F6F8; padding: 1px 5px;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# ---------------------------------------------------------------
# Konstanta
# ---------------------------------------------------------------
DATA_FILE = "kaschain_blockchain.json"
USERS_FILE = "kaschain_users.json"
LOG_FILE = "kaschain_log.json"
KODE_BENDAHARA = "KAS2026"  # kode rahasia untuk mendaftar sebagai Bendahara


# ---------------------------------------------------------------
# Fungsi umum
# ---------------------------------------------------------------
def baca_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError):
            pass
    return default


def tulis_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except OSError:
        pass


def rp(n):
    return "Rp" + f"{int(n):,}".replace(",", ".")


def pendek(h):
    return h[:12] + "..." + h[-6:]


def catat(pengguna, aksi):
    log = baca_json(LOG_FILE, [])
    log.append({"waktu": waktu_sekarang(), "pengguna": pengguna, "aksi": aksi})
    tulis_json(LOG_FILE, log[-300:])


def tampilkan_pesan(kunci):
    pesan = st.session_state.pop(kunci, None)
    if pesan:
        if pesan[0] == "success":
            st.success(pesan[1])
        else:
            st.error(pesan[1])


def judul(teks, sub=""):
    st.markdown(
        f'<div class="hal-judul">{html.escape(teks)}</div><div class="hal-sub">{html.escape(sub)}</div>',
        unsafe_allow_html=True,
    )


def kartu(label, nilai, ket="", warna="", kecil=False):
    kelas_val = "val kecil" if kecil else "val"
    st.markdown(
        f'<div class="kartu {warna}"><div class="lbl">{html.escape(label)}</div>'
        f'<div class="{kelas_val}">{html.escape(str(nilai))}</div>'
        f'<div class="ket">{html.escape(ket)}</div></div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------
# Blockchain: hash, blok, validasi
# ---------------------------------------------------------------
def simpan_data(chain):
    tulis_json(DATA_FILE, chain)


def muat_data():
    data = baca_json(DATA_FILE, None)
    if isinstance(data, list) and data and isinstance(data[0], dict) and "data" in data[0]:
        return data
    chain = [blok_genesis()]
    simpan_data(chain)
    return chain


def id_berikutnya(chain):
    return f"TRX{len(chain):03d}"


# ---------------------------------------------------------------
# Akun pengguna
# ---------------------------------------------------------------
def hash_password(password, salt_hex):
    return hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt_hex), 100_000
    ).hex()


def buat_akun(nama, password, role):
    salt = os.urandom(16).hex()
    return {"nama": nama, "role": role, "salt": salt, "hash": hash_password(password, salt)}


def simpan_users(users):
    tulis_json(USERS_FILE, users)


def muat_users():
    data = baca_json(USERS_FILE, None)
    if isinstance(data, dict) and data:
        return data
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
        catat(username, "Masuk ke sistem")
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
        catat(username, f"Mendaftar akun baru ({role})")
        for k, v in (("d_user", ""), ("d_nama", ""), ("d_pass", ""), ("d_pass2", ""),
                     ("d_kode", ""), ("d_role", "Anggota")):
            st.session_state[k] = v
        st.session_state.pesan_daftar = ("success", "Akun berhasil dibuat. Silakan masuk pada tab Masuk.")
        return
    st.session_state.pesan_daftar = ("error", pesan)


def cb_keluar():
    if st.session_state.get("login"):
        catat(st.session_state.login["username"], "Keluar dari sistem")
    st.session_state.login = None
    st.session_state.pop("menu", None)


# ---------------------------------------------------------------
# Halaman login
# ---------------------------------------------------------------
muat_users()  # memastikan file akun ada

if "login" not in st.session_state:
    st.session_state.login = None

CSS_LOGIN = """
<style>
.stApp {background-color: #E8EDF3;
    background-image: linear-gradient(rgba(31,78,121,0.07) 1px, transparent 1px),
                      linear-gradient(90deg, rgba(31,78,121,0.07) 1px, transparent 1px);
    background-size: 34px 34px;}
.block-container {max-width: 1020px; padding-top: 4.5rem;}
[data-testid="stTabs"] {background: #FFFFFF; border: 1px solid #D5DBE1; border-radius: 14px;
    padding: 18px 24px 22px; box-shadow: 0 8px 28px rgba(15,42,67,0.12);}
[data-testid="stForm"] {border: none; padding: 0;}
[data-testid="stHorizontalBlock"] {align-items: center;}
.hero {background: linear-gradient(160deg, #0F2A43 0%, #184469 100%); border-radius: 14px;
    padding: 34px 32px; color: #E6EEF5; min-height: 420px; position: relative; overflow: hidden;
    box-shadow: 0 8px 28px rgba(15,42,67,0.18);}
.hero:after {content: ""; position: absolute; right: -70px; top: -70px; width: 240px; height: 240px;
    border-radius: 50%; background: rgba(255,255,255,0.05);}
.hero:before {content: ""; position: absolute; left: -50px; bottom: -80px; width: 200px; height: 200px;
    border-radius: 50%; background: rgba(255,255,255,0.04);}
.hero-brand {font-size: 36px; font-weight: 700; color: #FFFFFF; letter-spacing: -0.01em;}
.hero-tag {font-size: 15px; color: #B9CCDD; margin: 6px 0 24px; max-width: 420px;}
.hero-chain {display: flex; align-items: center; margin-bottom: 26px; position: relative; z-index: 1;}
.hb {background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.2); border-radius: 6px;
    padding: 8px 10px; font-size: 11px; font-family: Consolas, monospace; color: #CFE0EE;}
.hb b {display: block; font-family: "Segoe UI", Arial, sans-serif; font-size: 12px; color: #FFFFFF; margin-bottom: 3px;}
.hl {width: 16px; height: 2px; background: #5C86AB; flex: none;}
.hero ul {list-style: none; padding: 0; margin: 0; position: relative; z-index: 1;}
.hero li {padding: 8px 12px; border-left: 3px solid #3E7CB1; margin-bottom: 9px; font-size: 13.5px;
    background: rgba(255,255,255,0.05); border-radius: 0 6px 6px 0;}
.hero-foot {position: relative; z-index: 1; margin-top: 18px; font-size: 12px; color: #8FAAC2;}
</style>
"""


def html_hero():
    blok = []
    for n in range(3):
        blok.append(f'<div class="hb"><b>Blok #{n}</b>{sha("KasChain-" + str(n))[:10]}</div>')
        if n < 2:
            blok.append('<div class="hl"></div>')
    poin = [
        "Setiap transaksi disimpan sebagai blok dengan hash SHA-256",
        "Perubahan data langsung terdeteksi saat validasi rantai",
        "Hak akses terpisah untuk Bendahara dan Anggota",
        "Riwayat, laporan, dan log aktivitas dalam satu sistem",
    ]
    return (
        '<div class="hero"><div class="hero-brand">KasChain</div>'
        '<div class="hero-tag">Pencatatan kas yang tidak bisa diubah diam-diam.</div>'
        '<div class="hero-chain">' + "".join(blok) + "</div>"
        "<ul>" + "".join(f"<li>{p}</li>" for p in poin) + "</ul>"
        '<div class="hero-foot">Dibangun dengan Python, Streamlit, dan SHA-256</div></div>'
    )


if st.session_state.login is None:
    st.markdown(CSS_LOGIN, unsafe_allow_html=True)
    kiri, kanan = st.columns([1.1, 1], gap="large")
    with kiri:
        st.markdown(html_hero(), unsafe_allow_html=True)
    with kanan:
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
# Aksi (callback)
# ---------------------------------------------------------------
def cb_simpan():
    nama = st.session_state.f_nama.strip()
    keterangan = st.session_state.f_ket.strip()
    jumlah = int(st.session_state.f_jumlah)
    jenis = st.session_state.f_jenis
    pesan = validasi_input(nama, jenis, jumlah, keterangan)
    if pesan:
        st.session_state.pesan_trx = ("error", pesan)
        return
    c = muat_data()
    data = buat_data_transaksi(id_berikutnya(c), nama, jenis, jumlah,
                               st.session_state.f_tanggal.isoformat(), keterangan)
    blok = tambah_blok(c, data)
    simpan_data(c)
    catat(st.session_state.login["username"],
          f"Menambah {data['id']} ({jenis} {rp(jumlah)})")
    st.session_state.f_nama = ""
    st.session_state.f_ket = ""
    st.session_state.f_jumlah = 0
    st.session_state.pesan_trx = ("success", f"Transaksi {data['id']} tersimpan sebagai blok #{blok['index']}.")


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


def bersihkan_state_data():
    for k in [k for k in st.session_state.keys()
              if k.startswith("uji_nominal_") or k in ("uji_blok", "detail_blok")]:
        del st.session_state[k]


def cb_contoh():
    c = muat_data()
    for nama, jenis, jumlah, hari_lalu, ket in CONTOH:
        tgl = (hari_ini() - timedelta(days=hari_lalu)).isoformat()
        tambah_blok(c, buat_data_transaksi(id_berikutnya(c), nama, jenis, jumlah, tgl, ket))
    simpan_data(c)
    catat(st.session_state.login["username"], "Mengisi data contoh")
    st.session_state.pesan_data = ("success", f"{len(CONTOH)} transaksi contoh ditambahkan.")


def cb_reset():
    simpan_data([blok_genesis()])
    catat(st.session_state.login["username"], "Reset seluruh data transaksi")
    st.session_state.konfirmasi_reset = False
    bersihkan_state_data()
    st.session_state.pesan_data = ("success", "Data transaksi direset ke blok awal.")


def cb_ubah(idx):
    c = muat_data()
    baru = int(st.session_state[f"uji_nominal_{idx}"])
    b = c[idx]
    if "jumlah_asli" not in b:
        b["jumlah_asli"] = b["data"]["jumlah"]
    b["data"]["jumlah"] = baru
    simpan_data(c)
    catat(st.session_state.login["username"],
          f"Simulasi: mengubah nominal {b['data']['id']} menjadi {rp(baru)}")


def cb_pulih():
    c = muat_data()
    for b in c:
        if "jumlah_asli" in b:
            b["data"]["jumlah"] = b.pop("jumlah_asli")
    simpan_data(c)
    catat(st.session_state.login["username"], "Memulihkan data asli setelah simulasi")
    for k in [k for k in st.session_state.keys() if k.startswith("uji_nominal_")]:
        del st.session_state[k]


def cb_ganti_pw():
    users = muat_users()
    uname = st.session_state.login["username"]
    akun = users.get(uname)
    lama = st.session_state.p_lama
    baru = st.session_state.p_baru
    baru2 = st.session_state.p_baru2
    if not akun or hash_password(lama, akun["salt"]) != akun["hash"]:
        st.session_state.pesan_pw = ("error", "Password lama salah.")
    elif len(baru) < 6:
        st.session_state.pesan_pw = ("error", "Password baru minimal 6 karakter.")
    elif baru != baru2:
        st.session_state.pesan_pw = ("error", "Konfirmasi password baru tidak sama.")
    else:
        users[uname] = buat_akun(akun["nama"], baru, akun["role"])
        simpan_users(users)
        catat(uname, "Mengganti password")
        st.session_state.p_lama = ""
        st.session_state.p_baru = ""
        st.session_state.p_baru2 = ""
        st.session_state.pesan_pw = ("success", "Password berhasil diganti.")


def cb_ubah_peran():
    users = muat_users()
    uname = st.session_state.u_pilih
    if uname in users and uname != st.session_state.login["username"]:
        users[uname]["role"] = st.session_state.u_peran_baru
        simpan_users(users)
        catat(st.session_state.login["username"],
              f"Mengubah peran {uname} menjadi {st.session_state.u_peran_baru}")
        st.session_state.pesan_user = ("success", f"Peran {uname} diperbarui.")


def cb_hapus_user():
    users = muat_users()
    uname = st.session_state.u_pilih
    if not st.session_state.get("u_hapus_ok", False):
        st.session_state.pesan_user = ("error", "Centang konfirmasi terlebih dahulu.")
        return
    if uname in users and uname != st.session_state.login["username"]:
        del users[uname]
        simpan_users(users)
        catat(st.session_state.login["username"], f"Menghapus akun {uname}")
        st.session_state.pesan_user = ("success", f"Akun {uname} dihapus.")
        st.session_state.u_hapus_ok = False
        st.session_state.pop("u_pilih", None)


# ---------------------------------------------------------------
# Data turunan
# ---------------------------------------------------------------
chain = muat_data()
flat = [ratakan(b) for b in chain]
transaksi = [f for f in flat if f["jenis"] in JENIS]
total_masuk = sum(b["jumlah"] for b in transaksi if b["jenis"] == "Uang Masuk")
total_keluar = sum(b["jumlah"] for b in transaksi if b["jenis"] == "Uang Keluar")
saldo = total_masuk - total_keluar
valid, blok_rusak, alasan = validasi(chain)


def buat_df():
    if not transaksi:
        return pd.DataFrame()
    df = pd.DataFrame(transaksi)
    df["tgl"] = pd.to_datetime(df["tanggal"])
    df["bulan"] = df["tgl"].dt.strftime("%Y-%m")
    df["delta"] = df.apply(lambda r: r["jumlah"] if r["jenis"] == "Uang Masuk" else -r["jumlah"], axis=1)
    df = df.sort_values("index")
    df["saldo"] = df["delta"].cumsum()
    return df


def banner_status():
    if valid:
        st.success("Status rantai: valid. Seluruh blok lolos verifikasi SHA-256.")
    else:
        st.error(f"Status rantai: tidak valid. Perubahan terdeteksi pada blok #{blok_rusak} ({alasan}).")


def grafik_bulanan(df):
    bln = df.pivot_table(index="bulan", columns="jenis", values="jumlah",
                         aggfunc="sum", fill_value=0).reindex(columns=JENIS, fill_value=0)
    st.bar_chart(bln, color=["#2E7D32", "#C62828"])
    return bln


# ---------------------------------------------------------------
# Halaman: Dashboard
# ---------------------------------------------------------------
def halaman_dashboard():
    judul("Dashboard", f"Selamat datang, {user['nama']}. Ringkasan kas per {hari_ini().strftime('%d-%m-%Y')}.")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        kartu("Saldo Kas", rp(saldo), "Selisih kas masuk dan keluar", "biru")
    with c2:
        kartu("Total Kas Masuk", rp(total_masuk), f"{len([b for b in transaksi if b['jenis'] == 'Uang Masuk'])} transaksi")
    with c3:
        kartu("Total Pengeluaran", rp(total_keluar), f"{len([b for b in transaksi if b['jenis'] == 'Uang Keluar'])} transaksi")
    with c4:
        kartu("Jumlah Blok", len(chain), "Termasuk blok awal")

    d1, d2, d3, d4 = st.columns(4)
    with d1:
        if valid:
            kartu("Status Rantai", "Valid", "Semua blok terverifikasi", "ok")
        else:
            kartu("Status Rantai", "Tidak valid", f"Masalah pada blok #{blok_rusak}", "bad")
    with d2:
        kartu("Jumlah Transaksi", len(transaksi), "Tidak termasuk blok awal")
    with d3:
        terbesar = max((b["jumlah"] for b in transaksi), default=0)
        kartu("Transaksi Terbesar", rp(terbesar) if transaksi else "-", "Nominal tertinggi")
    with d4:
        kartu("Hash Blok Terakhir", chain[-1]["hash"][:18] + "...", f"Blok #{len(chain) - 1}", "", True)

    df = buat_df()
    if df.empty:
        st.info("Belum ada transaksi. Bendahara dapat menambahkan transaksi di menu Transaksi "
                "atau mengisi data contoh di menu Data & Ekspor.")
        return

    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Perkembangan saldo**")
        s = df.set_index("index")["saldo"]
        s.index.name = "Blok"
        st.line_chart(s, color="#1F4E79")
    with g2:
        st.markdown("**Kas masuk dan keluar per bulan**")
        grafik_bulanan(df)

    st.markdown("**Transaksi terbaru**")
    terbaru = df.sort_values("index", ascending=False).head(5)[
        ["tanggal", "id", "nama", "jenis", "jumlah", "keterangan"]].copy()
    terbaru["jumlah"] = terbaru["jumlah"].apply(rp)
    terbaru.columns = ["Tanggal", "ID", "Nama", "Jenis", "Jumlah", "Keterangan"]
    st.dataframe(terbaru, hide_index=True)


# ---------------------------------------------------------------
# Halaman: Transaksi
# ---------------------------------------------------------------
def form_input():
    st.session_state.setdefault("f_nama", "")
    st.session_state.setdefault("f_ket", "")
    st.session_state.setdefault("f_jumlah", 0)
    st.session_state.setdefault("f_tanggal", hari_ini())

    kiri, kanan = st.columns([3, 2])
    with kiri:
        st.text_input("ID Transaksi", value=id_berikutnya(chain), disabled=True)
        a1, a2 = st.columns(2)
        a1.text_input("Nama Pengguna", key="f_nama", placeholder="Contoh: Andi")
        a2.selectbox("Jenis Transaksi", JENIS, key="f_jenis")
        b1, b2 = st.columns(2)
        b1.number_input("Jumlah (Rp)", min_value=0, step=1000, key="f_jumlah")
        b2.date_input("Tanggal Transaksi", key="f_tanggal")
        st.text_input("Keterangan", key="f_ket", placeholder="Contoh: Setoran kas / Pembelian spidol")
        st.button("Simpan Transaksi", type="primary", on_click=cb_simpan)
        tampilkan_pesan("pesan_trx")

    with kanan:
        data_preview = buat_data_transaksi(
            id_berikutnya(chain), st.session_state.f_nama.strip(), st.session_state.f_jenis,
            st.session_state.f_jumlah, st.session_state.f_tanggal.isoformat(),
            st.session_state.f_ket.strip())
        preview = buat_blok(len(chain), data_preview, chain[-1]["hash"])
        st.markdown("**Pratinjau blok baru**")
        st.caption(f"Blok #{preview['index']}. Hash berubah otomatis saat data diisi. "
                   "Timestamp final diambil saat tombol Simpan ditekan.")
        st.caption("Hash blok sebelumnya")
        st.code(chain[-1]["hash"], language=None)
        st.caption("Hash blok ini (SHA-256)")
        st.code(preview["hash"], language=None)


def riwayat():
    df = buat_df()
    if df.empty:
        st.info("Belum ada transaksi.")
        return
    c1, c2, c3 = st.columns([1, 2, 1])
    jenis = c1.selectbox("Jenis", ["Semua"] + JENIS, key="rw_jenis")
    cari = c2.text_input("Cari nama atau keterangan", key="rw_cari")
    pakai = c3.checkbox("Batasi periode", key="rw_pakai")
    if pakai:
        rentang = st.date_input("Periode", value=(df["tgl"].min().date(), df["tgl"].max().date()))
        if isinstance(rentang, (tuple, list)) and len(rentang) == 2:
            df = df[(df["tgl"].dt.date >= rentang[0]) & (df["tgl"].dt.date <= rentang[1])]
    if jenis != "Semua":
        df = df[df["jenis"] == jenis]
    if cari.strip():
        q = cari.strip().lower()
        df = df[df["nama"].str.lower().str.contains(q, regex=False)
                | df["keterangan"].str.lower().str.contains(q, regex=False)]
    df = df.sort_values("index", ascending=False)

    tampil = df[["id", "tanggal", "nama", "jenis", "jumlah", "keterangan"]].copy()
    tampil.columns = ["ID", "Tanggal", "Nama", "Jenis", "Jumlah", "Keterangan"]
    st.caption(f"{len(tampil)} transaksi ditampilkan, total nominal {rp(tampil['Jumlah'].sum())}")
    st.download_button("Unduh Hasil (CSV)", data=tampil.to_csv(index=False).encode("utf-8"),
                       file_name="riwayat_transaksi.csv", mime="text/csv")
    tampil["Jumlah"] = tampil["Jumlah"].apply(rp)
    st.dataframe(tampil, hide_index=True)


def halaman_transaksi():
    judul("Transaksi", "Pencatatan dan riwayat transaksi kas")
    nama_tab = (["Input Transaksi"] if is_bendahara else []) + ["Riwayat Transaksi"]
    tabs = st.tabs(nama_tab)
    k = 0
    if is_bendahara:
        with tabs[0]:
            form_input()
        k = 1
    with tabs[k]:
        riwayat()


# ---------------------------------------------------------------
# Halaman: Rantai Blok
# ---------------------------------------------------------------
def html_rantai():
    bagian = []
    for i, f in enumerate(flat):
        hash_ok, link_ok = cek_blok(chain, i)
        ok = hash_ok and link_ok
        if f["jenis"] in JENIS:
            info = f"{html.escape(f['jenis'])}, {rp(f['jumlah'])}"
        else:
            info = "Blok awal"
        bagian.append(
            f'<div class="blok{"" if ok else " bad"}">'
            f'<div class="jud">Blok #{i} &nbsp;{html.escape(f["id"])}</div>'
            f'<div class="sub">{info}</div>'
            f'<div class="lb">Hash sebelumnya</div><code>{f["prev_hash"][:16]}...</code>'
            f'<div class="lb">Hash blok</div><code>{f["hash"][:16]}...</code>'
            f'<div class="lb">Status: {"Valid" if ok else "Rusak"}</div>'
            f'</div>'
        )
        if i < len(flat) - 1:
            bagian.append('<div class="panah">&#8594;</div>')
    return '<div class="rantai">' + "".join(bagian) + "</div>"


def html_explorer(i):
    f = flat[i]
    hash_ok, link_ok = cek_blok(chain, i)
    ok = hash_ok and link_ok
    if i == 0:
        judul_blok = "BLOCK 0 - Genesis Block"
        isi = ""
    else:
        judul_blok = f"BLOCK {i} - {html.escape(f['id'])}"
        isi = (
            f'<div class="row"><b>Nama:</b> {html.escape(f["nama"])}</div>'
            f'<div class="row"><b>Transaksi:</b> {html.escape(f["jenis"])}</div>'
            f'<div class="row"><b>Jumlah:</b> {rp(f["jumlah"])}</div>'
            f'<div class="row"><b>Keterangan:</b> {html.escape(f["keterangan"])}</div>'
        )
    return (
        f'<div class="ex{"" if ok else " bad"}"><h4>{judul_blok}</h4>{isi}'
        f'<div class="row"><b>Timestamp:</b> {html.escape(f["timestamp"])}</div>'
        f'<div class="row"><b>Previous Hash:</b> <code>{f["prev_hash"]}</code></div>'
        f'<div class="row"><b>Current Hash:</b> <code>{f["hash"]}</code></div>'
        f'<div class="row"><b>Status:</b> {"Valid" if ok else "Rusak"}</div></div>'
    )


def halaman_rantai():
    judul("Blockchain Explorer", "KasChain: penelusur blok. Setiap blok menyimpan hash blok sebelumnya.")
    banner_status()
    t1, t2, t3 = st.tabs(["Daftar Blok", "Visual Rantai", "Tabel dan Detail Hash"])

    with t1:
        for i in range(len(flat)):
            st.markdown(html_explorer(i), unsafe_allow_html=True)

    with t2:
        st.markdown(html_rantai(), unsafe_allow_html=True)

    with t3:
        baris = []
        for i, f in enumerate(flat):
            hash_ok, link_ok = cek_blok(chain, i)
            baris.append({
                "Block Index": i,
                "Timestamp": f["timestamp"],
                "ID": f["id"],
                "Nama": f["nama"],
                "Jenis": f["jenis"],
                "Jumlah": rp(f["jumlah"]) if f["jenis"] in JENIS else "-",
                "Keterangan": f["keterangan"],
                "Previous Hash": pendek(f["prev_hash"]),
                "Current Hash": pendek(f["hash"]),
                "Status": "Valid" if (hash_ok and link_ok) else "Rusak",
            })
        st.dataframe(pd.DataFrame(baris), hide_index=True)

        st.markdown("**Detail hash lengkap**")
        i = st.selectbox(
            "Pilih blok",
            options=list(range(len(chain))),
            format_func=lambda x: f"Blok #{x} - {flat[x]['id']}",
            key="detail_blok",
        )
        st.caption("Previous hash")
        st.code(chain[i]["previous_hash"], language=None)
        st.caption("Current hash")
        st.code(chain[i]["hash"], language=None)


# ---------------------------------------------------------------
# Halaman: Uji Integritas
# ---------------------------------------------------------------
def tab_validasi():
    banner_status()
    st.button("Jalankan Validasi Ulang")
    baris = []
    for i in range(len(chain)):
        hash_ok, link_ok = cek_blok(chain, i)
        baris.append({
            "Blok": i,
            "ID": flat[i]["id"],
            "Hash sesuai isi data": "Ya" if hash_ok else "Tidak",
            "Terhubung ke blok sebelumnya": "Ya" if link_ok else "Tidak",
            "Status": "Valid" if (hash_ok and link_ok) else "Rusak",
        })
    st.dataframe(pd.DataFrame(baris), hide_index=True)
    st.caption("Validasi menghitung ulang hash setiap blok dari isinya, lalu membandingkannya dengan "
               "hash yang tersimpan dan dengan hash blok sebelumnya.")


def tab_simulasi():
    st.write("Ubah nominal salah satu blok untuk melihat bagaimana hash berubah "
             "dan rantai terdeteksi tidak valid.")
    if not transaksi:
        st.info("Minimal harus ada 1 blok transaksi untuk melakukan pengujian.")
        return
    idx = st.selectbox(
        "Pilih blok",
        options=[f["index"] for f in transaksi],
        format_func=lambda x: f"Blok #{x} - {flat[x]['id']} ({rp(flat[x]['jumlah'])})",
        key="uji_blok",
    )
    b = chain[idx]
    baru = st.number_input("Nominal baru (Rp)", min_value=0, step=1000,
                           value=int(b["data"]["jumlah"]), key=f"uji_nominal_{idx}")
    kopi = {**b, "data": {**b["data"], "jumlah": int(baru)}}
    hash_baru = hitung_hash(kopi)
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
        st.warning("Ada data yang sedang diubah. Status rantai di bagian atas menunjukkan blok yang rusak.")


def tab_demo_hash():
    st.write("Ubah satu karakter pada teks, lalu amati hash SHA-256 yang berubah total (efek avalanche).")
    t1 = st.text_input("Teks pertama", value="Iuran kas Rp50000", key="dm_a")
    t2 = st.text_input("Teks kedua", value="Iuran kas Rp50001", key="dm_b")
    h1, h2 = sha(t1), sha(t2)
    st.caption("Hash teks pertama")
    st.code(h1, language=None)
    st.caption("Hash teks kedua")
    st.code(h2, language=None)
    beda = sum(1 for x, y in zip(h1, h2) if x != y)
    st.write(f"Karakter hash yang berbeda: {beda} dari 64 ({beda * 100 // 64}%)")


def halaman_uji():
    judul("Uji Integritas", "Validasi rantai dan simulasi perubahan data")
    nama_tab = ["Validasi Rantai"] + (["Simulasi Perubahan Data"] if is_bendahara else []) + ["Demo Hash"]
    tabs = st.tabs(nama_tab)
    with tabs[0]:
        tab_validasi()
    k = 1
    if is_bendahara:
        with tabs[1]:
            tab_simulasi()
        k = 2
    with tabs[k]:
        tab_demo_hash()


# ---------------------------------------------------------------
# Halaman: Laporan Keuangan
# ---------------------------------------------------------------
def halaman_laporan():
    judul("Laporan Keuangan", "Rekap kas masuk dan keluar")
    df = buat_df()
    if df.empty:
        st.info("Belum ada transaksi untuk dilaporkan.")
        return

    c1, c2, c3 = st.columns(3)
    with c1:
        kartu("Total Kas Masuk", rp(total_masuk), "", "ok")
    with c2:
        kartu("Total Pengeluaran", rp(total_keluar), "", "bad")
    with c3:
        kartu("Saldo Akhir", rp(saldo), "", "biru")

    g1, g2 = st.columns(2)
    with g1:
        st.markdown("**Kas masuk dan keluar per bulan**")
        bln = grafik_bulanan(df)
    with g2:
        st.markdown("**Perkembangan saldo**")
        s = df.set_index("index")["saldo"]
        s.index.name = "Blok"
        st.line_chart(s, color="#1F4E79")

    st.markdown("**Rekap bulanan**")
    rekap = bln.copy()
    rekap["Selisih"] = rekap["Uang Masuk"] - rekap["Uang Keluar"]
    rekap = rekap.reset_index().rename(columns={"bulan": "Bulan"})
    st.download_button("Unduh Rekap Bulanan (CSV)", data=rekap.to_csv(index=False).encode("utf-8"),
                       file_name="rekap_bulanan.csv", mime="text/csv")
    for kol in ("Uang Masuk", "Uang Keluar", "Selisih"):
        rekap[kol] = rekap[kol].apply(rp)
    st.dataframe(rekap, hide_index=True)

    h1, h2 = st.columns(2)
    with h1:
        st.markdown("**Penyumbang terbanyak**")
        masuk = df[df["jenis"] == "Uang Masuk"]
        if masuk.empty:
            st.caption("Belum ada kas masuk.")
        else:
            top = masuk.groupby("nama")["jumlah"].agg(["sum", "count"]).sort_values(
                "sum", ascending=False).head(5).reset_index()
            top["sum"] = top["sum"].apply(rp)
            top.columns = ["Nama", "Total", "Jumlah Transaksi"]
            st.dataframe(top, hide_index=True)
    with h2:
        st.markdown("**Pengeluaran terbesar**")
        keluar = df[df["jenis"] == "Uang Keluar"]
        if keluar.empty:
            st.caption("Belum ada pengeluaran.")
        else:
            besar = keluar.sort_values("jumlah", ascending=False).head(5)[
                ["tanggal", "keterangan", "jumlah"]].copy()
            besar["jumlah"] = besar["jumlah"].apply(rp)
            besar.columns = ["Tanggal", "Keterangan", "Jumlah"]
            st.dataframe(besar, hide_index=True)


# ---------------------------------------------------------------
# Halaman: Manajemen Pengguna (Bendahara)
# ---------------------------------------------------------------
def tab_akun():
    users = muat_users()
    baris = [{"Username": u, "Nama Lengkap": a["nama"], "Peran": a["role"]} for u, a in users.items()]
    st.dataframe(pd.DataFrame(baris), hide_index=True)

    lain = [u for u in users if u != user["username"]]
    if not lain:
        st.caption("Tidak ada akun lain yang dapat dikelola.")
        return
    st.markdown("**Kelola akun**")
    st.selectbox("Pilih akun", lain, key="u_pilih")
    k1, k2 = st.columns(2)
    with k1:
        st.radio("Peran baru", ["Anggota", "Bendahara"], key="u_peran_baru", horizontal=True)
        st.button("Ubah Peran", on_click=cb_ubah_peran)
    with k2:
        st.checkbox("Saya yakin ingin menghapus akun ini", key="u_hapus_ok")
        st.button("Hapus Akun", on_click=cb_hapus_user)
    tampilkan_pesan("pesan_user")


def tab_log():
    log = baca_json(LOG_FILE, [])
    if not log:
        st.info("Belum ada aktivitas tercatat.")
        return
    df = pd.DataFrame(list(reversed(log))[:100])
    df.columns = ["Waktu (WIB)", "Pengguna", "Aktivitas"]
    st.caption("100 aktivitas terakhir")
    st.dataframe(df, hide_index=True)


def halaman_pengguna():
    judul("Manajemen Pengguna", "Kelola akun dan pantau aktivitas")
    t1, t2 = st.tabs(["Akun Pengguna", "Log Aktivitas"])
    with t1:
        tab_akun()
    with t2:
        tab_log()


# ---------------------------------------------------------------
# Halaman: Data & Ekspor
# ---------------------------------------------------------------
def halaman_data():
    judul("Data & Ekspor", "Unduh data dan kelola data contoh")
    st.markdown("**Unduh data**")
    c1, c2 = st.columns(2)
    c1.download_button("Unduh Blockchain (JSON)",
                       data=json.dumps(chain, indent=2, ensure_ascii=False),
                       file_name="kaschain.json", mime="application/json")
    df = buat_df()
    if not df.empty:
        csv = df[["id", "tanggal", "nama", "jenis", "jumlah", "keterangan", "hash"]].to_csv(index=False)
        c2.download_button("Unduh Transaksi (CSV)", data=csv.encode("utf-8"),
                           file_name="transaksi.csv", mime="text/csv")
    if is_bendahara:
        st.divider()
        st.markdown("**Data contoh**")
        st.caption("Menambahkan 8 transaksi contoh untuk keperluan demonstrasi.")
        st.button("Isi Data Contoh", on_click=cb_contoh)
        st.divider()
        st.markdown("**Reset data**")
        st.caption("Menghapus seluruh transaksi dan mengembalikan rantai ke blok awal.")
        st.checkbox("Saya yakin ingin menghapus semua data", key="konfirmasi_reset")
        st.button("Reset Data", on_click=cb_reset,
                  disabled=not st.session_state.get("konfirmasi_reset", False))
        tampilkan_pesan("pesan_data")


# ---------------------------------------------------------------
# Halaman: Profil Saya
# ---------------------------------------------------------------
def halaman_profil():
    judul("Profil Saya", "Informasi akun dan keamanan")
    c1, c2, c3 = st.columns(3)
    with c1:
        kartu("Nama Lengkap", user["nama"], "", "biru")
    with c2:
        kartu("Username", user["username"])
    with c3:
        kartu("Peran", user["role"])

    st.markdown("**Ganti password**")
    st.text_input("Password lama", type="password", key="p_lama")
    st.text_input("Password baru", type="password", key="p_baru")
    st.text_input("Konfirmasi password baru", type="password", key="p_baru2")
    st.button("Simpan Password", type="primary", on_click=cb_ganti_pw)
    tampilkan_pesan("pesan_pw")


# ---------------------------------------------------------------
# Halaman: Tentang Sistem
# ---------------------------------------------------------------
def halaman_tentang():
    judul("Tentang Sistem", "Cara kerja KasChain")
    st.markdown(
        """
KasChain adalah sistem pencatatan kas yang menyimpan setiap transaksi sebagai **blok**.
Setiap blok memuat hash dari blok sebelumnya, sehingga data membentuk rantai. Jika satu data
diubah, hash blok tersebut berubah dan hubungan dengan blok berikutnya terputus, sehingga
manipulasi langsung terdeteksi.

**Isi setiap blok**

| Atribut | Keterangan |
|---|---|
| Block Index | Nomor urut blok (Genesis Block bernomor 0) |
| Timestamp | Waktu pembuatan blok |
| Data | Informasi transaksi: ID, nama, jenis, jumlah, tanggal, keterangan |
| Previous Hash | Hash blok sebelumnya |
| Current Hash | SHA-256 dari index, timestamp, data, dan previous hash |

**Alur kerja**

1. Pengguna mendaftar dan masuk. Password disimpan sebagai hash SHA-256 (PBKDF2) dengan salt acak.
2. Bendahara memasukkan transaksi. Sistem memvalidasi input lalu membentuk blok baru.
3. Hash blok baru dihitung dari isi blok dan hash blok sebelumnya.
4. Setiap saat, sistem dapat memvalidasi seluruh rantai dengan menghitung ulang semua hash.
5. Menu Uji Integritas menunjukkan bahwa perubahan satu data membuat rantai tidak valid.

**Hak akses**

- **Bendahara**: input transaksi, simulasi perubahan data, data contoh dan reset, kelola pengguna, log aktivitas.
- **Anggota**: melihat dashboard, riwayat, rantai blok, laporan, dan mengunduh data.

**Teknologi**: Python, Streamlit, Pandas, hashlib (SHA-256).
"""
    )


# ---------------------------------------------------------------
# Sidebar dan navigasi
# ---------------------------------------------------------------
MENU = ["Dashboard", "Transaksi", "Blockchain Explorer", "Uji Integritas", "Laporan Keuangan"]
if is_bendahara:
    MENU.append("Manajemen Pengguna")
MENU += ["Data & Ekspor", "Profil Saya", "Tentang Sistem"]

HALAMAN = {
    "Dashboard": halaman_dashboard,
    "Transaksi": halaman_transaksi,
    "Blockchain Explorer": halaman_rantai,
    "Uji Integritas": halaman_uji,
    "Laporan Keuangan": halaman_laporan,
    "Manajemen Pengguna": halaman_pengguna,
    "Data & Ekspor": halaman_data,
    "Profil Saya": halaman_profil,
    "Tentang Sistem": halaman_tentang,
}

if st.session_state.get("menu") not in MENU:
    st.session_state.menu = MENU[0]

kol_a, kol_b, kol_c = st.columns([4, 3, 1])
with kol_a:
    st.markdown('<div class="topbrand">KasChain<span>Sistem Kas Rantai Hash</span></div>',
                unsafe_allow_html=True)
with kol_b:
    st.markdown(
        f'<div class="topuser"><b>{html.escape(user["nama"])}</b><br>'
        f'{html.escape(user["username"])} &middot; {html.escape(user["role"])}</div>',
        unsafe_allow_html=True,
    )
with kol_c:
    st.button("Keluar", on_click=cb_keluar)

st.radio("Menu", MENU, key="menu", horizontal=True, label_visibility="collapsed")
st.divider()

HALAMAN[st.session_state.menu]()
