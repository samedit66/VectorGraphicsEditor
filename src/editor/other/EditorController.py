from editor.model.DrawingObject import ShapeGroup
from editor.model.Point import Point
from editor.other.DragPreview import DragPreview
from editor.other.ShapeFactory import ShapeFactory


class EditorController:
    """Переводит действия пользователя в завершённые операции рисунка."""

    def __init__(self, model, scene, selection_store, selection_factory):
        self.model = model
        self.scene = scene
        self.selection_store = selection_store
        self.selection_factory = selection_factory
        self.object_factory = ShapeFactory()
        self.preview: DragPreview | None = None
        self.active_state = ActiveStateContainer(self)

    def change_state(self, new_state):
        self.cancel_interaction()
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

    def ctrl_on(self):
        self.active_state.ctrl_state = True

    def ctrl_off(self):
        self.active_state.ctrl_state = False

    def _selection_state(self):
        count = len(self.selection_store.selected_objects())
        return "empty" if count == 0 else "single" if count == 1 else "multi"

    def cancel_interaction(self):
        self.preview = None
        self.scene.clear_preview()
        self.active_state.change_state(self._selection_state())

    def group(self):
        self.cancel_interaction()
        group = self.model.group(self.selection_store.selected_objects())
        if group is not None:
            self.clear_selection()
            self.selection_store.add(self.selection_factory.create(group))
        self.active_state.change_state(self._selection_state())
        self.scene.repaint_selection()

    def ungroup(self):
        self.cancel_interaction()
        group = next(
            (
                object
                for object in reversed(self.selection_store.selected_objects())
                if isinstance(object, ShapeGroup)
            ),
            None,
        )
        if group is not None:
            self.model.ungroup(group)
            self.clear_selection()
        self.active_state.change_state(self._selection_state())
        self.scene.repaint_selection()

    def ungroup_state(self):
        self.cancel_interaction()

    def clear(self):
        self.cancel_interaction()
        self.model.clear()
        self.clear_selection()
        self.active_state.change_state("empty")
        self.scene.repaint_selection()

    def delete_selected(self):
        self.cancel_interaction()
        self.model.remove_objects(self.selection_store.selected_objects())
        self.clear_selection()
        self.active_state.change_state("empty")
        self.scene.repaint_selection()

    def undo(self):
        self.cancel_interaction()
        self.clear_selection()
        self.active_state.change_state("empty")
        self.model.undo()
        self.scene.repaint_selection()

    def redo(self):
        self.cancel_interaction()
        self.clear_selection()
        self.active_state.change_state("empty")
        self.model.redo()
        self.scene.repaint_selection()

    def clear_selection(self):
        self.selection_store.clear_selection()

    def try_select(self, point: Point):
        for object in reversed(self.model.store):
            if object.in_body(point):
                self.selection_store.add(self.selection_factory.create(object))
                return True
        return False

    def begin_creation(self, point: Point):
        object = self.object_factory.create_object(point)
        self.preview = DragPreview("add", (object,), point)
        self.scene.set_preview(self.preview)
        self.active_state.change_state("drag")

    def begin_selection_drag(self, point: Point):
        if self.active_state.ctrl_state:
            self.try_select(point)
            self.active_state.change_state(self._selection_state())
            return

        selected = self.selection_store.selected_objects()
        if len(selected) == 1:
            selector = next(iter(self.selection_store))
            if selector.try_grab(point):
                self._begin_drag(point, selector.drag or 0)
                return
        elif any(object.in_body(point) for object in selected):
            self._begin_drag(point)
            return

        self.clear_selection()
        if self.try_select(point):
            self._begin_drag(point)
        else:
            self.active_state.change_state("empty")

    def _begin_drag(self, point: Point, marker: int = 0):
        self.preview = DragPreview(
            "resize" if marker else "move",
            self.selection_store.selected_objects(),
            point,
            marker,
        )
        self.scene.set_preview(self.preview)
        self.active_state.change_state("drag")

    def update_drag(self, point: Point):
        if self.preview is not None:
            self.preview.update(point)
            self.scene.repaint()

    def finish_drag(self, point: Point):
        preview = self.preview
        if preview is None:
            return
        preview.update(point)
        self.preview = None
        self.scene.clear_preview()
        if preview.kind == "add":
            object = preview.previews[0]
            self.model.add_object(object)
            self.clear_selection()
            self.selection_store.add(self.selection_factory.create(object))
        elif preview.kind == "move":
            self.model.move_objects(
                preview.objects,
                point.x - preview.start.x,
                point.y - preview.start.y,
            )
        else:
            self.model.set_object_bounds(preview.objects[0], preview.previews[0].bounds)
        self.active_state.change_state(self._selection_state())
        self.scene.repaint_selection()


class ActiveStateContainer:
    def __init__(self, editor):
        self.editor = editor
        self.ctrl_state = False
        self.current_state = "empty"
        self.state = EmptyState(editor, self)

    def change_state(self, new_state):
        states = {
            "empty": EmptyState,
            "create": ObjectCreateState,
            "single": SingleSelState,
            "multi": MultiSelState,
            "drag": DragState,
        }
        self.current_state = new_state
        self.state = states[new_state](self.editor, self)

    def mouse_clicked(self, point: Point):
        self.state.mouse_clicked(point)

    def mouse_realised(self, point: Point):
        self.state.mouse_realised(point)

    def mouse_move(self, point: Point):
        self.state.mouse_move(point)


class State:
    def __init__(self, editor, active_state):
        self.editor = editor
        self.active_state = active_state

    def mouse_clicked(self, point: Point):
        self.editor.begin_selection_drag(point)

    def mouse_realised(self, point: Point):
        pass

    def mouse_move(self, point: Point):
        pass


class ObjectCreateState(State):
    def __init__(self, editor, active_state):
        super().__init__(editor, active_state)
        self.editor.clear_selection()

    def mouse_clicked(self, point: Point):
        self.editor.begin_creation(point)


class EmptyState(State):
    pass


class SingleSelState(State):
    pass


class MultiSelState(State):
    pass


class DragState(State):
    def mouse_clicked(self, point: Point):
        pass

    def mouse_realised(self, point: Point):
        self.editor.finish_drag(point)

    def mouse_move(self, point: Point):
        self.editor.update_drag(point)
