from abc import ABC, abstractmethod
import copy
from Frame import Frame

class GrafObject(ABC):
    """
    Абстрактный класс графических примитивов
    """
    def __init__(self, frame):
        self.frame = frame
        self.select = False

    @abstractmethod
    def set_frame(self, frame):
        """Устанавливает границы и обновляет содержимое объекта."""
        pass

    @abstractmethod
    def in_body(self, x1, y1):
        pass

    @abstractmethod
    def move(self, x, y):
        pass

    @abstractmethod
    def move_first_marker(self, x, y):
        pass

    @abstractmethod
    def move_second_marker(self, x, y):
        pass

    @abstractmethod
    def move_third_marker(self, x, y):
        pass

    @abstractmethod
    def move_fourth_marker(self, x, y):
        pass

class Figure(GrafObject):
    """
    Класс фигура
    """
    def __init__(self, frame, props):
        super().__init__(frame)
        self.prop = props

    def set_frame(self, frame):
        self.frame = copy.deepcopy(frame)

    def move(self, x, y):
        self.frame.move(x, y)

    def move_first_marker(self, x, y):
        self.frame.move_first_marker(x, y)

    def move_second_marker(self, x, y):
        self.frame.move_second_marker(x, y)

    def move_third_marker(self, x, y):
        self.frame.move_third_marker(x, y)

    def move_fourth_marker(self, x, y):
        self.frame.move_fourth_marker(x, y)

class Group(GrafObject):
    """Группа, владеющая пропорциями размещения своих участников."""

    def __iter__(self):
        return (obj for obj, relative in self._members)

    def __init__(self, objects):
        objects = tuple(objects)
        if not objects:
            raise ValueError("Группа должна содержать хотя бы один объект")
        frame = copy.deepcopy(objects[0].frame)
        frame.combine(objects)
        super().__init__(frame)
        width = frame.x2 - frame.x1
        height = frame.y2 - frame.y1
        # Пропорции сохраняются при сжатии до нуля и последующем растягивании.
        self._members = tuple((obj, Frame(
            (obj.frame.x1 - frame.x1) / width if width else 0,
            (obj.frame.y1 - frame.y1) / height if height else 0,
            (obj.frame.x2 - frame.x1) / width if width else 0,
            (obj.frame.y2 - frame.y1) / height if height else 0,
        )) for obj in objects)

    def set_frame(self, frame):
        self.frame = copy.deepcopy(frame)
        width = self.frame.x2 - self.frame.x1
        height = self.frame.y2 - self.frame.y1
        for obj, relative in self._members:
            obj.set_frame(Frame(
                self.frame.x1 + relative.x1 * width,
                self.frame.y1 + relative.y1 * height,
                self.frame.x1 + relative.x2 * width,
                self.frame.y1 + relative.y2 * height,
            ))

    def move(self, x, y):
        frame = copy.deepcopy(self.frame)
        frame.move(x, y)
        self.set_frame(frame)

    def move_first_marker(self, x, y):
        frame = copy.deepcopy(self.frame)
        frame.move_first_marker(x, y)
        self.set_frame(frame)

    def move_second_marker(self, x, y):
        frame = copy.deepcopy(self.frame)
        frame.move_second_marker(x, y)
        self.set_frame(frame)

    def move_third_marker(self, x, y):
        frame = copy.deepcopy(self.frame)
        frame.move_third_marker(x, y)
        self.set_frame(frame)

    def move_fourth_marker(self, x, y):
        frame = copy.deepcopy(self.frame)
        frame.move_fourth_marker(x, y)
        self.set_frame(frame)

    def in_body(self, x, y):
        return any(obj.in_body(x, y) for obj in self)
