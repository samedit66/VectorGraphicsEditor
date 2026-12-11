from editor.model.DrawingChange import DrawingChange, DrawingChangeListener


class DrawingRenderer(DrawingChangeListener):
    """Подписчик модели: рисует актуальное состояние и экранное выделение."""

    def __init__(self, store, painter, selection_store):
        self.store = store
        self.painter = painter
        self.selection_store = selection_store

    def on_drawing_changed(self, change: DrawingChange) -> None:
        self.selection_store.retain_objects(tuple(self.store))
        self.repaint()

    def repaint(self):
        """Полная отрисовка для начального состояния и изменений модели."""
        self.painter.clear()
        for object in self.store:
            self.painter.draw(object)
        self.repaint_selection()

    def repaint_selection(self):
        """Обновляет только маркеры; геометрия рисунка не перерисовывается."""
        self.painter.clear_selection()
        for select in self.selection_store:
            select.change_selection()
            select.draw(self.painter)
