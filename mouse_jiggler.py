#!/usr/bin/env python3
"""Windows mouse jiggler with a compact UI and screen coordinate picker."""
import sys
from threading import Thread

from PySide6.QtCore import QTimer, Qt, Signal
from PySide6.QtGui import QDoubleValidator, QIntValidator, QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication, QFormLayout, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QVBoxLayout, QWidget


def move_mouse(x, y, absolute=False):
    try:
        import pyautogui
        if absolute:
            pyautogui.moveTo(x, y, duration=0.05, _pause=False)
        else:
            pyautogui.moveRel(x, y, duration=0.05, _pause=False)
    except Exception as exc:
        raise RuntimeError(f"Mouse control unavailable: {exc}") from exc


class MouseJiggler(QWidget):
    picked = Signal(int, int)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mouse Jiggler")
        self.setFixedSize(430, 520)
        self.setObjectName("window")
        self.picking = False
        self.absolute_mode = False
        self.listener = None
        self._build_ui()
        self._apply_style()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.jiggle)
        self.picked.connect(self._set_picked_coordinates)
        QShortcut(QKeySequence("Ctrl+C"), self).activated.connect(self.stop)

    def _build_ui(self):
        self.x_input, self.y_input = QLineEdit("10"), QLineEdit("0")
        self.interval_input = QLineEdit("30")
        self.x_input.setValidator(QIntValidator(-100000, 100000, self))
        self.y_input.setValidator(QIntValidator(-100000, 100000, self))
        interval_validator = QDoubleValidator(0.1, 86400.0, 2, self)
        interval_validator.setNotation(QDoubleValidator.StandardNotation)
        self.interval_input.setValidator(interval_validator)
        self.x_input.setPlaceholderText("e.g. 10")
        self.y_input.setPlaceholderText("e.g. 0")
        self.interval_input.setPlaceholderText("e.g. 30")
        self.status = QLabel("Ready to start")
        self.status.setObjectName("status")
        self.indicator = QLabel("●")
        self.indicator.setObjectName("indicatorOff")
        self.start_button = QPushButton("▶  Start jiggling")
        self.stop_button = QPushButton("■  Stop")
        self.pick_button = QPushButton("⌖  Pick screen coordinates")
        self.move_button = QPushButton("Move once")
        self.stop_button.setEnabled(False)
        self.pick_button.clicked.connect(self.start_picker)
        self.start_button.clicked.connect(self.start)
        self.stop_button.clicked.connect(self.stop)
        self.move_button.clicked.connect(self.move_once)

        header = QHBoxLayout()
        title = QLabel("Mouse Jiggler")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        header.addWidget(QLabel("WINDOWS"))

        card = QFrame()
        card.setObjectName("card")
        form = QFormLayout(card)
        form.setSpacing(14)
        form.addRow("X movement", self.x_input)
        form.addRow("Y movement", self.y_input)
        form.addRow("Interval (seconds)", self.interval_input)
        hint = QLabel("Manual values move relatively; picked points use absolute screen coordinates.")
        hint.setObjectName("hint")
        form.addRow("", hint)

        buttons = QGridLayout()
        buttons.addWidget(self.start_button, 0, 0)
        buttons.addWidget(self.stop_button, 0, 1)
        buttons.addWidget(self.pick_button, 1, 0, 1, 2)
        buttons.addWidget(self.move_button, 2, 0, 1, 2)
        buttons.setSpacing(10)

        status_box = QHBoxLayout()
        status_box.addWidget(self.indicator)
        status_box.addWidget(self.status)
        status_box.addStretch()
        status_box.addWidget(QLabel("Ctrl+C to stop"))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 26, 28, 24)
        layout.setSpacing(18)
        layout.addLayout(header)
        subtitle = QLabel("Keep your computer active with precise, lightweight movement.")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)
        layout.addWidget(card)
        layout.addLayout(buttons)
        layout.addStretch()
        layout.addLayout(status_box)

    def _apply_style(self):
        self.setStyleSheet("""
            QWidget#window { background: #f5f7fb; color: #172033; font-size: 13px; }
            QLabel#title { color: #172033; font-size: 25px; font-weight: 700; }
            QLabel#subtitle, QLabel#hint { color: #68738a; }
            QLabel#hint { font-size: 11px; }
            QLabel#status { color: #34405a; font-weight: 600; }
            QLabel#indicatorOff { color: #aab3c3; font-size: 18px; }
            QFrame#card { background: white; border: 1px solid #e2e7f0; border-radius: 14px; padding: 12px; }
            QLineEdit { background: #f8faff; border: 1px solid #d7deea; border-radius: 8px; padding: 9px; color: #172033; }
            QLineEdit:focus { border: 2px solid #4778e8; padding: 8px; }
            QPushButton { background: #e8edf8; border: 0; border-radius: 9px; padding: 11px; color: #23304a; font-weight: 600; }
            QPushButton:hover { background: #dce5f8; }
            QPushButton:disabled { color: #a8b0bf; background: #edf0f5; }
            QPushButton#primary { background: #4778e8; color: white; }
            QPushButton#primary:hover { background: #3769da; }
            QPushButton#pick { background: #e4f4ef; color: #167258; }
        """)
        self.start_button.setObjectName("primary")
        self.pick_button.setObjectName("pick")

    def values(self):
        x, y, interval = int(self.x_input.text()), int(self.y_input.text()), float(self.interval_input.text())
        if interval <= 0:
            raise ValueError("Interval must be greater than 0.")
        return x, y, interval

    def start_picker(self):
        if self.picking:
            return
        try:
            from pynput import mouse
        except ImportError:
            QMessageBox.warning(self, "Picker unavailable", "Install the picker dependency with: pip install pynput")
            return
        self.picking = True
        self.status.setText("Click anywhere on screen to choose a target…")
        self.pick_button.setText("Click a point on your screen…")
        self.hide()

        def on_click(x, y, _button, pressed):
            if pressed:
                self.picked.emit(int(x), int(y))
                return False

        self.listener = mouse.Listener(on_click=on_click)
        Thread(target=self.listener.start, daemon=True).start()

    def _set_picked_coordinates(self, x, y):
        self.x_input.setText(str(x))
        self.y_input.setText(str(y))
        self.picking = False
        self.pick_button.setText("⌖  Pick screen coordinates")
        self.absolute_mode = True
        self.status.setText(f"Target point selected: ({x}, {y})")
        self.show()
        self.raise_()
        self.activateWindow()

    def move_once(self):
        try:
            x, y, _ = self.values()
            move_mouse(x, y, self.absolute_mode)
            self.status.setText(f"Moved to ({x}, {y})" if self.absolute_mode else f"Moved by ({x}, {y}) pixels")
        except (ValueError, RuntimeError) as exc:
            QMessageBox.warning(self, "Mouse Jiggler", str(exc))

    def start(self):
        try:
            _, _, interval = self.values()
        except ValueError as exc:
            QMessageBox.warning(self, "Invalid input", str(exc))
            return
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.indicator.setObjectName("indicatorOn")
        self.indicator.setStyleSheet("color: #28a879; font-size: 18px;")
        self.status.setText("Jiggling is active")
        self.timer.start(max(1, round(interval * 1000)))

    def jiggle(self):
        try:
            x, y, _ = self.values()
            move_mouse(x, y, self.absolute_mode)
        except (ValueError, RuntimeError) as exc:
            self.stop()
            QMessageBox.warning(self, "Mouse Jiggler", str(exc))

    def stop(self):
        self.timer.stop()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.indicator.setStyleSheet("color: #aab3c3; font-size: 18px;")
        self.status.setText("Stopped")


def main():
    app = QApplication(sys.argv)
    window = MouseJiggler()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
