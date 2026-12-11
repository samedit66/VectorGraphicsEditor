from collections.abc import Iterable, Iterator

from editor.model.Bounds import Bounds
from editor.model.Command import (
    AddObjectCommand,
    Command,
    GroupCommand,
    MoveObjectsCommand,
    RemoveObjectsCommand,
    SetBoundsCommand,
    UngroupCommand,
)
from editor.model.Drawing import Drawing
from editor.model.DrawingChange import DrawingChange, DrawingChangeListener
from editor.model.DrawingObject import DrawingObject, ShapeGroup


class EditorModel:
    """Фасад рисунка: выполнение команд, история и публикация изменений."""

    def __init__(self) -> None:
        self._drawing = Drawing()
        self._listeners: list[DrawingChangeListener] = []
        self._undo_stack: list[Command] = []
        self._redo_stack: list[Command] = []

    @property
    def can_undo(self) -> bool:
        return bool(self._undo_stack)

    @property
    def can_redo(self) -> bool:
        return bool(self._redo_stack)

    def subscribe(self, listener: DrawingChangeListener) -> None:
        if not any(existing is listener for existing in self._listeners):
            self._listeners.append(listener)

    def unsubscribe(self, listener: DrawingChangeListener) -> None:
        self._listeners = [
            existing for existing in self._listeners if existing is not listener
        ]

    def _publish(self, change: DrawingChange) -> None:
        for listener in tuple(self._listeners):
            listener.on_drawing_changed(change)

    def _execute(self, command: Command) -> None:
        change = command.execute(self._drawing)
        self._undo_stack.append(command)
        self._redo_stack.clear()
        self._publish(change)

    def undo(self) -> None:
        if not self._undo_stack:
            return
        command = self._undo_stack[-1]
        change = command.undo(self._drawing)
        self._undo_stack.pop()
        self._redo_stack.append(command)
        self._publish(change)

    def redo(self) -> None:
        if not self._redo_stack:
            return
        command = self._redo_stack[-1]
        change = command.execute(self._drawing)
        self._redo_stack.pop()
        self._undo_stack.append(command)
        self._publish(change)

    @property
    def store(self) -> tuple[DrawingObject, ...]:
        return self._drawing.objects

    def __iter__(self) -> Iterator[DrawingObject]:
        return iter(self._drawing)

    def add_object(self, object: DrawingObject) -> None:
        self._execute(AddObjectCommand(object, len(self._drawing)))

    def remove_objects(self, objects: Iterable[DrawingObject]) -> None:
        indexed = self._drawing.indexed_objects(objects)
        if indexed:
            self._execute(RemoveObjectsCommand(indexed))

    def move_object(self, object: DrawingObject, dx: float, dy: float) -> None:
        self.move_objects((object,), dx, dy)

    def move_objects(
        self, objects: Iterable[DrawingObject], dx: float, dy: float
    ) -> None:
        command = MoveObjectsCommand(self._drawing, objects, dx, dy)
        if command.before != command.after:
            self._execute(command)

    def set_object_bounds(self, object: DrawingObject, bounds: Bounds) -> None:
        command = SetBoundsCommand(self._drawing, object, bounds)
        if command.before != command.after:
            self._execute(command)

    def clear(self) -> None:
        self.remove_objects(self.store)

    def group(self, objects: Iterable[DrawingObject]) -> ShapeGroup | None:
        indexed = self._drawing.indexed_objects(objects)
        if not indexed:
            return None
        command = GroupCommand(indexed)
        self._execute(command)
        return command.group

    def ungroup(self, group: ShapeGroup) -> tuple[DrawingObject, ...]:
        index = self._drawing.indexed_objects((group,))[0][0]
        command = UngroupCommand(group, index)
        self._execute(command)
        return command.members
