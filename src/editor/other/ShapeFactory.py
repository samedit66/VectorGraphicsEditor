from editor.model.Bounds import Bounds
from editor.model.Shapes import Line, Rectangle, Ellipse
from editor.model.ShapeStyle import ShapeStyle
from editor.model.Point import Point


class ShapeFactory:
    """
    Класс фабрики объектов
    """

    def __init__(self):
        self.object_type = None
        self.pen_color = "#008000"
        self.pen_width = 1
        self.brush_color = "#008000"

    def set_pen_style(self, pen_color, pen_width):
        """
        Установка свойств ручки
        :param pen_color: цвет ручки
        :param pen_width: толщина ручки
        :return:
        """
        self.pen_color = pen_color
        self.pen_width = pen_width

    def set_brush_style(self, brush_color):
        """
        Установка свойств ручки
        :param brush_color: заливка
        """
        self.brush_color = brush_color

    def set_object_type(self, object):
        """
        Установка типа объекта
        :param object: тип
        """
        self.object_type = object

    def create_object(self, point: Point):
        """
        Метод создания объекта
        :param point: позиция создаваемой фигуры
        :return: новая фигура, не добавленная в рисунок
        """
        bounds = Bounds(point, point)
        style = ShapeStyle(self.pen_color, self.pen_width, self.brush_color)

        if self.object_type == "rect":
            return Rectangle(bounds, style)

        elif self.object_type == "ellipse":
            return Ellipse(bounds, style)

        elif self.object_type == "line":
            return Line(bounds, style)

        raise ValueError(f"Unsupported object type: {self.object_type!r}")
