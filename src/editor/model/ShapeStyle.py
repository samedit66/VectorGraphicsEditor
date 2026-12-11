class ShapeStyle:
    def __init__(
        self,
        pen_color: str = "#008000",
        pen_width: int = 1,
        brush_color: str = "#008000",
    ) -> None:
        self.pen_color: str = pen_color
        self.pen_width: int = pen_width
        self.brush_color: str = brush_color
