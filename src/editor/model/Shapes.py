import math

from editor.model.DrawingObject import Shape
from editor.model.Point import Point


LINE_HIT_TOLERANCE: float = 5


class Line(Shape):
    """Отрезок между двумя концами bounds."""

    def in_body(self, point: Point) -> bool:
        bounds = self.bounds

        dx = bounds.second.x - bounds.first.x
        dy = bounds.second.y - bounds.first.y
        length_squared = dx * dx + dy * dy

        if length_squared == 0:
            return (
                math.hypot(point.x - bounds.first.x, point.y - bounds.first.y)
                < LINE_HIT_TOLERANCE
            )
        
        projection = (
            (point.x - bounds.first.x) * dx + (point.y - bounds.first.y) * dy
        ) / length_squared
        projection = max(0, min(1, projection))
        nearest = bounds.first.translated(projection * dx, projection * dy)
        return math.hypot(point.x - nearest.x, point.y - nearest.y) < LINE_HIT_TOLERANCE


class Rectangle(Shape):
    """Прямоугольник; граница и вырожденная область не входят в тело."""

    def in_body(self, point: Point) -> bool:
        bounds = self.bounds
        return (
            min(bounds.first.x, bounds.second.x)
            < point.x
            < max(bounds.first.x, bounds.second.x)
            and min(bounds.first.y, bounds.second.y)
            < point.y
            < max(bounds.first.y, bounds.second.y)
        )


class Ellipse(Shape):
    """Эллипс; граница входит в тело, вырожденная область тела не имеет."""

    def in_body(self, point: Point) -> bool:
        bounds = self.bounds

        radius_x = abs(bounds.second.x - bounds.first.x) / 2
        radius_y = abs(bounds.second.y - bounds.first.y) / 2
        if radius_x == 0 or radius_y == 0:
            return False
        
        center_x = (bounds.first.x + bounds.second.x) / 2
        center_y = (bounds.first.y + bounds.second.y) / 2
        return ((point.x - center_x) / radius_x) ** 2 + (
            (point.y - center_y) / radius_y
        ) ** 2 <= 1
