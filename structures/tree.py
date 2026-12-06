"""Tree hierarki Zona -> Kategori -> Slot.

Pemilik tugas: Ghifari
Tree ini bukan hiasan: node slot menyimpan objek Slot asli, sehingga
cari_slot_kosong() dipakai ParkingService untuk mencari slot berdasarkan
kategori. Denah berjenjang juga diambil dari struktur yang sama.
"""
from __future__ import annotations

from typing import Any, Iterable, Optional

from models.node import TreeNode


class CategoryTree:
    def __init__(self, root_label: str = "SMART PARKING") -> None:
        self.root = TreeNode(root_label)

    def insert_path(self, labels: Iterable[str], data: Any = None) -> TreeNode:
        node = self.root
        daftar = list(labels)
        for i, label in enumerate(daftar):
            anak = node.cari_anak(label)
            if anak is None:
                # Hanya simpan data di node terakhir (node slot).
                anak = node.tambah_anak(label, data if i == len(daftar) - 1 else None)
            elif i == len(daftar) - 1 and data is not None:
                anak.data = data
            node = anak
        return node

    def cari_slot_kosong(self, kategori: str) -> Optional[Any]:
        """Turun root -> zona -> kategori -> slot, ambil slot kosong pertama."""
        kategori = kategori.upper()
        for zona in self.root.children:
            for cabang_kategori in zona.children:
                if cabang_kategori.label != kategori:
                    continue
                for node_slot in cabang_kategori.children:
                    slot = node_slot.data
                    if slot is not None and getattr(slot, "kosong", False):
                        return slot
        return None

    def lines(self) -> list[str]:
        hasil: list[str] = []

        def kunjung(node: TreeNode, level: int) -> None:
            awalan = "" if level == 0 else "  " * (level - 1) + "+-- "
            label = node.label
            slot = node.data
            if slot is not None and hasattr(slot, "kosong"):
                label += " [KOSONG]" if slot.kosong else f" [TERISI {slot.penghuni}]"
            hasil.append(awalan + label)
            for anak in node.children:
                kunjung(anak, level + 1)

        kunjung(self.root, 0)
        return hasil

    def render(self) -> str:
        return "\n".join(self.lines())
