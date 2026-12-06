"""Helper pembacaan & validasi input CLI."""
from __future__ import annotations

from typing import Iterable, Optional


def baca_teks(prompt: str) -> str:
    while True:
        nilai = input(prompt).strip()
        if nilai:
            return nilai
        print("Input tidak boleh kosong. Silakan coba lagi.")


def baca_pilihan(prompt: str, pilihan: Iterable[str]) -> str:
    valid = [str(p) for p in pilihan]
    while True:
        nilai = input(prompt).strip()
        if nilai in valid:
            return nilai
        print(f"Pilihan harus salah satu dari: {', '.join(valid)}")


def baca_angka(prompt: str, bawah: Optional[int] = None, atas: Optional[int] = None) -> int:
    while True:
        teks = input(prompt).strip()
        try:
            nilai = int(teks)
        except ValueError:
            print("Masukkan angka yang valid.")
            continue
        if bawah is not None and nilai < bawah:
            print(f"Nilai minimal {bawah}.")
            continue
        if atas is not None and nilai > atas:
            print(f"Nilai maksimal {atas}.")
            continue
        return nilai


def jeda() -> None:
    input("Tekan Enter untuk melanjutkan...")
