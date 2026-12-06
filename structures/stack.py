"""Stack audit/undo perubahan status slot (LIFO).

Pemilik tugas: Ghifari
Implementasi: linked node sendiri, top menjadi simpul teratas.
"""
from __future__ import annotations

from typing import Any, Optional

from models.node import StackNode


class AuditStack:
    def __init__(self) -> None:
        self.top: Optional[StackNode] = None
        self.size = 0

    def push(self, data: Any) -> None:
        node = StackNode(data)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self) -> Optional[Any]:
        if self.top is None:
            return None
        node = self.top
        self.top = node.next
        self.size -= 1
        node.next = None
        return node.data

    def peek(self) -> Optional[Any]:
        return self.top.data if self.top else None

    def is_empty(self) -> bool:
        return self.size == 0

    def to_list(self) -> list[Any]:
        """Urutan dari top ke bawah ( undo akan dibaca dari sini )."""
        hasil = []
        node = self.top
        while node is not None:
            hasil.append(node.data)
            node = node.next
        return hasil

    def __len__(self) -> int:
        return self.size
