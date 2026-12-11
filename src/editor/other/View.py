from pathlib import Path

from PyQt5 import QtCore
from PyQt5.QtCore import QPointF, QSize, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QIcon, QKeySequence
from PyQt5.QtWidgets import (
    QAction,
    QColorDialog,
    QGraphicsScene,
    QGraphicsView,
    QLabel,
    QMainWindow,
    QSpinBox,
    QToolBar,
    QVBoxLayout,
    QWidget,
)

from editor.model.DrawingChange import DrawingChangeListener
from editor.model.EditorModel import EditorModel
from editor.model.Point import Point
from editor.other.DrawingRenderer import DrawingRenderer
from editor.other.EditorController import EditorController
from editor.other.Painter import Painter
from editor.other.Selection import SelectionFactory, SelectionStore


def _history_shortcuts(standard, *alternatives):
    """Qt может уже включать Ctrl-комбинацию в платформенный набор."""
    candidates = [
        *QKeySequence.keyBindings(standard),
        *(QKeySequence(value) for value in alternatives),
    ]
    return list({sequence.toString(): sequence for sequence in candidates}.values())


class HistoryActions(DrawingChangeListener):
    """Адаптер событий модели к доступности Qt-действий истории."""

    def __init__(self, model, undo_action, redo_action):
        self.model = model
        self.undo_action = undo_action
        self.redo_action = redo_action
        self.update()

    def update(self):
        self.undo_action.setEnabled(self.model.can_undo)
        self.redo_action.setEnabled(self.model.can_redo)

    def on_drawing_changed(self, change):
        self.update()


class GraphicsScene(QGraphicsScene):
    clicked = pyqtSignal(QPointF)
    released = pyqtSignal(QPointF)
    move = pyqtSignal(QPointF)
    keypresssignal = pyqtSignal(bool)

    def mousePressEvent(self, event):
        """
        Событие нажатия мышки
        """
        sp = event.scenePos()
        self.keypresssignal.emit(bool(event.modifiers() & Qt.ControlModifier))
        self.clicked.emit(sp)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        """
        Событие при разжатии мыши
        """
        sp = event.scenePos()
        self.released.emit(sp)
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        """
        Событие передвижения нажатой кнопки мыши
        """
        sp = event.scenePos()
        self.move.emit(sp)
        super().mouseMoveEvent(event)

    def keyPressEvent(self, event):
        """
        Событие нажатия клавиши
        """
        ctrl = bool(event.modifiers() & Qt.ControlModifier)
        self.keypresssignal.emit(ctrl)
        super().keyPressEvent(event)


