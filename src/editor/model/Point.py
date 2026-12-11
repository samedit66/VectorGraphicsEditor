from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Point:
    """Неизменяемая позиция в координатах рисунка."""

    x: float
    y: float

    def translated(self, dx: float, dy: float) -> Point:
        """Возвращает смещённую точку, не изменяя исходную."""
        return Point(self.x + dx, self.y + dy)
