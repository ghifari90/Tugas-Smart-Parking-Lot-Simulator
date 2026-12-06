"""Pemilik tugas: Ghifari
Dipakai hanya oleh ReportService untuk menu simulasi arah.
"""
from __future__ import annotations

# Posisi relatif tiap vertex. Angka tidak dipakai program lain, cuma pembanding arah.
KOORDINAT = {
    "MASUK": (0, 0),
    "A": (-2, 1),
    "B": (2, 1),
    "C": (0, 2),
    "KELUAR": (0, 4),
}

# Raw string supaya backslash tidak dianggap escape Python.
PETA_JALUR = r"""
                      [MASUK]
                     /        \
              KIRI  v          v  KANAN
                  [A] ------> [B]
                    \       /   |
                     v     v    |
                       [C]      |  KIRI
                                v
                           [KELUAR]
"""


def arah(dari: str, ke: str) -> str:
    """Bandingkan koordinat dua vertex -> KIRI / KANAN / MAJU / MUNDUR."""
    awal = KOORDINAT.get(dari.strip().upper())
    tujuan = KOORDINAT.get(ke.strip().upper())
    if awal is None or tujuan is None:
        return "-"

    dx = tujuan[0] - awal[0]
    dy = tujuan[1] - awal[1]
    if dx < 0:
        return "KIRI"
    if dx > 0:
        return "KANAN"
    if dy > 0:
        return "MAJU"
    if dy < 0:
        return "MUNDUR"
    return "LURUS"


def petunjuk_slot(kode_slot: str) -> str:
    """Keterangan singkat posisi slot: A01 -> baris depan, sisi kiri."""
    try:
        nomor = int(kode_slot.strip()[-2:])
    except (ValueError, IndexError):
        return "lihat denah slot"

    baris = "depan" if nomor <= 3 else "belakang"
    sisi = "kiri" if nomor % 2 == 1 else "kanan"
    return f"baris {baris}, sisi {sisi}"
