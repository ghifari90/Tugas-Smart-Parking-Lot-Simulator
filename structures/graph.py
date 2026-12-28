"""Graph jalur internal parkir + BFS/DFS.

Pemilik tugas: Ghifari
Representasi: adjacency list memakai dict bawaan untuk representasi dasar,
tetapi seluruh logika vertex/edge/traversal ditulis sendiri.

Graph dipakai di alur parkir:
- saat masuk  -> rute MASUK menuju zona slot yang didapat
- saat keluar -> rute zona menuju KELUAR
"""
from __future__ import annotations

from typing import Optional

from structures.queue import WaitingQueue


class ParkingGraph:
    def __init__(self) -> None:
        self._adj: dict[str, list[str]] = {}

    def add_zone(self, nama: str) -> None:
        self._adj.setdefault(nama, [])

    def add_path(self, a: str, b: str, dua_arah: bool = True) -> None:
        if a not in self._adj or b not in self._adj:
            raise ValueError(f"Vertex tidak ditemukan: {a} / {b}")
        if b not in self._adj[a]:
            self._adj[a].append(b)
        if dua_arah and a not in self._adj[b]:
            self._adj[b].append(a)

    def zones(self) -> list[str]:
        return list(self._adj)

    def neighbors(self, zona: str) -> list[str]:
        self._validasi(zona)
        return list(self._adj[zona])

    def _validasi(self, *zona: str) -> None:
        for z in zona:
            if z not in self._adj:
                raise ValueError(f"Vertex '{z}' tidak ada di graph")

    @staticmethod
    def _rebuild(parent: dict[str, Optional[str]], goal: str) -> list[str]:
        jalur = []
        node: Optional[str] = goal
        while node is not None:
            jalur.append(node)
            node = parent[node]
        jalur.reverse()
        return jalur

    def bfs(self, start: str, goal: str) -> Optional[list[str]]:
        """Jalur PALING SINGKAT berdasarkan jumlah edge."""
        self._validasi(start, goal)
        if start == goal:
            return [start]

        antre = WaitingQueue()  # Queue buatan sendiri; collections.deque dilarang panduan.
        antre.enqueue(start)
        dikunjungi = {start}
        parent: dict[str, Optional[str]] = {start: None}

        while not antre.is_empty():
            sekarang = antre.dequeue()
            for tetangga in self._adj[sekarang]:
                if tetangga not in dikunjungi:
                    dikunjungi.add(tetangga)
                    parent[tetangga] = sekarang
                    if tetangga == goal:
                        return self._rebuild(parent, goal)
                    antre.enqueue(tetangga)
        return None

    def dfs(self, start: str, goal: str) -> Optional[list[str]]:
        """Penelusuran mendalam. Bukan jalur terpendek, sengaja beda dari BFS.

        Vertex ditandai dikunjungi saat DIPOP, bukan saat didorong, supaya
        cabang yang lebih dalam tetap sempat dieksplorasi.
        """
        self._validasi(start, goal)
        if start == goal:
            return [start]

        tumpukan = [start]
        dikunjungi: set[str] = set()
        parent: dict[str, Optional[str]] = {start: None}

        while tumpukan:
            sekarang = tumpukan.pop()
            if sekarang == goal:
                return self._rebuild(parent, goal)
            if sekarang in dikunjungi:
                continue
            dikunjungi.add(sekarang)

            for tetangga in reversed(self._adj[sekarang]):
                if tetangga not in dikunjungi:
                    parent[tetangga] = sekarang
                    tumpukan.append(tetangga)
        return None

    def adjacency_lines(self) -> list[str]:
        hasil = []
        for zona in self._adj:
            tetangga = ", ".join(self._adj[zona]) if self._adj[zona] else "-"
            hasil.append(f"  {zona:<8} -> {tetangga}")
        return hasil
