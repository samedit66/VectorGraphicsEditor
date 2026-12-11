from __future__ import annotations

from collections.abc import Iterable

from editor.model.Point import Point


class Bounds:
    """Границы, заданные двумя точками с сохранением их порядка."""

    def __init__(self, first: Point, second: Point) -> None:
        self.first: Point = first
        self.second: Point = second

    @classmethod
    def enclosing(cls, bounds: Iterable[Bounds]) -> Bounds:
        """Создаёт область, охватывающую все границы, не изменяя их."""
        iterator = iter(bounds)
        try:
            initial = next(iterator)
        except StopIteration:
            raise ValueError("Нельзя вычислить границы пустого набора") from None

        x1 = min(initial.first.x, initial.second.x)
        y1 = min(initial.first.y, initial.second.y)
        x2 = max(initial.first.x, initial.second.x)
        y2 = max(initial.first.y, initial.second.y)
        for item_bounds in iterator:
            x1 = min(x1, item_bounds.first.x, item_bounds.second.x)
            y1 = min(y1, item_bounds.first.y, item_bounds.second.y)
            x2 = max(x2, item_bounds.first.x, item_bounds.second.x)
            y2 = max(y2, item_bounds.first.y, item_bounds.second.y)
        return cls(Point(x1, y1), Point(x2, y2))

    def move(self, dx: float, dy: float) -> None:
        """Смещает обе точки границ на заданную дельту."""
        self.first = self.first.translated(dx, dy)
        self.second = self.second.translated(dx, dy)
