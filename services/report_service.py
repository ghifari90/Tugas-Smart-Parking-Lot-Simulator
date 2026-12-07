"""Format laporan/denah untuk CLI.

Pemilik tugas: Ghifari (integrasi laporan).
"""
from __future__ import annotations

import os
import time

from models.data_model import format_rupiah
from models.layout import PETA_JALUR, arah, petunjuk_slot
from services.parking_service import ParkingService


class ReportService:
    def __init__(self, service: ParkingService) -> None:
        self.service = service

    def denah(self) -> str:
        garis = ["DENAH & STATUS SLOT PARKIR", "=" * 58]
        for zone in self.service.zones:
            garis.append("")
            garis.append(f"{zone.nama} [{zone.code}]")
            for slot in zone.slots:
                tanda = "." if slot.kosong else "X"
                garis.append(
                    f"  [{tanda}] {slot.code:<5} {slot.kategori:<5} {slot.status()}"
                )

        laporan = self.service.laporan_konsistensi()
        garis.append("")
        garis.append("-" * 58)
        garis.append(
            f"Total {laporan['total_slot']} slot | "
            f"Kosong {laporan['kosong']} | Terisi {laporan['terisi']}"
        )
        garis.append("Keterangan: [.] kosong, [X] terisi")
        return "\n".join(garis)

    def pohon_zona(self) -> str:
        return (
            "HIERARKI ZONA (TREE - dipakai untuk cari slot kosong)\n"
            + "=" * 58
            + "\n"
            + self.service.tree.render()
        )

    def antrean(self) -> str:
        garis = ["ANTREAN KENDARAAN (FIFO per kategori)", "=" * 58]
        ada = False
        for kategori, antrean in self.service.waiting.items():
            data = antrean.to_list()
            if not data:
                continue
            ada = True
            garis.append(f"{kategori}:")
            for i, (plat, _) in enumerate(data, start=1):
                garis.append(f"  {i}. {plat}")
            garis.append(f"  Front: {data[0][0]}   Rear: {data[-1][0]}")
        if not ada:
            garis.append("Antrean kosong.")
        return "\n".join(garis)

    def hasil_pencarian(self, hasil: dict) -> str:
        if not hasil["ok"]:
            return "[GAGAL] " + hasil["pesan"]
        data = hasil["data"]
        garis = [
            "[OK] " + hasil["pesan"],
            "-" * 58,
            f"  Plat       : {data['plat']}",
            f"  Kategori   : {data['kategori']}",
            f"  Slot       : {data['slot']} (Zona {data['zone']})",
            f"  Jam masuk  : {data['jam_masuk']}",
            f"  Rute keluar: {data['rute_keluar']}",
        ]
        return "\n".join(garis)

    def riwayat_saat_ini(self, transaksi) -> str:
        if transaksi is None:
            return "Riwayat masih kosong."
        return (
            "RIWAYAT TRANSAKSI (navigasi previous/next)\n"
            + "=" * 58
            + "\n"
            + f"  -> {transaksi.ringkas()}"
        )

    def semua_riwayat(self) -> str:
        data = self.service.history.to_list()
        if not data:
            return "RIWAYAT TRANSAKSI\n" + "=" * 58 + "\nBelum ada transaksi keluar."
        garis = ["SEMUA RIWAYAT TRANSAKSI", "=" * 58]
        for trx in data:
            garis.append("  " + trx.ringkas())
        return "\n".join(garis)

    def rute(self, start: str, goal: str, metode: str, jalur) -> str:
        if jalur is None:
            return f"Tidak ada jalur dari {start} ke {goal}."
        return f"Jalur {metode.upper()} {start} -> {goal}:\n  " + " -> ".join(jalur)

    def graph(self) -> str:
        return "GRAPH JALUR PARKIR (adjacency list)\n" + "=" * 58 + "\n" + "\n".join(
            self.service.graph.adjacency_lines()
        )

    def jalur_zona(self) -> str:
        garis = [
            "JALUR PARKIR PER ZONA (dihitung dari graph memakai BFS)",
            "=" * 58,
        ]
        for kode, masuk, keluar in self.service.jalur_per_zona():
            garis.append(f"  Zona {kode}")
            garis.append(f"    Masuk  : {masuk}")
            garis.append(f"    Keluar : {keluar}")
        return "\n".join(garis)

    # ------------------------------------------------- visualisasi arah (menu 11)
    def peta_jalur(self) -> str:
        return (
            "PETA JALUR & ARAH\n"
            + "=" * 58
            + "\n"
            + PETA_JALUR.strip("\n")
            + "\n"
            + "-" * 58
            + "\n"
            + "Edge: MASUK-A, MASUK-B, A-C, C-B, B-KELUAR (dua arah)"
        )

    def petunjuk_rute(self, jalur, kode_slot=None, awal_slot=None) -> str:
        """Ubah list vertex jadi instruksi belok kiri/kanan."""
        if not jalur:
            return "Rute tidak tersedia."

        garis = ["PETUNJUK ARAH", "-" * 58]
        for i in range(len(jalur) - 1):
            dari, ke = jalur[i], jalur[i + 1]
            if i == 0 and awal_slot:
                garis.append(
                    f"  1. Dari {awal_slot}, keluar Zona {dari}, "
                    f"belok {arah(dari, ke)} ke {ke}"
                )
            else:
                garis.append(f"  {i + 1}. Dari {dari}, belok {arah(dari, ke)} ke {ke}")

        if kode_slot:
            garis.append(
                f"  {len(jalur)}. Parkir di {kode_slot} ({petunjuk_slot(kode_slot)})"
            )
        return "\n".join(garis)

    def tampilkan_simulasi(
        self, jalur, kode_slot=None, awal_slot=None, animasi: bool = False
    ) -> None:
        """Cetak simulasi langkah demi langkah. animasi=False -> tanpa jeda."""
        if not jalur:
            print("Rute tidak tersedia.")
            return

        langkah: list[str] = []
        if awal_slot:
            langkah.append(awal_slot)
        langkah.extend(jalur)
        if kode_slot:
            langkah.append(kode_slot)

        total = len(langkah)
        for i, posisi in enumerate(langkah, start=1):
            if animasi:
                os.system("cls" if os.name == "nt" else "clear")
            print(f"[Langkah {i}/{total}]")
            print(f"  >> {posisi}")
            if i < total:
                print("      |")
                print("      v")
            else:
                print("  -- SELESAI --")
            if animasi:
                time.sleep(0.4)

    def ringkasan(self) -> str:
        data = self.service.laporan_konsistensi()
        status = "KONSISTEN" if data["konsisten"] else "TIDAK KONSISTEN"
        garis = [
            "LAPORAN RINGKAS & CEK KONSISTENSI",
            "=" * 58,
            f"  Total slot            : {data['total_slot']}",
            f"  Slot kosong           : {data['kosong']}",
            f"  Slot terisi           : {data['terisi']}",
            f"  Aktif (Dictionary)    : {data['aktif_dict']}",
            f"  Plat aktif (Set)      : {data['aktif_set']}",
            f"  Menunggu (Queue)      : {data['antrean']}",
            f"  Riwayat (DLL)         : {data['riwayat']}",
            f"  Audit (Stack)         : {data['audit']}",
            f"  Total pendapatan      : {format_rupiah(data['pendapatan'])}",
            "-" * 58,
            f"  Status data: {status}",
        ]
        return "\n".join(garis)

    def audit_teratas(self) -> str:
        snapshot = self.service.audit.peek()
        if snapshot is None:
            return "Belum ada catatan audit."
        return "PERUBAHAN STATUS TERAKHIR (top stack):\n  " + snapshot.ringkas()
