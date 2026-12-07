"""Smart Parking Lot Simulator - aplikasi CLI.

Cara jalankan:
    cd mini_project
    python main.py

Pembagian tugas kelompok:
  1. Albiriva - data slot/zona/kendaraan, Array List, Dictionary, Set
  2. Anasya   - Queue, Doubly Linked List, proses masuk-keluar
  3. Ghifari  - Graph (dipakai saat masuk/keluar), Stack, Tree, laporan
"""
from __future__ import annotations

from services.animasi_service import AnimasiParkir
from services.parking_service import ParkingService
from services.report_service import ReportService
from utils.input_helper import baca_angka, baca_pilihan, baca_teks, jeda


def menu_utama() -> None:
    print("=" * 58)
    print("     SMART PARKING LOT SIMULATOR - CLI")
    print("=" * 58)
    print("1.  Lihat denah, status slot & hierarki zona")
    print("2.  Kendaraan masuk")
    print("3.  Cari kendaraan aktif berdasarkan plat")
    print("4.  Lihat antrean kendaraan")
    print("5.  Proses antrean berikutnya")
    print("6.  Kendaraan keluar")
    print("7.  Riwayat transaksi (navigasi)")
    print("8.  Audit / Undo perubahan terakhir")
    print("9.  Jalur antar zona (BFS / DFS)")
    print("10. Laporan ringkas & cek konsistensi")
    print("11. Simulasi arah kendaraan")
    print("0.  Keluar")


def aksi_masuk(service: ParkingService) -> None:
    plat = baca_teks("Plat nomor kendaraan (contoh B1234XYZ): ")
    print("Kategori: 1) MOTOR   2) MOBIL")
    pilihan = baca_pilihan("Pilih kategori [1/2]: ", ["1", "2"])
    kategori = "MOTOR" if pilihan == "1" else "MOBIL"
    hasil = service.register_entry(plat, kategori)
    print(("[OK] " if hasil["ok"] else "[GAGAL] ") + hasil["pesan"])


def aksi_cari(service: ParkingService, laporan: ReportService) -> None:
    plat = baca_teks("Plat yang ingin dicari: ")
    hasil = service.cari_kendaraan_aktif(plat)
    print(laporan.hasil_pencarian(hasil))


def aksi_keluar(service: ParkingService, laporan: ReportService) -> None:
    plat = baca_teks("Plat nomor yang akan keluar: ")
    hasil = service.register_exit(plat)
    print(("[OK] " if hasil["ok"] else "[GAGAL] ") + hasil["pesan"])
    if hasil["ok"]:
        print("\n-- Pemrosesan antrean otomatis --")
        for pesan in hasil["lanjutan"]:
            print("  " + pesan)
        print("\n" + laporan.semua_riwayat())


def aksi_riwayat(service: ParkingService, laporan: ReportService) -> None:
    if service.history.is_empty():
        print("Riwayat masih kosong. Silakan proses kendaraan keluar terlebih dahulu.")
        return

    service.reset_history_cursor()
    while True:
        print("\n" + laporan.riwayat_saat_ini(service.history_current()))
        print("-" * 58)
        print("1. Sebelumnya (previous)   2. Berikutnya (next)")
        print("3. Kembali ke terbaru      0. Kembali ke menu utama")
        pilih = baca_pilihan("Pilih: ", ["0", "1", "2", "3"])
        if pilih == "0":
            break
        if pilih == "1":
            if not service.bisa_sebelumnya():
                print("Sudah berada di transaksi terlama.")
            else:
                print("-> " + str(service.history_previous()))
        elif pilih == "2":
            if not service.bisa_berikutnya():
                print("Sudah berada di transaksi terbaru.")
            else:
                print("-> " + str(service.history_next()))
        else:
            service.reset_history_cursor()
            print("Kursor kembali ke transaksi terbaru.")


def aksi_undo(service: ParkingService, laporan: ReportService) -> None:
    print(laporan.audit_teratas())
    print("-" * 58)
    print("Catatan: undo hanya untuk perubahan MASUK terakhir yang belum")
    print("         memicu transaksi lanjutan (mis. proses keluar).")
    print("         Kendaraan yang masuk dari antrean tidak bisa di-undo.")
    pilih = baca_pilihan("Batalkan perubahan terakhir? [y/N]: ", ["y", "Y", "n", "N"])
    if pilih in ("y", "Y"):
        hasil = service.undo_last_change()
        print(("[OK] " if hasil["ok"] else "[GAGAL] ") + hasil["pesan"])
        for pesan in hasil.get("lanjutan", []):
            print("  " + pesan)
    else:
        print("Undo dibatalkan.")


