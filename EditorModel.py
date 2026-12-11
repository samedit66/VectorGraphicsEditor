from Frame import Frame
from GrafObject import Group
from Painter import Painter
from FigureRenderer import FigureRenderer
from Figures import Line, Rectangle, Ellipse
from Properties import Properties


class EditorModel:
    """
    Класс модель редактора
    """

    def __init__(self, selection_factory):
        self.selection_factory = selection_factory
        self.painter = Painter()
        self.store = Store()
        self.selection_store = SelectionStore()
        self.object_factory = ObjectFactory(self.store)
        self.scene = Scene(self.store, self.painter, self.selection_store, FigureRenderer(self.painter))

    def try_select(self, x, y):
        """
        Попытка выделения объекта при нажатии на граф сцену
        :param x: координата х при нажатии мышки
        :param y: координата y при нажатии мышки
        """
        for object in self.store:
            if object.in_body(x, y):
                self.selection_store.add(self.selection_factory.create(object))
                self.scene.repaint()
                return True
        return False

    def try_grab(self, x, y):
        """
        Попытка потащить за маркер выделенной фигуры
        :param x: координата х при нажатии мышки
        :param y: координата y при нажатии мышки
        """
        return self.selection_store.try_grab(x, y)

    def try_drag_to(self, x, y):
        """
        Перерисовка при перетаскивании маркера
        :param x: координата х при нажатии мышки
        :param y: координата y при нажатии мышки
        """
        self.selection_store.try_drag_to(x, y)
        if self.selection_store.drag_state:
            self.scene.repaint()

    def clear_selection(self):
        """
        Очистка селекторов объектов
        """
        self.selection_store.clear_selection()
        self.scene.repaint()

    def set_port(self, scene):
        """
        Подключение графической сцены к отрисовщику.
        """
        self.painter.set_port(scene)

    def create_object(self, x, y):
        """
        Создание объекта фигуры (метод делегат)
        :param x: координата х при нажатии мышки
        :param y: координата y при нажатии мышки
        :return:
        """
        self.object_factory.create_object(x, y)
        self.selection_store.add(self.selection_factory.create(self.store.list[len(self.store.list) - 1]))
        self.scene.repaint()

    def set_pen_props(self, pen_color, pen_width):
        """
        установка свойств ручки (метод делегат)
        :param pen_color: цвет ручки
        :param pen_width: толщина ручки
        """
        self.object_factory.set_pen_props(pen_color, pen_width)

    def set_brush_prop(self, brush_prop):
        """
        установка свойства заливки (метод делегат)
        :param brush_prop: заливка фигуры
        :return:
        """
        self.object_factory.set_brush_prop(brush_prop)

    def set_object_type(self, object):
        """
        Установка типа объекта (метод делегат)
        :param object: тип объекта
        """
        self.object_factory.set_object_type(object)

    def clear(self):
        """
        Очистка хранилища редактора
        :return:
        """
        self.store.clear()
        self.selection_store.clear_selection()
        self.scene.repaint()

    def repaint(self):
        """
        Метод перерисовки сцены
        """
        self.scene.repaint()

    def group(self):
        """
        Метод группировки фигур
        """
        list_object = self.selection_store.selected_objects()

        if not list_object:
            return

        group = Group(list_object)
        self.store.list.append(group)

        list = []
        self.selection_store.clear_selection()
        for object in self.store:
            if not any(object is selected for selected in list_object):
                list.append(object)

        self.store.list.clear()
        self.store.list = list
        self.selection_store.add(self.selection_factory.create(group))

        self.scene.repaint()

    def ungroup(self):
        """
        Метод разгруппировки фигур
        """
        obj = None
        for object in self.selection_store.selected_objects():
            if isinstance(object, Group):
                obj = object
        if obj is not None:
            self.selection_store.clear_selection()
            for object in obj:
                self.store.list.append(object)
            self.store.list.remove(obj)
            self.repaint()


class ObjectFactory:
    """
    Класс фабрики объектов
    """

    def __init__(self, store):
        self.object_type = None
        self.pen_color = "#008000"
        self.pen_width = 1
        self.brush_color = "#008000"
        self.store = store

    def set_pen_props(self, pen_color, pen_width):
        """
        Установка свойств ручки
        :param pen_color: цвет ручки
        :param pen_width: толщина ручки
        :return:
        """
        self.pen_color = pen_color
        self.pen_width = pen_width

    def set_brush_prop(self, brush_prop):
        """
        Установка свойств ручки
        :param brush_prop: заливка
        """
        self.brush_color = brush_prop

    def set_object_type(self, object):
        """
        Установка типа объекта
        :param object: тип
        """
        self.object_type = object

    def create_object(self, x, y):
        """
        Метод создания объекта
        :param x: координата х
        :param y: координата y
        """
        frame = Frame(x, y, x, y)
        prop = Properties(self.pen_color, self.pen_width, self.brush_color)

        if self.object_type == "rect":
            rect = Rectangle(frame, prop)
            self.store.add(rect)

        elif self.object_type == "ellipse":
            ellipse = Ellipse(frame, prop)
            self.store.add(ellipse)

        elif self.object_type == "line":
            line = Line(frame, prop)
            self.store.add(line)


class Store:
    """
    Класс хранилище объектов
    """

    def __iter__(self):
        return iter(self.list)

    def __init__(self):
        self.list = []

    def add(self, object):
        """
        Метод добавления объекта в хранилище
        :param object: объект-фигура
        """
        self.list.append(object)

    def clear(self):
        """
        Очистка хранилища
        """
        self.list = []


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

    def try_grab(self, x, y):
        """
        Попытка потащить за маркер выделенной фигуры
        :param x: координата х при нажатии мышки
        :param y: координата y при нажатии мышки
        """
        self.grabbed = False
        for select in self:
            if select.try_grab(x, y):
                self.grabbed = True
        return self.grabbed

    def try_drag_to(self, x, y):
        """
        Перерисовка при перетаскивании маркера
        :param x: координата х при нажатии мышки
        :param y: координата y при нажатии мышки
        """
        self.drag_state = False
        for select in self:
            select.try_drag_to(x, y)
            self.drag_state = True
        self.list[0].set_point(x, y)


class Scene:
    """
    Класс сцены
    """

    def __init__(self, store, painter, selection_store, figure_renderer):
        self.store = store
        self.painter = painter
        self.selection_store = selection_store
        self.figure_renderer = figure_renderer

    def repaint(self):
        """
        Метод перерисовки граф примитивов
        """
        self.painter.clear()
        for object in self.store:
            self.figure_renderer.draw(object)
        for select in self.selection_store:
            select.draw(self.painter)
