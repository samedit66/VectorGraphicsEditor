from editor.model.Shapes import Line
from editor.model.Point import Point


class Selection:
    """
    Абстрактный класс селектор
    """

    def __init__(self, graf, model):
        self.graf = graf
        self.model = model

    def draw(self, painter):
        pass

    def try_grab_marker(self, point: Point):
        pass

    def try_drag_to(self, point: Point):
        pass

    def try_grab(self, point: Point):
        if self.try_grab_marker(point):
            self.grab_point = point
            return True
        elif self.graf.in_body(point):
            self.grab_point = point
            self.drag = 0
            return True
        else:
            self.drag = None
            return False

    def set_point(self, point: Point):
        self.grab_point = point


class FramedObjSelection(Selection):
    """
    Класс прямоугольного селектора объекта
    """

    def __init__(self, graf, model):
        super().__init__(graf, model)
        self.change_selection()
        self.drag = None

    def change_selection(self):
        """
        Смена координат слектора
        """
        self.x1 = self.graf.bounds.first.x
        self.y1 = self.graf.bounds.first.y
        self.x2 = self.graf.bounds.second.x
        self.y2 = self.graf.bounds.first.y
        self.x3 = self.graf.bounds.second.x
        self.y3 = self.graf.bounds.second.y
        self.x4 = self.graf.bounds.first.x
        self.y4 = self.graf.bounds.second.y

    def try_grab_marker(self, point: Point):
        """
        Метод опредления захвата маркера фигуры
        :param point: позиция в координатах рисунка
        """
        x, y = point.x, point.y
        if self.x1 + 6 > x and self.x1 - 6 < x and self.y1 + 6 > y and self.y1 - 6 < y:
            self.drag = 1
            return True

        if self.x2 + 6 > x and self.x2 - 6 < x and self.y2 + 6 > y and self.y2 - 6 < y:
            self.drag = 2
            return True

        if self.x3 + 6 > x and self.x3 - 6 < x and self.y3 + 6 > y and self.y3 - 6 < y:
            self.drag = 3
            return True

        if self.x4 + 6 > x and self.x4 - 6 < x and self.y4 + 6 > y and self.y4 - 6 < y:
            self.drag = 4
            return True

    def try_drag_to(self, point: Point):
        """
        Попытка перетаскивания маркера
        :param point: позиция в координатах рисунка
        """
        if self.drag is None:
            return
        dx = point.x - self.grab_point.x
        dy = point.y - self.grab_point.y

        if self.drag == 0:
            self.model.move_object(self.graf, dx, dy)
        else:
            bounds = self.graf.bounds
            bounds.first = bounds.first.translated(
                dx if self.drag in (1, 4) else 0,
                dy if self.drag in (1, 2) else 0,
            )
            bounds.second = bounds.second.translated(
                dx if self.drag in (2, 3) else 0,
                dy if self.drag in (3, 4) else 0,
            )
            self.model.set_object_bounds(self.graf, bounds)
        self.set_point(point)
        self.change_selection()

    def draw(self, painter):
        """
        Отрисовка селектора фигуры
        :param painter: средство отрисовки
        """
        painter.bounds_selection(
            self.x1, self.y1, self.x2, self.y2, self.x3, self.y3, self.x4, self.y4
        )


class LineSelection(FramedObjSelection):
    """
    Класс селектора для линии
    """

    def __init__(self, graf, model):
        super().__init__(graf, model)
        self.change_selection()

    def change_selection(self):
        """
        Смена координат слектора
        """
        self.x1 = self.graf.bounds.first.x
        self.y1 = self.graf.bounds.first.y
        self.x2 = self.graf.bounds.second.x
        self.y2 = self.graf.bounds.second.y

    def try_grab_marker(self, point: Point):
        """
        Попытка перетаскивания маркера линии
        :param point: позиция в координатах рисунка
        """
        x, y = point.x, point.y
        if self.x1 + 6 > x and self.x1 - 6 < x and self.y1 + 6 > y and self.y1 - 6 < y:
            self.drag = 1
            return True

        if self.x2 + 6 > x and self.x2 - 6 < x and self.y2 + 6 > y and self.y2 - 6 < y:
            self.drag = 3
            return True

    def draw(self, painter):
        """
        Отрисовка селектора линии
        :param painter: средство отрисовки
        """
        painter.line_selection(self.x1, self.y1, self.x2, self.y2)


class SelectionFactory:
    """Создаёт экранные селекторы графических объектов."""

    def __init__(self, model):
        self.model = model

    def create(self, graf):
        if isinstance(graf, Line):
            return LineSelection(graf, self.model)
        return FramedObjSelection(graf, self.model)


class SelectionStore:
    """
    Класс хранилища селекторов объектов
    """

    def __iter__(self):
        return iter(self.list)

    def __init__(self):
        self.list = []

    def selected_objects(self):
        return tuple(selection.graf for selection in self)

    def add(self, selection):
        if not any(existing.graf is selection.graf for existing in self):
            self.list.append(selection)

    def clear_selection(self):
        """
        Очистка хранилища селекторов
        """
        self.list = []

    def retain_objects(self, objects):
        """Убирает селекторы объектов, исчезнувших из корня рисунка."""
        self.list = [
            selection
            for selection in self.list
            if any(selection.graf is object for object in objects)
        ]

    def try_grab(self, point: Point):
        """
        Попытка потащить за маркер выделенной фигуры
        :param point: позиция в координатах рисунка
        """
        self.grabbed = False
        for select in self:
            if select.try_grab(point):
                self.grabbed = True
        return self.grabbed

    def try_drag_to(self, point: Point):
        """
        Изменение геометрии при перетаскивании маркера
        :param point: позиция в координатах рисунка
        """
        self.drag_state = False
        for select in self:
            select.try_drag_to(point)
            self.drag_state = True
