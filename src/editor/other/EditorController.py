from editor.other.ShapeFactory import ShapeFactory
from editor.model.Point import Point


class EditorController:
    """
    Класс контроллер
    """

    def __init__(self, model, scene, selection_store, selection_factory):
        self.model = model
        self.scene = scene
        self.selection_store = selection_store
        self.selection_factory = selection_factory
        self.object_factory = ShapeFactory()
        self.active_state = ActiveStateContainer(self)
        self.scene.repaint_selection()

    def change_state(self, new_state):
        self.active_state.change_state(new_state)
        self.scene.repaint_selection()

    def set_object_type(self, object):
        self.object_factory.set_object_type(object)

    def set_pen_style(self, pen_color, pen_width):
        self.object_factory.set_pen_style(pen_color, pen_width)

    def set_brush_style(self, brush_color):
        self.object_factory.set_brush_style(brush_color)

    def mouse_clicked(self, point: Point):
        self.active_state.mouse_clicked(point)
        self.scene.repaint_selection()

    def mouse_realised(self, point: Point):
        self.active_state.mouse_realised(point)
        self.scene.repaint_selection()

    def mouse_move(self, point: Point):
        self.active_state.mouse_move(point)
        self.scene.repaint_selection()

    def ctrl_on(self):
        self.active_state.ctrl_on()

    def ctrl_off(self):
        self.active_state.ctrl_off()

    def group(self):
        group = self.model.group(self.selection_store.selected_objects())
        if group is not None:
            self.clear_selection()
            self.selection_store.add(self.selection_factory.create(group))
        self.scene.repaint_selection()

    def ungroup(self):
        members = self.model.ungroup(self.selection_store.selected_objects())
        if members is not None:
            self.clear_selection()
        self.scene.repaint_selection()

    def ungroup_state(self):
        self.active_state.ungroup_state()
        self.scene.repaint_selection()

    def clear(self):
        self.model.clear()
        self.clear_selection()
        self.scene.repaint_selection()

    def create_object(self, point: Point):
        object = self.object_factory.create_object(point)
        self.model.add_object(object)
        self.selection_store.add(self.selection_factory.create(object))
        return object

    def try_select(self, point: Point):
        for object in self.model.store:
            if object.in_body(point):
                self.selection_store.add(self.selection_factory.create(object))
                return True
        return False

    def clear_selection(self):
        self.selection_store.clear_selection()

    def try_grab(self, point: Point):
        return self.selection_store.try_grab(point)

    def try_drag_to(self, point: Point):
        self.selection_store.try_drag_to(point)


class ActiveStateContainer:
    """
    Контроль состояний
    """

    def __init__(self, editor):
        self.editor = editor
        self.current_state = None
        self.state = EmptyState(self.editor, self)

    def change_state(self, new_state):
        """
        Метод смены состояний
        :param new_state: новое состояние
        """
        self.current_state = new_state

        if self.current_state == "empty":
            self.state = EmptyState(self.editor, self)
        elif self.current_state == "create":
            self.state = ObjectCreateState(self.editor, self)
        elif self.current_state == "single":
            self.state = SingleSelState(self.editor, self)
        elif self.current_state == "multi":
            self.state = MultiSelState(self.editor, self)
        elif self.current_state == "drag":
            self.state = DragState(self.editor, self)

    def ctrl_on(self):
        self.state.ctrl_on()

    def ctrl_off(self):
        self.state.ctrl_off()

    def ungroup_state(self):
        self.state.ungroup_state()

    def mouse_clicked(self, point: Point):
        self.state.mouse_clicked(point)

    def mouse_realised(self, point: Point):
        self.state.mouse_realised(point)

    def mouse_move(self, point: Point):
        self.state.mouse_move(point)


class State:
    """
    Класс состояния
    """

    def __init__(self, editor, active_state):
        self.editor = editor
        self.active_state = active_state
        self.ctrl_state = False

    def mouse_clicked(self, point: Point):
        pass

    def mouse_realised(self, point: Point):
        pass

    def mouse_move(self, point: Point):
        pass

    def ctrl_on(self):
        self.ctrl_state = True

    def ctrl_off(self):
        self.ctrl_state = False

    def ungroup_state(self):
        pass


class ObjectCreateState(State):
    """
    Класс состояния создания
    """

    def __init__(self, editor, active_state):
        super().__init__(editor, active_state)
        self.editor.clear_selection()

    def mouse_clicked(self, point: Point):
        self.editor.create_object(point)
        self.editor.try_grab(point)
        self.active_state.change_state("drag")

    def mouse_realised(self, point: Point):
        pass

    def mouse_move(self, point: Point):
        pass


class EmptyState(State):
    """
    Класс пустого состояния
    """

    def __init__(self, editor, active_state):
        super().__init__(editor, active_state)
        self.editor.clear_selection()

    def mouse_clicked(self, point: Point):
        if self.editor.try_select(point):
            self.active_state.change_state("single")
            if self.editor.try_grab(point):
                self.active_state.change_state("drag")

    def mouse_realised(self, point: Point):
        pass

    def mouse_move(self, point: Point):
        pass


class DragState(State):
    """
    Класс состояния протяжки
    """

    def __init__(self, editor, active_state):
        super().__init__(editor, active_state)

    def mouse_realised(self, point: Point):
        self.active_state.change_state("single")

    def mouse_move(self, point: Point):
        self.editor.try_drag_to(point)


class SingleSelState(State):
    """
    Класс состояния при одном выделении
    """

    def __init__(self, editor, active_state):
        super().__init__(editor, active_state)

    def mouse_clicked(self, point: Point):
        if self.editor.try_grab(point):
            self.active_state.change_state("drag")

        elif self.editor.try_select(point):
            if self.ctrl_state:
                self.active_state.change_state("multi")
            else:
                self.editor.clear_selection()
                self.editor.try_select(point)
            self.editor.try_grab(point)
            self.active_state.change_state("drag")
        else:
            self.active_state.change_state("empty")

    def mouse_realised(self, point: Point):
        pass

    def mouse_move(self, point: Point):
        pass


class MultiSelState(State):
    """
    Класс состояния при множественном выделении
    """

    def __init__(self, editor, active_state):
        super().__init__(editor, active_state)

    def mouse_clicked(self, point: Point):
        if self.ctrl_state:
            self.editor.try_select(point)
            self.editor.try_grab(point)
