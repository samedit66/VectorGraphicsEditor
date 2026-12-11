from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable
from copy import deepcopy

from editor.model.Bounds import Bounds
from editor.model.Drawing import Drawing
from editor.model.DrawingChange import DrawingChange
from editor.model.DrawingObject import DrawingObject, ShapeGroup
from editor.model.GeometrySnapshot import GeometrySnapshot


class Command(ABC):
    """Обратимое изменение рисунка. execute также используется для redo."""

    @abstractmethod
    def execute(self, drawing: Drawing) -> DrawingChange:
        pass

    @abstractmethod
    def undo(self, drawing: Drawing) -> DrawingChange:
        pass


class AddObjectCommand(Command):
    def __init__(self, object: DrawingObject, index: int) -> None:
        self.object = object
        self.index = index
        self.geometry = object.capture_geometry()

    def execute(self, drawing: Drawing) -> DrawingChange:
        drawing.insert_objects(((self.index, self.object),))
        drawing.restore_geometry((self.object,), (self.geometry,))
        return DrawingChange(added=(self.object,))

    def undo(self, drawing: Drawing) -> DrawingChange:
        drawing.remove_objects((self.object,))
        return DrawingChange(removed=(self.object,))


class RemoveObjectsCommand(Command):
    def __init__(self, indexed_objects: tuple[tuple[int, DrawingObject], ...]) -> None:
        self.indexed_objects = indexed_objects
        self.objects = tuple(object for _, object in indexed_objects)

    def execute(self, drawing: Drawing) -> DrawingChange:
        drawing.remove_objects(self.objects)
        return DrawingChange(removed=self.objects)

    def undo(self, drawing: Drawing) -> DrawingChange:
        drawing.insert_objects(self.indexed_objects)
        return DrawingChange(added=self.objects)


class _GeometryCommand(Command):
    def __init__(
        self,
        objects: tuple[DrawingObject, ...],
        before: tuple[GeometrySnapshot, ...],
        after: tuple[GeometrySnapshot, ...],
    ) -> None:
        self.objects = objects
        self.before = before
        self.after = after

    def _apply(
        self, drawing: Drawing, states: tuple[GeometrySnapshot, ...]
    ) -> DrawingChange:
        drawing.restore_geometry(self.objects, states)
        return DrawingChange(updated=self.objects)

    def execute(self, drawing: Drawing) -> DrawingChange:
        return self._apply(drawing, self.after)

    def undo(self, drawing: Drawing) -> DrawingChange:
        return self._apply(drawing, self.before)


class MoveObjectsCommand(_GeometryCommand):
    def __init__(
        self, drawing: Drawing, objects: Iterable[DrawingObject], dx: float, dy: float
    ) -> None:
        objects = tuple(objects)
        before = drawing.capture_geometry(objects)
        after = tuple(state.translated(dx, dy) for state in before)
        super().__init__(objects, before, after)


class SetBoundsCommand(_GeometryCommand):
    def __init__(self, drawing: Drawing, object: DrawingObject, bounds: Bounds) -> None:
        before = drawing.capture_geometry((object,))[0]
        preview = deepcopy(object)
        preview.set_bounds(bounds)
        super().__init__((object,), (before,), (preview.capture_geometry(),))


class GroupCommand(Command):
    def __init__(self, indexed_objects: tuple[tuple[int, DrawingObject], ...]) -> None:
        self.indexed_objects = indexed_objects
        self.objects = tuple(object for _, object in indexed_objects)
        self.group = ShapeGroup(self.objects)
        self.index = indexed_objects[0][0]

    def execute(self, drawing: Drawing) -> DrawingChange:
        drawing.replace_objects(self.objects, ((self.index, self.group),))
        return DrawingChange(added=(self.group,), removed=self.objects)

    def undo(self, drawing: Drawing) -> DrawingChange:
        drawing.replace_objects((self.group,), self.indexed_objects)
        return DrawingChange(added=self.objects, removed=(self.group,))


class UngroupCommand(Command):
    def __init__(self, group: ShapeGroup, index: int) -> None:
        if not isinstance(group, ShapeGroup):
            raise TypeError("Разгруппировать можно только ShapeGroup")
        self.group = group
        self.index = index
        self.members = tuple(group)
        self.indexed_members = tuple(enumerate(self.members, start=index))

    def execute(self, drawing: Drawing) -> DrawingChange:
        drawing.replace_objects((self.group,), self.indexed_members)
        return DrawingChange(added=self.members, removed=(self.group,))

    def undo(self, drawing: Drawing) -> DrawingChange:
        drawing.replace_objects(self.members, ((self.index, self.group),))
        return DrawingChange(added=(self.group,), removed=self.members)
