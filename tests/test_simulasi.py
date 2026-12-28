"""Bukti pengujian otomatis untuk skenario normal & kondisi tepi.

Jalankan dari folder mini_project:
    python tests/test_simulasi.py
"""
from __future__ import annotations

import ast
import io
import sys
from contextlib import redirect_stdout
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from models.layout import PETA_JALUR, arah, petunjuk_slot  # noqa: E402
from services.animasi_service import AnimasiParkir  # noqa: E402
from services.parking_service import ParkingService  # noqa: E402
from services.report_service import ReportService  # noqa: E402


class JamTetap:
    """Clock buatan supaya durasi & tarif bisa diuji secara deterministik."""

    def __init__(self, jam: int = 8, menit: int = 0) -> None:
        self.now = datetime(2026, 1, 1, jam, menit)

    def __call__(self) -> datetime:
        return self.now

    def maju(self, menit: int) -> None:
        self.now += timedelta(minutes=menit)


def cetak_judul(nomor: int, judul: str) -> None:
    print(f"\n[{nomor}] {judul}")
    print("-" * 58)


def utama() -> None:
    lulus = 0

    # ---------------------------------------------------------------- 1
    cetak_judul(1, "Plat aktif tidak boleh masuk dua kali")
    jam = JamTetap()
    s = ParkingService(jam)
    a = s.register_entry(" b 123 ", "MOTOR")
    b = s.register_entry("B123", "MOTOR")
    print("  masuk ' b 123 ' ->", a["pesan"])
    print("  masuk 'B123'    ->", b["pesan"])
    assert a["ok"] and not b["ok"]
    lulus += 1

    # ---------------------------------------------------------------- 2
    cetak_judul(2, "Slot terisi tidak boleh dipakai kendaraan lain")
    c = s.register_entry("B456", "MOTOR")
    print("  B123 menempati:", s.active["B123"].slot_code)
    print("  B456 menempati:", s.active["B456"].slot_code)
    assert c["ok"]
    assert s.active["B123"].slot_code == "A01"
    assert s.active["B456"].slot_code == "A02"
    lulus += 1

    # ---------------------------------------------------------------- 3
    cetak_judul(3, "Keluar tanpa catatan masuk aktif ditolak")
    d = s.register_exit("X999")
    print("  keluar 'X999' ->", d["pesan"])
    assert not d["ok"]
    lulus += 1

    # ---------------------------------------------------------------- 4
    cetak_judul(4, "Antrean diproses sesuai FIFO")
    jam2 = JamTetap()
    s2 = ParkingService(jam2)
    for i in range(1, 9):
        s2.register_entry(f"M{i:03d}", "MOTOR")  # 8 slot motor penuh
    s2.register_entry("M009", "MOTOR")
    s2.register_entry("M010", "MOTOR")
    print("  antrean awal:", [plat for plat, _ in s2.waiting["MOTOR"].to_list()])
    assert [plat for plat, _ in s2.waiting["MOTOR"].to_list()] == ["M009", "M010"]

    jam2.maju(70)  # 1 jam 10 menit -> dibulatkan 2 jam
    keluar1 = s2.register_exit("M001")
    print("  setelah M001 keluar:", keluar1["pesan"])
    print("  lanjutan:", keluar1["lanjutan"][0])
    print("  antrean sekarang:", [plat for plat, _ in s2.waiting["MOTOR"].to_list()])
    assert s2.active["M009"].slot_code == "A01"
    assert [plat for plat, _ in s2.waiting["MOTOR"].to_list()] == ["M010"]
    assert s2.history.to_list()[0].tarif == 4000
    lulus += 1

    jam2.maju(30)
    keluar2 = s2.register_exit("M002")
    print("  lanjutan kedua:", keluar2["lanjutan"][0])
    assert s2.active["M010"].slot_code == "A02"
    lulus += 1

    # ---------------------------------------------------------------- 5
    cetak_judul(5, "Jumlah slot kosong/terisi selalu konsisten")
    laporan = s2.laporan_konsistensi()
    print(" ", laporan)
    assert laporan["konsisten"]
    assert laporan["total_slot"] == 15
    assert laporan["terisi"] + laporan["kosong"] == 15
    lulus += 1

    # ---------------------------------------------------------------- 6
    cetak_judul(6, "Undo hanya untuk perubahan MASUK terakhir")
    jam3 = JamTetap()
    s3 = ParkingService(jam3)
    s3.register_entry("U001", "MOBIL")
    undo1 = s3.undo_last_change()
    print("  undo setelah masuk :", undo1["pesan"])
    assert undo1["ok"] and s3.slot_pertama("MOBIL").code == "B01"
    assert len(s3.active) == 0

    s3.register_entry("U002", "MOBIL")
    jam3.maju(60)
    s3.register_exit("U002")
    undo2 = s3.undo_last_change()
    print("  undo setelah keluar:", undo2["pesan"])
    assert not undo2["ok"]
    lulus += 1

    # ---------------------------------------------------------------- 7
    cetak_judul(7, "BFS vs DFS sengaja menghasilkan jalur berbeda")
    jalur_bfs = s3.cari_rute("masuk", "keluar", "BFS")
    jalur_dfs = s3.cari_rute("MASUK", "KELUAR", "DFS")
    print("  BFS (pendek):", " -> ".join(jalur_bfs))
    print("  DFS (dalam)  :", " -> ".join(jalur_dfs))
    assert jalur_bfs == ["MASUK", "B", "KELUAR"]
    assert jalur_dfs == ["MASUK", "A", "C", "B", "KELUAR"]
    lulus += 1

    # ---------------------------------------------------------------- 8
    cetak_judul(8, "Gerbang dua arah: KELUAR -> MASUK tetap ada")
    balik = s3.cari_rute("KELUAR", "MASUK", "BFS")
    print("  KELUAR -> MASUK:", " -> ".join(balik))
    assert balik == ["KELUAR", "B", "MASUK"]
    lulus += 1

    # ---------------------------------------------------------------- 9
    cetak_judul(9, "Tree dipakai nyata untuk cari slot kosong")
    s4 = ParkingService(JamTetap())
    print("  cari motor ->", s4.find_available_slot("MOTOR").code)
    print("  cari mobil ->", s4.find_available_slot("MOBIL").code)
    assert s4.find_available_slot("MOTOR").code == "A01"
    assert s4.find_available_slot("MOBIL").code == "B01"
    s4.register_entry("T001", "MOTOR")
    print("  setelah T001 masuk ->", s4.find_available_slot("MOTOR").code)
    assert s4.find_available_slot("MOTOR").code == "A02"
    assert "[TERISI T001]" in s4.tree.render()
    lulus += 1

    # ---------------------------------------------------------------- 10
    cetak_judul(10, "Menu cari kendaraan aktif berdasarkan kunci plat")
    s5 = ParkingService(JamTetap())
    s5.register_entry("C123", "MOBIL")
    ketemu = s5.cari_kendaraan_aktif(" c 123 ")
    print(" ", ReportService(s5).hasil_pencarian(ketemu))
    assert ketemu["ok"] and ketemu["data"]["slot"] == "B01"
    s5.register_exit("C123")
    tidak = s5.cari_kendaraan_aktif("C123")
    print(" ", tidak["pesan"])
    assert not tidak["ok"]
    lulus += 1

    # ---------------------------------------------------------------- 11
    cetak_judul(11, "Plat tidak valid ditolak (termasuk '!!!')")
    s6 = ParkingService(JamTetap())
    invalid = [
        s6.register_entry("!!!", "MOTOR"),
        s6.register_entry("123", "MOBIL"),
        s6.register_entry("ABC", "MOTOR"),
        s6.register_exit("###"),
    ]
    for hasil in invalid:
        print(" ", hasil["pesan"])
    assert all(not hasil["ok"] for hasil in invalid)
    assert s6.laporan_konsistensi()["terisi"] == 0
    lulus += 1

    # ---------------------------------------------------------------- 12
    cetak_judul(12, "Previous di ujung riwayat memberi keterangan, bukan diam")
    jam7 = JamTetap()
    s7 = ParkingService(jam7)
    s7.register_entry("P001", "MOBIL")
    jam7.maju(30)
    s7.register_exit("P001")
    s7.register_entry("P002", "MOBIL")
    jam7.maju(30)
    s7.register_exit("P002")
    s7.reset_history_cursor()
    s7.history_previous()  # ke transaksi terlama
    di_head = s7.bisa_sebelumnya()
    print("  bisa_sebelumnya di head:", di_head)

    s7.reset_history_cursor()
    di_tail = s7.bisa_berikutnya()
    print("  bisa_berikutnya di tail :", di_tail)
    assert not di_head
    assert not di_tail
    lulus += 1

    # ---------------------------------------------------------------- 13
    cetak_judul(13, "Arah dihitung dari koordinat, bukan di-hardcode")
    print("  MASUK->A :", arah("MASUK", "A"))
    print("  MASUK->B :", arah("MASUK", "B"))
    print("  A->C     :", arah("A", "C"))
    print("  B->KELUAR:", arah("B", "KELUAR"))
    print("  A01      :", petunjuk_slot("A01"))
    print("  B04      :", petunjuk_slot("B04"))
    assert arah("MASUK", "A") == "KIRI"
    assert arah("MASUK", "B") == "KANAN"
    assert arah("A", "C") == "KANAN"
    assert arah("B", "KELUAR") == "KIRI"
    assert petunjuk_slot("A01") == "baris depan, sisi kiri"
    assert petunjuk_slot("B04") == "baris belakang, sisi kanan"
    lulus += 1

    # ---------------------------------------------------------------- 14
    cetak_judul(14, "Peta ASCII & petunjuk arah sesuai edge graph")
    s8 = ParkingService(JamTetap())
    s8.register_entry("V123", "MOTOR")
    laporan8 = ReportService(s8)
    rute_masuk8 = s8.cari_rute("MASUK", "A", "BFS")
    rute_keluar8 = s8.cari_rute("A", "KELUAR", "BFS")
    teks_petunjuk = laporan8.petunjuk_rute(rute_masuk8, kode_slot="A01")
    print(laporan8.peta_jalur())
    print(teks_petunjuk)
    print(laporan8.petunjuk_rute(rute_keluar8, awal_slot="A01"))
    assert "MASUK" in PETA_JALUR
    assert "MASUK" in laporan8.peta_jalur()
    assert "B-KELUAR" in laporan8.peta_jalur()
    assert "belok KIRI" in teks_petunjuk
    assert "baris depan" in teks_petunjuk
    lulus += 1

    # ---------------------------------------------------------------- 15
    cetak_judul(15, "Simulasi langkah bisa dicetak tanpa animasi")
    buf = io.StringIO()
    with redirect_stdout(buf):
        laporan8.tampilkan_simulasi(rute_masuk8, kode_slot="A01", animasi=False)
    keluaran = buf.getvalue()
    print(keluaran.strip())
    assert "[Langkah 1/3]" in keluaran
    assert "A01" in keluaran
    assert "-- SELESAI --" in keluaran
    lulus += 1

    # ---------------------------------------------------------------- 16
    cetak_judul(16, "Animasi: mobil keluar dari slot lalu lewat jalur")
    animator = AnimasiParkir(s8)
    rute_keluar8 = s8.cari_rute("A", "KELUAR", "BFS")
    frames = animator.bangun_frames(rute_keluar8, "V123", "A01")
    animator.tampilkan_frame(frames[0])
    print()
    animator.tampilkan_frame(frames[1])
    print()
    animator.tampilkan_frame(frames[-1])
    assert "🚗" in frames[0]
    assert "V123🚗" in frames[0]
    assert "🚗" not in frames[1].split("\n")[1]
    assert "[🚗A]" in frames[1]
    assert "sudah keluar dari area parkir" in frames[-1]
    lulus += 1

    # ---------------------------------------------------------------- 17
    cetak_judul(17, "Undo ditolak setelah keluar memicu antrean otomatis")
    jam8 = JamTetap()
    s9 = ParkingService(jam8)
    for i in range(1, 9):
        s9.register_entry(f"N{i:03d}", "MOTOR")
    s9.register_entry("N009", "MOTOR")
    jam8.maju(70)
    keluar3 = s9.register_exit("N001")
    print("  lanjutan :", keluar3["lanjutan"][0])
    print("  audit top:", s9.audit.peek().aksi)
    undo3 = s9.undo_last_change()
    print("  undo     :", undo3["pesan"])
    assert s9.audit.peek().aksi == "KELUAR"
    assert not undo3["ok"]
    assert "N009" in s9.active
    lulus += 1

    # ---------------------------------------------------------------- 18
    cetak_judul(18, "Struktur data tidak memakai collections/queue/heapq bawaan")
    akar = Path(__file__).resolve().parent.parent
    terlarang = {"collections", "queue", "heapq", "networkx"}
    for berkas in akar.rglob("*.py"):
        if "tests" in berkas.parts:
            continue
        pohon = ast.parse(berkas.read_text(encoding="utf-8"))
        for node in ast.walk(pohon):
            if isinstance(node, ast.ImportFrom):
                nama = [node.module or ""]
            elif isinstance(node, ast.Import):
                nama = [alias.name for alias in node.names]
            else:
                continue
            assert not terlarang & {n.split(".")[0] for n in nama}, (berkas.name, nama)
    print("  tidak ada import terlarang di", akar.name)
    lulus += 1

    # ---------------------------------------------------------------- 19
    cetak_judul(19, "FIFO per kategori: motor tidak diserobot saat mobil di depan buntu")
    jam9 = JamTetap()
    s10 = ParkingService(jam9)
    for i in range(1, 9):
        s10.register_entry(f"M{i:03d}", "MOTOR")   # 8 slot motor penuh
    for i in range(1, 8):
        s10.register_entry(f"C{i:03d}", "MOBIL")   # 7 slot mobil penuh
    s10.register_entry("C008", "MOBIL")            # antre mobil pertama (buntu)
    s10.register_entry("M009", "MOTOR")            # antre motor pertama
    jam9.maju(60)
    s10.register_exit("M001")                      # slot motor bebas, milik M009
    baru = s10.register_entry("M010", "MOTOR")     # pendatang baru tidak boleh melompat
    print("  M009 menempati :", s10.active["M009"].slot_code if "M009" in s10.active else "belum masuk")
    print("  M010           :", baru["pesan"])
    assert s10.active["M009"].slot_code == "A01"
    assert "M010" not in s10.active
    assert [plat for plat, _ in s10.waiting["MOTOR"].to_list()] == ["M010"]
    assert [plat for plat, _ in s10.waiting["MOBIL"].to_list()] == ["C008"]
    lulus += 1

    # ---------------------------------------------------------------- 20
    cetak_judul(20, "Undo membebaskan slot dan langsung dilayani antrean")
    s11 = ParkingService(JamTetap())
    for i in range(1, 9):
        s11.register_entry(f"M{i:03d}", "MOTOR")   # M008 mengisi slot motor terakhir
    s11.register_entry("M009", "MOTOR")            # antre
    diundo = s11.undo_last_change()                # batalkan M008 -> M009 harus langsung masuk
    print("  undo M008 :", diundo["pesan"])
    print("  lanjutan  :", diundo["lanjutan"][0])
    assert diundo["ok"] and "M008" not in s11.active and "M009" in s11.active
    assert s11.laporan_konsistensi()["konsisten"]
    lulus += 1

    # ---------------------------------------------------------------- 21
    cetak_judul(21, "Undo ditolak untuk kendaraan yang masuk dari antrean")
    ditolak = s11.undo_last_change()               # puncak stack: M009 dari antrean
    print("  undo M009 :", ditolak["pesan"])
    assert not ditolak["ok"]
    assert "M009" in s11.active                    # tidak hilang dari sistem
    assert s11.laporan_konsistensi()["konsisten"]
    lulus += 1

    # ---------------------------------------------------------------- 22
    cetak_judul(22, "Jam sistem mundur saat keluar tidak membuat program crash")
    jam10 = JamTetap()
    s12 = ParkingService(jam10)
    s12.register_entry("B123", "MOTOR")
    jam10.maju(-5)                                 # jam keluar lebih awal dari jam masuk
    keluar_mundur = s12.register_exit("B123")
    print("  keluar:", keluar_mundur["pesan"])
    assert keluar_mundur["ok"] and "tarif Rp2.000" in keluar_mundur["pesan"]
    lulus += 1

    # ------------------------------------------------------- contoh tampilan
    cetak_judul(23, "Contoh keluaran denah, tree & jalur zona")
    demo = ParkingService(JamTetap(9, 15))
    demo.register_entry("B123", "MOTOR")
    demo.register_entry("D456", "MOBIL")
    demo.register_entry("F789", "MOTOR")
    laporan_demo = ReportService(demo)
    print(laporan_demo.denah())
    print()
    print(laporan_demo.pohon_zona())
    print()
    print(laporan_demo.jalur_zona())

    print("\n" + "=" * 58)
    print(f"SEMUA {lulus} SKENARIO LULUS")
    print("=" * 58)


if __name__ == "__main__":
    utama()
