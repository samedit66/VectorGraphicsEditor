from PyQt5.QtGui import QPen
from PyQt5 import QtGui
from Figures import Line, Rectangle, Ellipse
from GrafObject import Group

class Painter:
    """
    Класс отрисовщик
    """
    def __init__(self, scene):
        self.scene = scene

    def draw(self, graf):
        """Рисует примитив или рекурсивно рисует участников группы."""
        if isinstance(graf, Group):
            for child in graf:
                self.draw(child)
            return

        if isinstance(graf, Line):
            draw_geometry = self.line
        elif isinstance(graf, Rectangle):
            draw_geometry = self.rect
        elif isinstance(graf, Ellipse):
            draw_geometry = self.ellipse
        else:
            raise TypeError(f'Unsupported graphic object: {type(graf).__name__}')

        frame = graf.frame
        draw_geometry(frame.x1, frame.y1, frame.x2, frame.y2, graf.prop)

    def line(self, x1, y1, x2, y2, properties):
        pen = QPen(QtGui.QColor(properties.pen_color), properties.pen_width)
        self.scene.addLine(x1, y1, x2, y2, pen)

    def rect(self, x1, y1, x2, y2, properties):
        """
        Определение координат прямоугольника
        """
        xmax = max(x1, x2)
        xmin = min(x1, x2)
        ymax = max(y1, y2)
        ymin = min(y1, y2)
        w = xmax - xmin
        h = ymax - ymin

        pen = QPen(QtGui.QColor(properties.pen_color), properties.pen_width)
        self.scene.addRect(xmin, ymin, w, h, pen, QtGui.QColor(properties.brush_color))

    def ellipse(self, x1, y1, x2, y2, properties):
        """
        Определение координат эллипса
        """
        xmax = max(x1, x2)
        xmin = min(x1, x2)
        ymax = max(y1, y2)
        ymin = min(y1, y2)
        w = xmax - xmin
        h = ymax - ymin

        pen = QPen(QtGui.QColor(properties.pen_color), properties.pen_width)
        self.scene.addEllipse(xmin, ymin, w, h, pen, QtGui.QColor(properties.brush_color))

    def frame_selection(self, x1, y1, x2, y2, x3, y3, x4, y4):
        #маркеры
        pen = QPen(QtGui.QColor("black"), 1)
        self.scene.addRect(x1 - 4, y1 - 4, 8, 8, pen)
        self.scene.addRect(x2 - 4, y2 - 4, 8, 8, pen)
        self.scene.addRect(x3 - 4, y3 - 4, 8, 8, pen)
        self.scene.addRect(x4 - 4, y4 - 4, 8, 8, pen)

        #контур выделения
        xmax = max(x1, x3)
        xmin = min(x1, x3)
        ymax = max(y1, y3)
        ymin = min(y1, y3)
        w = xmax - xmin
        h = ymax - ymin
        self.scene.addRect(xmin, ymin, w, h, pen)


    def line_selection(self, x1, y1, x2, y2):
        # маркеры
        pen = QPen(QtGui.QColor("black"), 1)
        self.scene.addRect(x1 - 4, y1 - 4, 8, 8, pen)
        self.scene.addRect(x2 - 4, y2 - 4, 8, 8, pen)


    def clear(self):
        self.scene.clear()
