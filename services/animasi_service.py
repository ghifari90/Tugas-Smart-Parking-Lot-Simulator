"""Animasi mobil keluar dari slot lalu menyusuri jalur graph.

Pemilik tugas: Ghifari
Dipanggil menu 11 saja. Tidak mengubah alur masuk/keluar di menu 6.
"""
from __future__ import annotations

import os
import time
from typing import Optional

from services.parking_service import ParkingService

JALUR_TEMPLATE = " JALUR  : [MASUK]----[A]----[C]----[B]----[KELUAR]"


class AnimasiParkir:
    def __init__(self, service: ParkingService, kecepatan: float = 0.5) -> None:
        self.service = service
        self.kecepatan = kecepatan
        self.mobil = "🚗"
        self._fallback = False

    # ---------------------------------------------------------------- simbol
    def _simbol(self) -> str:
        return ">>" if self._fallback else self.mobil

    def _cetak(self, teks: str) -> None:
        """Cetak frame. Kalau terminal tidak bisa emoji, ganti ke '>>'."""
        try:
            print(teks)
        except UnicodeEncodeError:
            if not self._fallback:
                self._fallback = True
            print(teks.replace(self.mobil, ">>"))

    # ----------------------------------------------------------------- baris
    def _baris_slot(self, kode_slot: str, ada_mobil: bool, plat: str = "") -> str:
        zona = kode_slot[0] if kode_slot else ""
        for zone in self.service.zones:
            if zone.code != zona:
                continue
            bagian = []
            for slot in zone.slots:
                if ada_mobil and slot.code == kode_slot:
                    isi = f"{plat}{self._simbol()}" if plat else self._simbol()
                else:
                    isi = " " * (len(plat) + len(self._simbol()))
                bagian.append(f"[{slot.code} {isi}]")
            return f" SLOT {zona} : " + " ".join(bagian)
        return ""

    def _baris_jalur(self, posisi: Optional[str] = None) -> str:
        if posisi is None:
            return JALUR_TEMPLATE
        return JALUR_TEMPLATE.replace(
            f"[{posisi}]", f"[{self._simbol()}{posisi}]", 1
        )

    # ----------------------------------------------------------------- frame
    def frame_di_slot(self, plat: str, kode_slot: str) -> str:
        return "\n".join(
            [
                "--- Frame 1: masih parkir ---",
                self._baris_slot(kode_slot, True, plat),
                self._baris_jalur(),
                f"         {plat} masih parkir di {kode_slot}",
            ]
        )

    def frame_keluar_slot(self, plat: str, kode_slot: str, zona: str) -> str:
        return "\n".join(
            [
                "--- Frame 2: keluar dari slot ---",
                self._baris_slot(kode_slot, False, plat) + "   <- slot sekarang kosong",
                self._baris_jalur(zona),
                f"         {plat} keluar dari {kode_slot}, menuju Zona {zona}",
            ]
        )

    def frame_jalur(self, plat: str, posisi: str, kode_slot: Optional[str] = None) -> str:
        baris = ["--- Frame: di jalur ---"]
        if kode_slot:
            baris.append(self._baris_slot(kode_slot, False, plat))
        baris.append(self._baris_jalur(posisi))
        baris.append(f"         {plat} sedang melewati {posisi}")
        return "\n".join(baris)

    def frame_selesai(self, plat: str) -> str:
        return "\n".join(
            [
                "--- Frame akhir: sampai di gerbang ---",
                self._baris_jalur("KELUAR"),
                f"         {plat} sudah keluar dari area parkir.",
            ]
        )

    # --------------------------------------------------------------- builder
    def bangun_frames(
        self, rute: list[str], plat: str, kode_slot: Optional[str] = None
    ) -> list[str]:
        """Susun frames. Ada slot -> animasi keluar. Tanpa slot -> jalur saja."""
        if not rute:
            return []
        nama = plat or "KENDARAAN"

        if kode_slot:
            zona = rute[0] if rute[0] in ("A", "B", "C") else kode_slot[0]
            frames = [
                self.frame_di_slot(nama, kode_slot),
                self.frame_keluar_slot(nama, kode_slot, zona),
            ]
            for posisi in rute[1:-1]:
                frames.append(self.frame_jalur(nama, posisi, kode_slot))
            frames.append(self.frame_selesai(nama))
            return frames

        frames = [self.frame_jalur(nama, rute[0])]
        for posisi in rute[1:]:
            frames.append(self.frame_jalur(nama, posisi))
        return frames

    # --------------------------------------------------------------- penayang
    def tampilkan_frame(self, frame: str) -> None:
        """Cetak satu frame dengan fallback emoji -> '>>' bila perlu."""
        self._cetak(frame)

    def jalankan(
        self, rute: list[str], plat: str, kode_slot: Optional[str] = None
    ) -> None:
        frames = self.bangun_frames(rute, plat, kode_slot)
        if not frames:
            print("Rute tidak tersedia.")
            return

        for frame in frames:
            os.system("cls" if os.name == "nt" else "clear")
            self.tampilkan_frame(frame)
            time.sleep(self.kecepatan)
