from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass(eq=False)
class DoublyNode:
    data: Any
    prev: Optional["DoublyNode"] = None
    next: Optional["DoublyNode"] = None


@dataclass(eq=False)
class StackNode:
    data: Any
    next: Optional["StackNode"] = None


@dataclass(eq=False)
class QueueNode:
    data: Any
    next: Optional["QueueNode"] = None


@dataclass(eq=False)
class TreeNode:
    label: str
    children: list["TreeNode"] = field(default_factory=list)
    # data dipakai node slot supaya Tree bisa dipakai untuk pencarian nyata.
    data: Any = None

    def tambah_anak(self, label: str, data: Any = None) -> "TreeNode":
        anak = TreeNode(label, data=data)
        self.children.append(anak)
        return anak

    def cari_anak(self, label: str) -> Optional["TreeNode"]:
        for anak in self.children:
            if anak.label == label:
                return anak
        return None
