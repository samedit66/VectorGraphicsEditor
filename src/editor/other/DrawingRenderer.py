from editor.model.DrawingChange import DrawingChange, DrawingChangeListener


class DrawingRenderer(DrawingChangeListener):
    """Подписчик модели: рисует актуальное состояние и экранное выделение."""

    def __init__(self, store, painter, selection_store):
        self.store = store
        self.painter = painter
        self.selection_store = selection_store
        self.preview = None

    def on_drawing_changed(self, change: DrawingChange) -> None:
        self.preview = None
        self.selection_store.retain_objects(tuple(self.store))
        self.repaint()

    def repaint(self):
        """Полная отрисовка для начального состояния и изменений модели."""
        self.painter.clear()
        replacements = {}
        if self.preview is not None and self.preview.kind != "add":
            replacements = {
                id(object): preview
                for object, preview in zip(
                    self.preview.objects, self.preview.previews, strict=True
                )
            }
        for object in self.store:
            self.painter.draw(replacements.get(id(object), object))
        if self.preview is not None and self.preview.kind == "add":
            for object in self.preview.previews:
                self.painter.draw(object)
        self.repaint_selection()

    def repaint_selection(self):
        """Обновляет только маркеры; геометрия рисунка не перерисовывается."""
        self.painter.clear_selection()
        if self.preview is not None:
            return
        for select in self.selection_store:
            select.change_selection()
            select.draw(self.painter)

    def set_preview(self, preview):
        self.preview = preview
        self.repaint()

    def clear_preview(self):
        if self.preview is not None:
            self.preview = None
            self.repaint()
