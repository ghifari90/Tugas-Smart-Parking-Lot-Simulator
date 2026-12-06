"""Model data Smart Parking Lot Simulator.

Pemilik tugas: Albiriva
Cakupan: Slot, Zona, Kendaraan, Transaksi + Array List, Dictionary, Set.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from math import ceil
from typing import Optional

KATEGORI_MOTOR = "MOTOR"
KATEGORI_MOBIL = "MOBIL"
KATEGORI_VALID = (KATEGORI_MOTOR, KATEGORI_MOBIL)

# Tarif sederhana sesuai ketentuan: dihitung per jam.
TARIF_PER_JAM = {KATEGORI_MOTOR: 2000, KATEGORI_MOBIL: 5000}

POLA_PLAT = re.compile(r"^[A-Z0-9]{3,12}$")


def normalisasi_plat(plat: str) -> str:
    """Hilangkan spasi dan samakan huruf besar, mis. ' b 123 ' -> 'B123'."""
    return "".join(plat.split()).upper()


def validasi_plat(plat: str) -> tuple[bool, str]:
    """Terima plat seperti B123 / AB1234CD, tolak '!!!' atau '123' saja."""
    bersih = normalisasi_plat(plat)
    if not bersih:
        return False, "Plat tidak boleh kosong."
    if not POLA_PLAT.fullmatch(bersih):
        return False, "Plat hanya boleh berisi huruf A-Z dan angka 0-9 (3-12 karakter)."
    if not any(karakter.isalpha() for karakter in bersih):
        return False, "Plat harus memuat minimal satu huruf."
    if not any(karakter.isdigit() for karakter in bersih):
        return False, "Plat harus memuat minimal satu angka."
    return True, bersih


def format_rupiah(nilai: int) -> str:
    """Format angka menjadi 'Rp5.000'."""
    return f"Rp{nilai:,}".replace(",", ".")


@dataclass
class Vehicle:
    """Data kendaraan yang sedang aktif di area parkir."""

    plat: str
    kategori: str
    slot_code: str
    jam_masuk: datetime

    def __post_init__(self) -> None:
        valid, pesan = validasi_plat(self.plat)
        if not valid:
            raise ValueError(pesan)
        self.plat = pesan
        self.kategori = self.kategori.upper()
        if self.kategori not in KATEGORI_VALID:
            raise ValueError(f"Kategori tidak dikenal: {self.kategori}")


@dataclass
class Slot:
    """Satu slot parkir. Kumpulannya disimpan sebagai Array List."""

    code: str
    zone: str
    kategori: str
    penghuni: Optional[str] = None

    @property
    def kosong(self) -> bool:
        return self.penghuni is None

    def tempati(self, plat: str) -> None:
        if not self.kosong:
            raise ValueError(f"Slot {self.code} sudah terisi oleh {self.penghuni}")
        self.penghuni = normalisasi_plat(plat)

    def bebaskan(self) -> None:
        self.penghuni = None

    def status(self) -> str:
        return "KOSONG" if self.kosong else f"TERISI ({self.penghuni})"


@dataclass
class Zone:
    """Zona parkir yang menampung Array List Slot."""

    code: str
    nama: str
    slots: list[Slot] = field(default_factory=list)

    def tambah_slot(self, slot: Slot) -> None:
        self.slots.append(slot)

    def slot_kosong(self, kategori: Optional[str] = None) -> list[Slot]:
        return [
            slot for slot in self.slots
            if slot.kosong and (kategori is None or slot.kategori == kategori)
        ]


@dataclass
class Transaction:
    """Satu catatan riwayat masuk-keluar (disimpan di Doubly Linked List)."""

    plat: str
    kategori: str
    slot_code: str
    zone: str
    jam_masuk: datetime
    jam_keluar: Optional[datetime] = None
    tarif: int = 0

    @property
    def durasi_menit(self) -> int:
        if self.jam_keluar is None:
            return 0
        return max(0, int((self.jam_keluar - self.jam_masuk).total_seconds() // 60))

    def tutup(self, jam_keluar: datetime) -> int:
        if jam_keluar < self.jam_masuk:
            raise ValueError("Jam keluar tidak boleh sebelum jam masuk")
        self.jam_keluar = jam_keluar
        # Pembulatan ke atas, minimal 1 jam.
        lama_jam = max(1, ceil((jam_keluar - self.jam_masuk).total_seconds() / 3600))
        self.tarif = lama_jam * TARIF_PER_JAM[self.kategori]
        return self.tarif

    def ringkas(self) -> str:
        keluar = self.jam_keluar.strftime("%H:%M") if self.jam_keluar else "-"
        return (
            f"{self.plat:<10} {self.slot_code:<5} {self.zone:<4} "
            f"{self.jam_masuk.strftime('%H:%M')}->{keluar:<5} "
            f"{format_rupiah(self.tarif)}"
        )


@dataclass
class SlotSnapshot:
    """Catatan audit untuk Stack undo (Ghifari)."""

    aksi: str
    slot_code: str
    plat_sebelum: Optional[str]
    plat_sesudah: Optional[str]
    waktu: datetime
    keterangan: str = ""

    def ringkas(self) -> str:
        return (
            f"{self.waktu.strftime('%H:%M:%S')} {self.aksi:<6} {self.slot_code:<5} "
            f"{(self.plat_sebelum or '-'):<10} -> {(self.plat_sesudah or '-'):<10} "
            f"{self.keterangan}"
        )
