from abc import ABC, abstractmethod


class Properties:
    """Контейнер свойств оформления фигуры."""

    def __init__(self):
        self._props = []

    def __iter__(self):
        return iter(self._props)

    def add(self, prop):
        self._props.append(prop)

    def apply_props(self, painter):
        for prop in self:
            prop.apply_props(painter)


class Property(ABC):
    """Отдельное свойство оформления."""

    @abstractmethod
    def apply_props(self, painter):
        pass


class PenProps(Property):
    """
    Класс свойств ручки
    """
    def __init__(self, pen_color, pen_width):
        self.pen_color = pen_color
        self.pen_width = pen_width

    def apply_props(self, painter):
        """
        Перезаписываем применение всех свойств к Painter'у для ручки
        :param painter: класс Painter
        """
        painter.pen_color = self.pen_color
        painter.pen_width = self.pen_width


class BrushProps(Property):
    """
    Класс свойств кисти
    """
    def __init__(self, brush_prop):
        self.brush_prop = brush_prop

    def apply_props(self, painter):
        """
        Перезаписываем применение всех свойств к Painter'у для кисти
        :param painter: класс Painter
        """
        painter.brush_color = self.brush_prop