def aksi_rute(service: ParkingService, laporan: ReportService) -> None:
    print(laporan.graph())
    print()
    print(laporan.jalur_zona())
    print("\nVertex tersedia: MASUK, A, B, C, KELUAR")
    start = baca_teks("Dari vertex: ")
    goal = baca_teks("Ke vertex: ")
    metode = baca_pilihan("Metode [1] BFS / [2] DFS: ", ["1", "2"])
    nama_metode = "BFS" if metode == "1" else "DFS"
    try:
        jalur = service.cari_rute(start, goal, nama_metode)
        print(laporan.rute(start.strip().upper(), goal.strip().upper(), nama_metode, jalur))
    except ValueError as err:
        print(f"[GAGAL] {err}")


def aksi_simulasi(service: ParkingService, laporan: ReportService) -> None:
    print(laporan.peta_jalur())
    print("\n1. Pilih kendaraan aktif")
    print("2. Coba rute bebas")
    print("3. Kembali")
    pilih = baca_pilihan("Pilih: ", ["1", "2", "3"])
    if pilih == "3":
        return

    jalur_masuk = None
    jalur_keluar = None
    kode_slot = None
    plat = ""

    if pilih == "1":
        if not service.active:
            print("Belum ada kendaraan aktif. Daftarkan kendaraan dulu lewat menu 2.")
            return
        print("\nKendaraan aktif:")
        daftar_plat = list(service.active)
        for i, plat in enumerate(daftar_plat, start=1):
            kendaraan = service.active[plat]
            print(f"  {i}. {plat:<10} {kendaraan.kategori:<5} {kendaraan.slot_code}")
        nomor = baca_angka("Pilih nomor kendaraan: ", 1, len(daftar_plat))
        plat = daftar_plat[nomor - 1]
        kode_slot = service.active[plat].slot_code
        zona = kode_slot[0]  # kode slot A01 -> zona A

        jalur_masuk = service.cari_rute("MASUK", zona, "BFS")
        jalur_keluar = service.cari_rute(zona, "KELUAR", "BFS")

        print("\nRute masuk:")
        print(laporan.petunjuk_rute(jalur_masuk, kode_slot=kode_slot))
        print("\nRute keluar (prediksi):")
        print(laporan.petunjuk_rute(jalur_keluar, awal_slot=kode_slot))
    else:
        start = baca_teks("Dari vertex: ")
        goal = baca_teks("Ke vertex: ")
        metode = baca_pilihan("Metode [1] BFS / [2] DFS: ", ["1", "2"])
        nama = "BFS" if metode == "1" else "DFS"
        try:
            jalur_masuk = service.cari_rute(start, goal, nama)
        except ValueError as err:
            print(f"[GAGAL] {err}")
            return
        print("\n" + laporan.petunjuk_rute(jalur_masuk))

    pakai_animasi = baca_pilihan(
        "Pakai animasi mobil? [y/N]: ", ["y", "Y", "n", "N"]
    )
    animasi = pakai_animasi in ("y", "Y")

    animator = AnimasiParkir(service)

    if jalur_keluar and kode_slot:
        print("\n-- ANIMASI: KELUAR DARI SLOT --")
        if animasi:
            animator.jalankan(jalur_keluar, plat, kode_slot)
        else:
            laporan.tampilkan_simulasi(
                jalur_keluar, awal_slot=kode_slot, animasi=False
            )
    elif jalur_masuk:
        print("\n-- SIMULASI --")
        if animasi:
            animator.jalankan(jalur_masuk, plat)
        else:
            laporan.tampilkan_simulasi(jalur_masuk, animasi=False)


def jalankan() -> None:
    service = ParkingService()
    laporan = ReportService(service)

    while True:
        menu_utama()
        pilih = baca_pilihan("\nPilih menu [0-11]: ", [str(i) for i in range(12)])

        if pilih == "0":
            print("Terima kasih! Program selesai.")
            break

        if pilih == "1":
            print()
            print(laporan.denah())
            print()
            print(laporan.pohon_zona())
            print()
            print(laporan.jalur_zona())
        elif pilih == "2":
            aksi_masuk(service)
        elif pilih == "3":
            aksi_cari(service, laporan)
        elif pilih == "4":
            print(laporan.antrean())
        elif pilih == "5":
            for pesan in service.process_waiting_queue():
                print("  " + pesan)
        elif pilih == "6":
            aksi_keluar(service, laporan)
        elif pilih == "7":
            aksi_riwayat(service, laporan)
        elif pilih == "8":
            aksi_undo(service, laporan)
        elif pilih == "9":
            aksi_rute(service, laporan)
        elif pilih == "10":
            print(laporan.ringkasan())
        elif pilih == "11":
            aksi_simulasi(service, laporan)

        print()
        jeda()


if __name__ == "__main__":
    try:
        jalankan()
    except (KeyboardInterrupt, EOFError):
        print("\nProgram dihentikan oleh pengguna.")
