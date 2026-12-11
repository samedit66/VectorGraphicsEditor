from collections.abc import Iterable, Iterator

from editor.model.DrawingObject import DrawingObject, ShapeGroup
from editor.model.GeometrySnapshot import GeometrySnapshot


class Drawing:
    """Владелец дерева рисунка: состав, порядок и геометрия без истории и событий."""

    def __init__(self) -> None:
        self._objects: list[DrawingObject] = []

    @property
    def objects(self) -> tuple[DrawingObject, ...]:
        return tuple(self._objects)

    def __iter__(self) -> Iterator[DrawingObject]:
        return iter(self._objects)

    def __len__(self) -> int:
        return len(self._objects)

    def indexed_objects(
        self, objects: Iterable[DrawingObject]
    ) -> tuple[tuple[int, DrawingObject], ...]:
        """Проверяет набор корней и возвращает объекты с исходными индексами."""
        objects = self._require_objects(objects)
        identities = {id(object) for object in objects}
        return tuple(
            (index, object)
            for index, object in enumerate(self._objects)
            if id(object) in identities
        )

    def insert_objects(
        self, indexed_objects: Iterable[tuple[int, DrawingObject]]
    ) -> None:
        self.replace_objects((), indexed_objects)

    def remove_objects(self, objects: Iterable[DrawingObject]) -> None:
        self.replace_objects(objects, ())

    def replace_objects(
        self,
        removed: Iterable[DrawingObject],
        inserted: Iterable[tuple[int, DrawingObject]],
    ) -> None:
        """Заменяет корни атомарно: все проверки выполняются до изменения рисунка."""
        removed = self._require_objects(removed)
        identities = {id(object) for object in removed}
        result = [object for object in self._objects if id(object) not in identities]
        # Индексы относятся к итоговому порядку рисунка, как при undo удаления.
        for index, object in sorted(inserted, key=lambda item: item[0]):
            if not 0 <= index <= len(result):
                raise ValueError("Индекс вставки находится вне рисунка")
            result.insert(index, object)
        self._validate_tree(result)
        self._objects = result

    def capture_geometry(
        self, objects: Iterable[DrawingObject]
    ) -> tuple[GeometrySnapshot, ...]:
        objects = self._require_objects(objects)
        return tuple(object.capture_geometry() for object in objects)

    def restore_geometry(
        self,
        objects: Iterable[DrawingObject],
        states: Iterable[GeometrySnapshot],
    ) -> None:
        """Восстанавливает точные снимки, предварительно проверив весь набор."""
        objects = self._require_objects(objects)
        states = tuple(states)
        if len(objects) != len(states):
            raise ValueError("Число снимков не соответствует числу объектов")
        for object, state in zip(objects, states, strict=True):
            self._validate_geometry(object, state)
        for object, state in zip(objects, states, strict=True):
            object.restore_geometry(state)

    def _require_objects(
        self, objects: Iterable[DrawingObject]
    ) -> tuple[DrawingObject, ...]:
        objects = tuple(objects)
        if len({id(object) for object in objects}) != len(objects):
            raise ValueError("Объект передан несколько раз")
        roots = {id(object) for object in self._objects}
        if any(id(object) not in roots for object in objects):
            raise ValueError("Объект не принадлежит корню рисунка")
        return objects

    @staticmethod
    def _validate_tree(objects: Iterable[DrawingObject]) -> None:
        visited: set[int] = set()

        def visit(object: DrawingObject) -> None:
            if id(object) in visited:
                raise ValueError("Объект уже присутствует в дереве рисунка")
            visited.add(id(object))
            if isinstance(object, ShapeGroup):
                for child in object:
                    visit(child)

        for object in objects:
            visit(object)

    @staticmethod
    def _validate_geometry(object: DrawingObject, state: GeometrySnapshot) -> None:
        children = tuple(object) if isinstance(object, ShapeGroup) else ()
        if len(children) != len(state.children):
            raise ValueError("Снимок не соответствует структуре объекта")
        for child, child_state in zip(children, state.children, strict=True):
            Drawing._validate_geometry(child, child_state)
