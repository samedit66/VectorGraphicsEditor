from abc import ABC, abstractmethod
import copy

class GrafObject(ABC):
    """
    Абстрактный класс графических примитивов
    """
    def __init__(self, frame):
        self.frame = frame
        self.is_group = False
        self.select = False
        self.relative_x1 = 0
        self.relative_x2 = 0
        self.relative_y1 = 0
        self.relative_y2 = 0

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
    """
    Класс группы
    """
    def __iter__(self):
        return iter(self.gr_list)

    def __init__(self, list):
        frame = copy.deepcopy(list[0].frame)
        frame.combine(list)
        super().__init__(frame)
        self.gr_list = list
        self.is_group = True
        self.coord_group()

    def coord_group(self):
        """
        определение координат группы
        """
        for object in self:
            object.relative_x1 = (object.frame.x1 - self.frame.x2) / (self.frame.x2 - self.frame.x1)
            object.relative_x2 = (object.frame.x2 - self.frame.x2) / (self.frame.x2 - self.frame.x1)
            object.relative_y1 = (object.frame.y1 - self.frame.y2) / (self.frame.y2 - self.frame.y1)
            object.relative_y2 = (object.frame.y2 - self.frame.y2) / (self.frame.y2 - self.frame.y1)

    def move(self, x, y):
        self.frame.move(x, y)
        for object in self:
            object.move(x, y)

    def move_first_marker(self, x, y):
        self.frame.move_first_marker(x, y)
        self.resize_object()

    def move_second_marker(self, x, y):
        self.frame.move_second_marker(x, y)
        self.resize_object()

    def move_third_marker(self, x, y):
        self.frame.move_third_marker(x, y)
        self.resize_object()

    def move_fourth_marker(self, x, y):
        self.frame.move_fourth_marker(x, y)
        self.resize_object()

    def in_body(self, x, y):
        for object in self:
            if object.in_body(x, y):
                return True
        return False

    def resize_object(self):
        """
        Метод перераспределения координат фрейма фигуры
        """
        for object in self:
            object.frame.x1 = object.relative_x1 * (self.frame.x2 - self.frame.x1) + self.frame.x2
            object.frame.x2 = object.relative_x2 * (self.frame.x2 - self.frame.x1) + self.frame.x2
            object.frame.y1 = object.relative_y1 * (self.frame.y2 - self.frame.y1) + self.frame.y2
            object.frame.y2 = object.relative_y2 * (self.frame.y2 - self.frame.y1) + self.frame.y2
            if object.is_group:
                object.resize_object()
