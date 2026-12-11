from __future__ import annotations

from dataclasses import dataclass

from editor.model.Point import Point


@dataclass(frozen=True, slots=True)
class GeometrySnapshot:
    """Точное геометрическое состояние объекта и его участников."""

    first: Point
    second: Point
    children: tuple[GeometrySnapshot, ...] = ()

    def translated(self, dx: float, dy: float) -> GeometrySnapshot:
        return GeometrySnapshot(
            self.first.translated(dx, dy),
            self.second.translated(dx, dy),
            tuple(child.translated(dx, dy) for child in self.children),
        )
