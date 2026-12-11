from __future__ import annotations

import copy
from abc import ABC, abstractmethod
from collections.abc import Iterable, Iterator

from editor.model.Bounds import Bounds
from editor.model.GeometrySnapshot import GeometrySnapshot
from editor.model.Point import Point
from editor.model.ShapeStyle import ShapeStyle


class DrawingObject(ABC):
    """
    Абстрактный класс графических примитивов
    """

    def __init__(self, bounds: Bounds) -> None:
        self._bounds: Bounds = copy.deepcopy(bounds)

    def set_bounds(self, bounds: Bounds) -> None:
        self._bounds = copy.deepcopy(bounds)

    @property
    def bounds(self) -> Bounds:
        return copy.deepcopy(self._bounds)

    def capture_geometry(self) -> GeometrySnapshot:
        return GeometrySnapshot(self._bounds.first, self._bounds.second)

    def restore_geometry(self, state: GeometrySnapshot) -> None:
        self._bounds = Bounds(state.first, state.second)

    @abstractmethod
    def in_body(self, point: Point) -> bool:
        pass


class Shape(DrawingObject):
    """Примитив с геометрией и собственными свойствами оформления."""

    def __init__(self, bounds: Bounds, style: ShapeStyle) -> None:
        super().__init__(bounds)
        self._style: ShapeStyle = copy.deepcopy(style)

    @property
    def style(self) -> ShapeStyle:
        return copy.deepcopy(self._style)


class ShapeGroup(DrawingObject):
    """Группа, владеющая пропорциями размещения своих участников."""

    def __iter__(self) -> Iterator[DrawingObject]:
        return (obj for obj, relative in self._members)

    def __init__(self, objects: Iterable[DrawingObject]) -> None:
        objects = tuple(objects)
        if not objects:
            raise ValueError("Группа должна содержать хотя бы один объект")

        bounds = Bounds.enclosing(obj.bounds for obj in objects)
        super().__init__(bounds)
        width = bounds.second.x - bounds.first.x
        height = bounds.second.y - bounds.first.y

        # Пропорции сохраняются при сжатии до нуля и последующем растягивании.
        members: list[tuple[DrawingObject, Bounds]] = []
        for obj in objects:
            member_bounds = obj.bounds
            relative = Bounds(
                Point(
                    (member_bounds.first.x - bounds.first.x) / width if width else 0,
                    (member_bounds.first.y - bounds.first.y) / height if height else 0,
                ),
                Point(
                    (member_bounds.second.x - bounds.first.x) / width if width else 0,
                    (member_bounds.second.y - bounds.first.y) / height if height else 0,
                ),
            )
            members.append((obj, relative))
        self._members: tuple[tuple[DrawingObject, Bounds], ...] = tuple(members)

    def set_bounds(self, bounds: Bounds) -> None:
        super().set_bounds(bounds)

        width = bounds.second.x - bounds.first.x
        height = bounds.second.y - bounds.first.y
        origin = bounds.first
        for obj, relative in self._members:
            first = origin.translated(
                relative.first.x * width, relative.first.y * height
            )
            second = origin.translated(
                relative.second.x * width, relative.second.y * height
            )
            obj.set_bounds(Bounds(first, second))

    def capture_geometry(self) -> GeometrySnapshot:
        return GeometrySnapshot(
            self._bounds.first,
            self._bounds.second,
            tuple(object.capture_geometry() for object in self),
        )

    def restore_geometry(self, state: GeometrySnapshot) -> None:
        super().restore_geometry(state)
        for object, child in zip(self, state.children, strict=True):
            object.restore_geometry(child)

    def in_body(self, point: Point) -> bool:
        return any(obj.in_body(point) for obj in self)
