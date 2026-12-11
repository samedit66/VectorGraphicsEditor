from copy import deepcopy
from typing import Literal

from editor.model.Bounds import Bounds
from editor.model.DrawingObject import DrawingObject
from editor.model.Point import Point


class DragPreview:
    """Один незавершённый жест: копии фигур, не принадлежащие рисунку."""

    def __init__(
        self,
        kind: Literal["add", "move", "resize"],
        objects: tuple[DrawingObject, ...],
        start: Point,
        marker: int = 0,
    ) -> None:
        self.kind = kind
        self.objects = objects
        self.start = start
        self.last = start
        self.marker = marker
        self.previews = tuple(deepcopy(object) for object in objects)

    def update(self, point: Point) -> None:
        self.last = point
        dx = point.x - self.start.x
        dy = point.y - self.start.y
        self.previews = tuple(deepcopy(object) for object in self.objects)
        for preview in self.previews:
            bounds = preview.bounds
            if self.kind == "add":
                bounds = Bounds(self.start, point)
            elif self.kind == "move":
                bounds.move(dx, dy)
            else:
                bounds.first = bounds.first.translated(
                    dx if self.marker in (1, 4) else 0,
                    dy if self.marker in (1, 2) else 0,
                )
                bounds.second = bounds.second.translated(
                    dx if self.marker in (2, 3) else 0,
                    dy if self.marker in (3, 4) else 0,
                )
            preview.set_bounds(bounds)
