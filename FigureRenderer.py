from Figures import Line, Rectangle, Ellipse
from GrafObject import Group


class FigureRenderer:
    """Рисует фигуры и группы с помощью переданного отрисовщика."""

    def __init__(self, painter):
        self.painter = painter

    def draw(self, graf):
        if isinstance(graf, Group):
            for child in graf:
                self.draw(child)
            return

        if isinstance(graf, Line):
            draw_geometry = self.painter.line
        elif isinstance(graf, Rectangle):
            draw_geometry = self.painter.rect
        elif isinstance(graf, Ellipse):
            draw_geometry = self.painter.ellipse
        else:
            raise TypeError(f'Unsupported graphic object: {type(graf).__name__}')

        self.painter.set_properties(graf.prop)
        frame = graf.frame
        draw_geometry(frame.x1, frame.y1, frame.x2, frame.y2)
