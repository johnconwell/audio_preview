"""A horizontal slider that jumps straight to where it is clicked."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QSlider, QStyle, QStyleOptionSlider


class SeekSlider(QSlider):
    """QSlider that follows the mouse from the very first click.

    Pressing anywhere on the slider moves the handle to that point and starts
    a drag; moving the mouse keeps the handle under the cursor; releasing
    ends the drag. The standard ``sliderPressed``, ``sliderMoved`` and
    ``sliderReleased`` signals are emitted, so a click behaves like a very
    short drag.
    """

    def __init__(self, parent=None) -> None:
        super().__init__(Qt.Orientation.Horizontal, parent)

    def _value_at(self, x: int) -> int:
        option = QStyleOptionSlider()
        self.initStyleOption(option)
        style = self.style()
        groove = style.subControlRect(
            QStyle.ComplexControl.CC_Slider, option,
            QStyle.SubControl.SC_SliderGroove, self,
        )
        handle = style.subControlRect(
            QStyle.ComplexControl.CC_Slider, option,
            QStyle.SubControl.SC_SliderHandle, self,
        )
        span = max(1, groove.width() - handle.width())
        offset = min(span, max(0, x - groove.x() - handle.width() // 2))
        return QStyle.sliderValueFromPosition(
            self.minimum(), self.maximum(), offset, span, option.upsideDown,
        )

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton or not self.isEnabled():
            super().mousePressEvent(event)
            return
        event.accept()
        self.setSliderDown(True)  # emits sliderPressed
        self.setSliderPosition(self._value_at(event.position().toPoint().x()))

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if not self.isSliderDown():
            super().mouseMoveEvent(event)
            return
        event.accept()
        self.setSliderPosition(self._value_at(event.position().toPoint().x()))

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() != Qt.MouseButton.LeftButton or not self.isSliderDown():
            super().mouseReleaseEvent(event)
            return
        event.accept()
        self.setSliderPosition(self._value_at(event.position().toPoint().x()))
        self.setSliderDown(False)  # emits sliderReleased
