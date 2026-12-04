"""Pengujian otomatis logika blockchain KasChain.

Jalankan dari folder project:
    python -m unittest test_blockchain -v
"""
import copy
import hashlib
import json
import re
import unittest

from blockchain import (
    GENESIS_PREV, blok_genesis, buat_blok, buat_data_transaksi, cek_blok,
    hitung_hash, tambah_blok, validasi, validasi_input,
)


def rantai_contoh():
    chain = [blok_genesis()]
    tambah_blok(chain, buat_data_transaksi("TRX001", "Andi", "Uang Masuk", 10000, "2026-12-01", "Iuran"))
    tambah_blok(chain, buat_data_transaksi("TRX002", "Budi", "Uang Masuk", 10000, "2026-12-01", "Iuran"))
    tambah_blok(chain, buat_data_transaksi("TRX003", "Bendahara", "Uang Keluar", 5000, "2026-12-02", "Pembelian Spidol"))
    return chain


class TestGenesis(unittest.TestCase):
    def test_genesis_block(self):
        g = blok_genesis()
        self.assertEqual(g["index"], 0)
        self.assertEqual(g["previous_hash"], GENESIS_PREV)
        self.assertEqual(len(g["hash"]), 64)

    def test_atribut_blok_lengkap(self):
        g = blok_genesis()
        for kunci in ("index", "timestamp", "data", "previous_hash", "hash"):
            self.assertIn(kunci, g)

    def test_format_timestamp(self):
        g = blok_genesis()
        self.assertRegex(g["timestamp"], r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")


class TestSHA256(unittest.TestCase):
    def test_hash_64_heksadesimal(self):
        for b in rantai_contoh():
            self.assertRegex(b["hash"], r"^[0-9a-f]{64}$")

    def test_hash_sesuai_sha256_manual(self):
        b = rantai_contoh()[1]
        isi = {"index": b["index"], "timestamp": b["timestamp"],
               "data": b["data"], "previous_hash": b["previous_hash"]}
        manual = hashlib.sha256(json.dumps(isi, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        self.assertEqual(b["hash"], manual)

    def test_hash_konsisten(self):
        b = rantai_contoh()[1]
        self.assertEqual(hitung_hash(b), hitung_hash(copy.deepcopy(b)))

    def test_hash_berubah_jika_data_berubah(self):
        b = rantai_contoh()[1]
        asli = hitung_hash(b)
        b["data"]["jumlah"] = 10001
        self.assertNotEqual(asli, hitung_hash(b))

    def test_efek_avalanche(self):
        b = rantai_contoh()[1]
        asli = hitung_hash(b)
        b["data"]["jumlah"] += 1
        baru = hitung_hash(b)
        beda = sum(1 for x, y in zip(asli, baru) if x != y)
        self.assertGreater(beda, 30)


class TestRantai(unittest.TestCase):
    def test_nomor_urut_blok(self):
        self.assertEqual([b["index"] for b in rantai_contoh()], [0, 1, 2, 3])

    def test_blok_terhubung(self):
        chain = rantai_contoh()
        for i in range(1, len(chain)):
            self.assertEqual(chain[i]["previous_hash"], chain[i - 1]["hash"])

    def test_setiap_transaksi_membuat_blok_baru(self):
        chain = [blok_genesis()]
        for n in range(1, 6):
            tambah_blok(chain, buat_data_transaksi(f"TRX{n:03d}", "A", "Uang Masuk", 1000, "2026-12-01", "x"))
            self.assertEqual(len(chain), n + 1)

    def test_rantai_valid(self):
        self.assertEqual(validasi(rantai_contoh()), (True, None, None))


class TestDeteksiPerubahan(unittest.TestCase):
    def test_ubah_nominal_terdeteksi(self):
        chain = rantai_contoh()
        chain[2]["data"]["jumlah"] = 999999
        valid, blok, _ = validasi(chain)
        self.assertFalse(valid)
        self.assertEqual(blok, 2)

    def test_ubah_nama_terdeteksi(self):
        chain = rantai_contoh()
        chain[1]["data"]["nama"] = "Orang Lain"
        self.assertFalse(validasi(chain)[0])

    def test_ubah_previous_hash_terdeteksi(self):
        chain = rantai_contoh()
        chain[3]["previous_hash"] = "a" * 64
        self.assertFalse(validasi(chain)[0])

    def test_hash_dihitung_ulang_tetap_ketahuan(self):
        # penyerang mengubah data lalu menghitung ulang hash blok itu saja
        chain = rantai_contoh()
        chain[1]["data"]["jumlah"] = 500000
        chain[1]["hash"] = hitung_hash(chain[1])
        valid, blok, _ = validasi(chain)
        self.assertFalse(valid)
        self.assertEqual(blok, 2)  # blok berikutnya tidak lagi terhubung

    def test_pulih_setelah_data_dikembalikan(self):
        chain = rantai_contoh()
        asli = chain[2]["data"]["jumlah"]
        chain[2]["data"]["jumlah"] = 1
        self.assertFalse(validasi(chain)[0])
        chain[2]["data"]["jumlah"] = asli
        self.assertTrue(validasi(chain)[0])

    def test_cek_blok_genesis(self):
        chain = rantai_contoh()
        self.assertEqual(cek_blok(chain, 0), (True, True))


class TestValidasiInput(unittest.TestCase):
    def test_input_benar(self):
        self.assertIsNone(validasi_input("Andi", "Uang Masuk", 10000, "Iuran"))

    def test_nama_kosong(self):
        self.assertIsNotNone(validasi_input("   ", "Uang Masuk", 10000, "Iuran"))

    def test_jumlah_nol_atau_negatif(self):
        self.assertIsNotNone(validasi_input("Andi", "Uang Masuk", 0, "Iuran"))
        self.assertIsNotNone(validasi_input("Andi", "Uang Masuk", -5, "Iuran"))

    def test_jumlah_bukan_angka(self):
        self.assertIsNotNone(validasi_input("Andi", "Uang Masuk", "abc", "Iuran"))

    def test_jenis_tidak_valid(self):
        self.assertIsNotNone(validasi_input("Andi", "Hibah", 1000, "Iuran"))

    def test_keterangan_kosong(self):
        self.assertIsNotNone(validasi_input("Andi", "Uang Keluar", 1000, ""))

    def test_batas_panjang(self):
        self.assertIsNotNone(validasi_input("A" * 51, "Uang Masuk", 1000, "x"))
        self.assertIsNotNone(validasi_input("Andi", "Uang Masuk", 1000, "x" * 101))


if __name__ == "__main__":
    unittest.main()
