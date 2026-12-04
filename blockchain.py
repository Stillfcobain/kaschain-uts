"""Logika inti KasChain: pembuatan blok, hash SHA-256, dan validasi rantai.

Struktur setiap blok:
    index          nomor urut blok
    timestamp      waktu pembuatan blok
    data           informasi transaksi (id, nama, jenis, jumlah, tanggal, keterangan)
    previous_hash  hash blok sebelumnya
    hash           hash SHA-256 blok ini (current hash)
"""
import hashlib
import json
from datetime import datetime, timedelta, timezone

WIB = timezone(timedelta(hours=7))
GENESIS_PREV = "0" * 64
JENIS = ["Uang Masuk", "Uang Keluar"]
BATAS_NAMA = 50
BATAS_KETERANGAN = 100


def waktu_sekarang():
    """Waktu saat ini (WIB) dalam format teks, dipakai sebagai timestamp blok."""
    return datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S")


def hari_ini():
    return datetime.now(WIB).date()


def sha256(teks):
    """Hash SHA-256 (64 karakter heksadesimal) dari sebuah teks."""
    return hashlib.sha256(teks.encode("utf-8")).hexdigest()


def hitung_hash(blok):
    """Hash blok dihitung dari index, timestamp, data, dan previous_hash.

    Isi blok diubah menjadi string JSON (kunci diurutkan agar hasilnya selalu sama),
    lalu di-hash dengan SHA-256.
    """
    isi = {
        "index": blok["index"],
        "timestamp": blok["timestamp"],
        "data": blok["data"],
        "previous_hash": blok["previous_hash"],
    }
    return sha256(json.dumps(isi, sort_keys=True, ensure_ascii=False))


def buat_data_transaksi(id_trx, nama, jenis, jumlah, tanggal, keterangan):
    return {
        "id": id_trx,
        "nama": nama,
        "jenis": jenis,
        "jumlah": int(jumlah),
        "tanggal": tanggal,
        "keterangan": keterangan,
    }


def buat_blok(index, data, previous_hash, timestamp=None):
    blok = {
        "index": index,
        "timestamp": timestamp or waktu_sekarang(),
        "data": data,
        "previous_hash": previous_hash,
    }
    blok["hash"] = hitung_hash(blok)
    return blok


def blok_genesis():
    """Blok pertama dalam rantai (Genesis Block)."""
    data = buat_data_transaksi("GENESIS", "Sistem", "Genesis", 0,
                               hari_ini().isoformat(), "Genesis Block")
    return buat_blok(0, data, GENESIS_PREV)


def tambah_blok(chain, data):
    """Membuat blok baru yang terhubung ke blok terakhir, lalu menambahkannya ke rantai."""
    blok = buat_blok(len(chain), data, chain[-1]["hash"])
    chain.append(blok)
    return blok


def cek_blok(chain, i):
    """Mengembalikan (hash sesuai isi blok, terhubung ke blok sebelumnya)."""
    blok = chain[i]
    hash_ok = hitung_hash(blok) == blok["hash"]
    seharusnya = GENESIS_PREV if i == 0 else chain[i - 1]["hash"]
    return hash_ok, blok["previous_hash"] == seharusnya


def validasi(chain):
    """Mengembalikan (valid, nomor_blok_bermasalah, alasan)."""
    for i in range(len(chain)):
        hash_ok, link_ok = cek_blok(chain, i)
        if not hash_ok:
            return False, i, "isi data tidak cocok dengan hash"
        if not link_ok:
            return False, i, "hubungan dengan blok sebelumnya terputus"
    return True, None, None


def validasi_input(nama, jenis, jumlah, keterangan):
    """Pemeriksaan input form. Mengembalikan pesan kesalahan, atau None jika input benar."""
    if not nama.strip():
        return "Nama pengguna wajib diisi."
    if len(nama.strip()) > BATAS_NAMA:
        return f"Nama pengguna maksimal {BATAS_NAMA} karakter."
    if jenis not in JENIS:
        return "Jenis transaksi harus Uang Masuk atau Uang Keluar."
    try:
        jumlah = int(jumlah)
    except (TypeError, ValueError):
        return "Jumlah harus berupa angka."
    if jumlah <= 0:
        return "Jumlah harus lebih dari 0."
    if not keterangan.strip():
        return "Keterangan wajib diisi."
    if len(keterangan.strip()) > BATAS_KETERANGAN:
        return f"Keterangan maksimal {BATAS_KETERANGAN} karakter."
    return None


def ratakan(blok):
    """Mengubah blok bersarang menjadi satu baris datar untuk tabel dan grafik."""
    d = blok["data"]
    baris = {
        "index": blok["index"],
        "timestamp": blok["timestamp"],
        "id": d["id"],
        "nama": d["nama"],
        "jenis": d["jenis"],
        "jumlah": d["jumlah"],
        "tanggal": d["tanggal"],
        "keterangan": d["keterangan"],
        "prev_hash": blok["previous_hash"],
        "hash": blok["hash"],
    }
    if "jumlah_asli" in blok:
        baris["jumlah_asli"] = blok["jumlah_asli"]
    return baris
