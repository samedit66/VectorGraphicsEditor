from abc import ABC, abstractmethod
from dataclasses import dataclass

from editor.model.DrawingObject import DrawingObject


@dataclass(frozen=True)
class DrawingChange:
    """Diff состава и геометрии рисунка."""

    added: tuple[DrawingObject, ...] = ()
    removed: tuple[DrawingObject, ...] = ()
    updated: tuple[DrawingObject, ...] = ()


class DrawingChangeListener(ABC):
    """Контракт слушателя событий рисования."""

    @abstractmethod
    def on_drawing_changed(self, change: DrawingChange) -> None:
        pass