class View(QMainWindow):
    """
    Класс представление редактора
    """

    def __init__(self):
        super().__init__()

        # Определение размеров и title окна GraphObject
        self.resize(520, 550)
        self.setWindowTitle("GraphicsEditor")
        # Виджет для отображение GraphicsScene()
        self.grview = QGraphicsView()
        self.grview.scale(1, -1)
        # Фрейм на котором происходит отрисовка
        self.scene = GraphicsScene()
        self.scene.setSceneRect(-250, -250, 500, 500)
        # Включаем поддержку отслеживания нажатия/движения мыши
        self.setMouseTracking(True)
        # Подключаем GraphicsScene к QGraphicsView
        self.grview.setScene(self.scene)
        # Подключаем actions к сцене
        self.set_actions()
        # Подключаем дополнительные виджеты
        self.centralWidget = QWidget()
        self.setCentralWidget(self.centralWidget)
        layout = QVBoxLayout(self.centralWidget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.grview)

        # Подключаем основу и контур
        self.pen_color = "#000000"
        self.value_width = 1
        # Инициализация контроллера
        model = EditorModel()
        selection_store = SelectionStore()
        drawing_scene = DrawingRenderer(model, Painter(self.scene), selection_store)
        model.subscribe(drawing_scene)
        self.controller = EditorController(
            model, drawing_scene, selection_store, SelectionFactory()
        )
        self.history_actions = HistoryActions(model, self.undo_action, self.redo_action)
        model.subscribe(self.history_actions)
        drawing_scene.repaint()

        # Подключаем методы по нажатию на action
        self.scene.clicked.connect(self.point1)
        self.scene.released.connect(self.point2)
        self.scene.move.connect(self.point3)
        self.scene.keypresssignal.connect(self.set_ctrl_state)

        # Подключаем методы по нажатию на action в toolbar
        self.trash_action.triggered.connect(self.clear)
        self.undo_action.triggered.connect(self.controller.undo)
        self.redo_action.triggered.connect(self.controller.redo)
        self.delete_action.triggered.connect(self.controller.delete_selected)
        self.cancel_action.triggered.connect(self.controller.cancel_interaction)
        self.line_action.triggered.connect(self.click_line)
        self.rect_action.triggered.connect(self.click_rect)
        self.select_action.triggered.connect(self.click_select)
        self.circle_action.triggered.connect(self.click_circle)
        self.color_selection.triggered.connect(self.open_color_dialog)
        self.circuit_selection.triggered.connect(self.open_color_brush)
        self.spin_box.valueChanged.connect(self.spinbox_changed)
        self.group_action.triggered.connect(self.group_event)
        self.ungroup_action.triggered.connect(self.ungroup_event)

        self.show()

    def closeEvent(self, event):
        self.controller.model.unsubscribe(self.controller.scene)
        self.controller.model.unsubscribe(self.history_actions)
        super().closeEvent(event)

    def set_ctrl_state(self, pressed):
        if pressed:
            self.controller.ctrl_on()
        else:
            self.controller.ctrl_off()

    def set_actions(self):
        icons = Path(__file__).resolve().parent / "images"
        # Тул бар
        self.figure_toolbar = QToolBar("figure")
        self.figure_toolbar.setIconSize(QSize(14, 14))
        self.addToolBar(self.figure_toolbar)
        # кнопка line
        self.line_action = QAction(QIcon(str(icons / "line.png")), "line", self)
        self.line_action.setStatusTip("line")
        self.figure_toolbar.addAction(self.line_action)
        # кнопка rectangle
        self.rect_action = QAction(QIcon(str(icons / "rect.png")), "rectangle", self)
        self.rect_action.setStatusTip("rect")
        self.figure_toolbar.addAction(self.rect_action)
        # кнопка круг
        self.circle_action = QAction(QIcon(str(icons / "circle.ico")), "circle", self)
        self.circle_action.setStatusTip("circle")
        self.figure_toolbar.addAction(self.circle_action)
        # кнопка select
        self.select_action = QAction(QIcon(str(icons / "select.ico")), "select", self)
        self.select_action.setStatusTip("select")
        self.figure_toolbar.addAction(self.select_action)
        # group
        self.group_action = QAction(QIcon(str(icons / "group.ico")), "group", self)
        self.group_action.setStatusTip("group")
        self.figure_toolbar.addAction(self.group_action)
        # ungroup
        self.ungroup_action = QAction(
            QIcon(str(icons / "ungroup.ico")), "ungroup", self
        )
        self.ungroup_action.setStatusTip("ungroup")
        self.figure_toolbar.addAction(self.ungroup_action)
        # кнопка очистки
        self.trash_action = QAction(QIcon(str(icons / "trash.png")), "trash", self)
        self.trash_action.setText("Очистить")
        self.trash_action.setStatusTip("Очистить рисунок")
        self.figure_toolbar.addAction(self.trash_action)
        self.delete_action = QAction("Удалить", self)
        self.delete_action.setShortcut(QKeySequence.Delete)
        self.figure_toolbar.addAction(self.delete_action)
        self.undo_action = QAction(QIcon(str(icons / "undo.ico")), "Отменить", self)
        self.undo_action.setShortcuts(_history_shortcuts(QKeySequence.Undo, "Ctrl+Z"))
        self.figure_toolbar.addAction(self.undo_action)
        self.redo_action = QAction("Повторить", self)
        self.redo_action.setShortcuts(
            _history_shortcuts(QKeySequence.Redo, "Ctrl+Shift+Z", "Ctrl+Y")
        )
        self.figure_toolbar.addAction(self.redo_action)
        self.cancel_action = QAction("Отменить жест", self)
        self.cancel_action.setShortcut(QKeySequence(Qt.Key_Escape))
        self.addAction(self.cancel_action)
        # кнопка выбора цвета
        self.color_selection = QAction("Сменить цвет \nфигуры", self)
        self.color_selection.setStatusTip("color")
        self.figure_toolbar.addAction(self.color_selection)
        # кнопка выбора цвета
        self.circuit_selection = QAction("Сменить цвет \nконтура", self)
        self.circuit_selection.setStatusTip("color")
        self.figure_toolbar.addAction(self.circuit_selection)
        self.label = QLabel(self)

        self.label.setText("Толщина ручки: ")
        self.figure_toolbar.addWidget(self.label)
        # спин-бокс
        self.spin_box = QSpinBox(self)
        self.figure_toolbar.addWidget(self.spin_box)

    def clear(self):
        """
        Метод очистки сцены
        """
        self.controller.clear()

    def open_color_dialog(self):
        """
        Смена цвета фигуры
        """
        brush_color = QColorDialog.getColor()
        if brush_color.isValid():
            self.controller.set_brush_style(brush_color.name(QColor.HexArgb))

    def open_color_brush(self):
        """
        Смена цвета контура фигуры
        """
        color = QColorDialog.getColor()
        if color.isValid():
            self.pen_color = color.name(QColor.HexArgb)
            self.controller.set_pen_style(self.pen_color, self.value_width)

    def spinbox_changed(self, value):
        """
        Смена толщины ручки
        """
        self.value_width = value
        self.controller.set_pen_style(self.pen_color, self.value_width)

    def click_line(self):
        """
        Смена состояния на line
        """
        self.controller.set_object_type("line")
        self.controller.change_state("create")

    def click_rect(self):
        """
        Смена состояния на rect
        """
        self.controller.set_object_type("rect")
        self.controller.change_state("create")

    def click_circle(self):
        """
        Смена состояния на circle
        """
        self.controller.set_object_type("ellipse")
        self.controller.change_state("create")

    def click_select(self):
        """
        Смена состояния на select
        """
        self.controller.set_object_type("select")
        self.controller.change_state("empty")

    def point1(self, p):
        """
        Получение координат
        при нажатии мышки
        """
        self.controller.mouse_clicked(Point(p.x(), p.y()))

    def point2(self, p):
        """
        Получение координат
        при разжатии мышки
        """
        self.controller.mouse_realised(Point(p.x(), p.y()))

    def point3(self, p):

        self.controller.mouse_move(Point(p.x(), p.y()))

    def keyPressEvent(self, e):
        """
        Событие нажатия клавиши клавиатуры
        """
        if e.key() == QtCore.Qt.Key_Control:
            self.controller.ctrl_on()

    def keyReleaseEvent(self, event):
        """
        Событие разжатия клавиши клавиатуры
        """
        if event.key() == QtCore.Qt.Key_Control:
            self.controller.ctrl_off()

    def group_event(self):
        """
        Метод группировки фигур
        """
        self.controller.group()

    def ungroup_event(self):
        """
        Метод разгруппировки фигур
        """
        self.controller.ungroup_state()
        self.controller.ungroup()
