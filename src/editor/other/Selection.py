from abc import ABC, abstractmethod

from editor.model.DrawingObject import DrawingObject
from editor.model.Point import Point
from editor.model.Shapes import Line


class Selection(ABC):
    """Экранные маркеры одного объекта; состояние рисунка не изменяет."""

    def __init__(self, graf: DrawingObject) -> None:
        self.graf = graf
        self.drag: int | None = None
        self.change_selection()

    @abstractmethod
    def change_selection(self) -> None:
        pass

    @abstractmethod
    def draw(self, painter) -> None:
        pass

    @abstractmethod
    def try_grab_marker(self, point: Point) -> bool:
        pass

    def try_grab(self, point: Point) -> bool:
        self.change_selection()
        if self.try_grab_marker(point):
            return True
        if self.graf.in_body(point):
            self.drag = 0
            return True
        self.drag = None
        return False


class FramedObjSelection(Selection):
    marker_numbers = (1, 2, 3, 4)

    def change_selection(self) -> None:
        bounds = self.graf.bounds
        self.points = (
            bounds.first,
            Point(bounds.second.x, bounds.first.y),
            bounds.second,
            Point(bounds.first.x, bounds.second.y),
        )

    def try_grab_marker(self, point: Point) -> bool:
        for number, marker in zip(self.marker_numbers, self.points, strict=True):
            if abs(marker.x - point.x) < 6 and abs(marker.y - point.y) < 6:
                self.drag = number
                return True
        return False

    def draw(self, painter) -> None:
        painter.bounds_selection(
            *(coordinate for point in self.points for coordinate in (point.x, point.y))
        )


class LineSelection(FramedObjSelection):
    marker_numbers = (1, 3)

    def change_selection(self) -> None:
        bounds = self.graf.bounds
        self.points = (bounds.first, bounds.second)

    def draw(self, painter) -> None:
        first, second = self.points
        painter.line_selection(first.x, first.y, second.x, second.y)


class SelectionFactory:
    def create(self, graf: DrawingObject) -> Selection:
        if isinstance(graf, Line):
            return LineSelection(graf)
        return FramedObjSelection(graf)


class SelectionStore:
    def __init__(self) -> None:
        self.list: list[Selection] = []

    def __iter__(self):
        return iter(self.list)

    def selected_objects(self) -> tuple[DrawingObject, ...]:
        return tuple(selection.graf for selection in self)

    def add(self, selection: Selection) -> None:
        if not any(existing.graf is selection.graf for existing in self):
            self.list.append(selection)

    def clear_selection(self) -> None:
        self.list.clear()

    def retain_objects(self, objects: tuple[DrawingObject, ...]) -> None:
        self.list = [
            selection
            for selection in self.list
            if any(selection.graf is object for object in objects)
        ]
