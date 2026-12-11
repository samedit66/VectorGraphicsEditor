from collections.abc import Iterable, Iterator

from editor.model.Bounds import Bounds
from editor.model.DrawingObject import DrawingObject, ShapeGroup
from editor.model.DrawingChange import DrawingChange, DrawingChangeListener


class EditorModel:
    """Рисунок и операции над его содержимым."""

    def __init__(self) -> None:
        self._objects: list[DrawingObject] = []
        self._listeners: list[DrawingChangeListener] = []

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

    @property
    def store(self) -> tuple[DrawingObject, ...]:
        """Снимок содержимого без доступа к изменению контейнера."""
        return tuple(self._objects)

    def __iter__(self) -> Iterator[DrawingObject]:
        return iter(self._objects)

    def add_object(self, object: DrawingObject) -> None:
        """Добавляет созданную фигуру в рисунок."""
        if any(existing is object for existing in self._objects):
            raise ValueError("Объект уже принадлежит рисунку")
        
        self._objects.append(object)
        self._publish(DrawingChange(added=(object,)))

    def move_object(self, object: DrawingObject, dx: float, dy: float) -> None:
        """Перемещает объект рисунка на заданное смещение."""
        self._require_object(object)

        if dx == 0 and dy == 0:
            return
        
        bounds = object.bounds
        bounds.move(dx, dy)
        object.set_bounds(bounds)
        self._publish(DrawingChange(updated=(object,)))

    def set_object_bounds(self, object: DrawingObject, bounds: Bounds) -> None:
        """Меняет границы объекта, включая геометрию участников группы."""
        self._require_object(object)

        previous = object.bounds
        if (previous.first, previous.second) == (bounds.first, bounds.second):
            return
        
        object.set_bounds(bounds)
        self._publish(DrawingChange(updated=(object,)))

    def _require_object(self, object: DrawingObject) -> None:
        if not any(existing is object for existing in self._objects):
            raise ValueError("Объект не принадлежит рисунку")

    def clear(self) -> None:
        if not self._objects:
            return
        
        removed = tuple(self._objects)
        self._objects = []
        self._publish(DrawingChange(removed=removed))

    def group(self, objects: Iterable[DrawingObject]) -> ShapeGroup | None:
        """Заменяет переданные объекты группой и возвращает её."""
        objects = tuple(objects)
        if not objects:
            return None
        
        for index, object in enumerate(objects):
            self._require_object(object)
            if any(previous is object for previous in objects[:index]):
                raise ValueError("Объект передан для группировки несколько раз")
            
        group = ShapeGroup(objects)
        for object in objects:
            self._objects.remove(object)
        self._objects.append(group)
        self._publish(DrawingChange(added=(group,), removed=objects))
        return group

    def ungroup(
        self, objects: Iterable[DrawingObject]
    ) -> tuple[DrawingObject, ...] | None:
        """Разгруппировывает последнюю группу среди переданных объектов."""
        objects = tuple(objects)
        for object in objects:
            self._require_object(object)

        group: ShapeGroup | None = None
        for object in objects:
            if isinstance(object, ShapeGroup):
                group = object
        if group is None:
            return None
        
        members = tuple(group)
        for object in members:
            self._objects.append(object)
        self._objects.remove(group)
        self._publish(DrawingChange(added=members, removed=(group,)))
        return members
