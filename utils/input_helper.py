"""Helper pembacaan & validasi input CLI."""
from __future__ import annotations

from typing import Iterable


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


def jeda() -> None:
    input("Tekan Enter untuk melanjutkan...")
