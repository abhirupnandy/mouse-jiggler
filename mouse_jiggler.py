#!/usr/bin/env python3
"""Small cross-platform mouse jiggler UI using only uv/pip packages."""
import sys
from PySide6.QtCore import QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QApplication, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QVBoxLayout, QWidget


def move_mouse(x, y):
    try:
        import pyautogui
        pyautogui.moveRel(x, y, duration=0.05, _pause=False)
    except Exception as exc:
        raise RuntimeError(f"Mouse control unavailable: {exc}") from exc


class MouseJiggler(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mouse Jiggler")
        self.setFixedWidth(360)
        self.x_input, self.y_input, self.interval_input = QLineEdit("10"), QLineEdit("0"), QLineEdit("30")
        self.status = QLabel("Stopped")
        self.start_button, self.stop_button, self.move_button = QPushButton("Start"), QPushButton("Stop (Ctrl+C)"), QPushButton("Move now")
        self.stop_button.setEnabled(False)
        self.start_button.clicked.connect(self.start)
        self.stop_button.clicked.connect(self.stop)
        self.move_button.clicked.connect(self.move_once)
        QShortcut(QKeySequence("Ctrl+C"), self).activated.connect(self.stop)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.jiggle)
        form = QFormLayout()
        form.addRow("X offset (pixels)", self.x_input)
        form.addRow("Y offset (pixels)", self.y_input)
        form.addRow("Interval (seconds)", self.interval_input)
        buttons = QHBoxLayout()
        buttons.addWidget(self.start_button)
        buttons.addWidget(self.stop_button)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("<h2>Mouse Jiggler</h2>"))
        layout.addWidget(QLabel("Move the pointer by X/Y pixels at a regular interval."))
        layout.addLayout(form)
        layout.addLayout(buttons)
        layout.addWidget(self.move_button)
        layout.addWidget(self.status)
        layout.addWidget(QLabel("Ctrl+C stops movement while this window is focused."))

    def values(self):
        x, y, interval = int(self.x_input.text()), int(self.y_input.text()), float(self.interval_input.text())
        if interval <= 0:
            raise ValueError("Interval must be greater than 0.")
        return x, y, interval

    def move_once(self):
        try:
            x, y, _ = self.values()
            move_mouse(x, y)
            self.status.setText(f"Moved by ({x}, {y}) pixels")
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
        self.status.setText("Running")
        self.timer.start(max(1, round(interval * 1000)))

    def jiggle(self):
        try:
            x, y, _ = self.values()
            move_mouse(x, y)
        except (ValueError, RuntimeError) as exc:
            QMessageBox.warning(self, "Mouse Jiggler", str(exc))
            self.stop()

    def stop(self):
        self.timer.stop()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status.setText("Stopped")


def main():
    app = QApplication(sys.argv)
    window = MouseJiggler()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
