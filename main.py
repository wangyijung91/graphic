import math
import sys

from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen, QRadialGradient
from PyQt6.QtWidgets import (
    QApplication,
    QLabel,
    QMainWindow,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from shape_demos import CircleDemo, EllipseDemo, SkewEllipseDemo


WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 720

CIRCLE_MODE = "circle"
ELLIPSE_MODE = "ellipse"
SKEW_ELLIPSE_MODE = "skew_ellipse"

MODE_LABELS = {
    CIRCLE_MODE: "Circle",
    ELLIPSE_MODE: "Ellipse",
    SKEW_ELLIPSE_MODE: "Skew Ellipse",
}


class GraphicsCanvas(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.angle_degrees = 30.0
        self.current_mode = CIRCLE_MODE
        self.demos = {
            CIRCLE_MODE: CircleDemo(),
            ELLIPSE_MODE: EllipseDemo(),
            SKEW_ELLIPSE_MODE: SkewEllipseDemo(),
        }
        self.setMinimumSize(WINDOW_WIDTH, WINDOW_HEIGHT - 120)

    def set_angle(self, angle_degrees: float) -> None:
        self.angle_degrees = angle_degrees
        self.update()

    def set_mode(self, mode: str) -> None:
        self.current_mode = mode
        self.update()

    def current_demo(self):
        return self.demos[self.current_mode]

    def theme_colors(self) -> dict[str, QColor]:
        palettes = {
            CIRCLE_MODE: {
                "accent": QColor("#5bd1ff"),
                "accent_soft": QColor("#163c4f"),
                "warning": QColor("#ffbf69"),
            },
            ELLIPSE_MODE: {
                "accent": QColor("#89f0b5"),
                "accent_soft": QColor("#163f30"),
                "warning": QColor("#ffd670"),
            },
            SKEW_ELLIPSE_MODE: {
                "accent": QColor("#ff9f6e"),
                "accent_soft": QColor("#4a2618"),
                "warning": QColor("#ffe066"),
            },
        }
        return palettes[self.current_mode]

    def paintEvent(self, event) -> None:  # noqa: N802
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.draw_dashboard_background(painter)

        self.draw_title(painter)
        self.draw_shape_demo(painter)
        self.draw_formula_demo(painter)

    def draw_dashboard_background(self, painter: QPainter) -> None:
        base_gradient = QLinearGradient(0, 0, 0, self.height())
        base_gradient.setColorAt(0.0, QColor("#46515d"))
        base_gradient.setColorAt(0.35, QColor("#313b45"))
        base_gradient.setColorAt(1.0, QColor("#1c2329"))
        painter.fillRect(self.rect(), base_gradient)

        panel_gradient = QLinearGradient(0, 0, self.width(), self.height())
        panel_gradient.setColorAt(0.0, QColor(255, 255, 255, 20))
        panel_gradient.setColorAt(1.0, QColor(0, 0, 0, 40))
        painter.fillRect(self.rect(), panel_gradient)

        painter.setPen(QPen(QColor(255, 255, 255, 20), 1))
        for y in range(90, self.height(), 130):
            painter.drawLine(20, y, self.width() - 20, y)

        screw_pen = QPen(QColor("#11161b"), 1)
        for x, y in (
            (28, 28),
            (self.width() - 28, 28),
            (28, self.height() - 28),
            (self.width() - 28, self.height() - 28),
            (480, 28),
            (480, self.height() - 28),
        ):
            painter.setPen(screw_pen)
            painter.setBrush(QColor("#9da9b5"))
            painter.drawEllipse(x - 8, y - 8, 16, 16)
            painter.setPen(QPen(QColor("#5c6770"), 2))
            painter.drawLine(x - 4, y, x + 4, y)

    def draw_title(self, painter: QPainter) -> None:
        colors = self.theme_colors()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(15, 20, 24, 180))
        painter.drawRoundedRect(24, 18, self.width() - 48, 62, 12, 12)

        painter.setPen(colors["warning"])
        painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        painter.drawText(40, 43, "FLIGHT DISPLAY / TRIGONOMETRY VISUALIZER")
        painter.setPen(QColor("#e7edf2"))
        painter.setFont(QFont("Consolas", 16, QFont.Weight.Bold))
        painter.drawText(40, 66, "Primary Flight Math Panel")
        painter.setPen(colors["accent"])
        painter.setFont(QFont("Consolas", 11))
        painter.drawText(self.width() - 260, 55, f"MODE  {MODE_LABELS[self.current_mode].upper()}")

    def draw_shape_demo(self, painter: QPainter) -> None:
        panel_x = 40
        panel_y = 100
        panel_w = 420
        panel_h = 420
        colors = self.theme_colors()

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#141a20"))
        painter.drawRoundedRect(panel_x, panel_y, panel_w, panel_h, 24, 24)
        painter.setPen(QPen(QColor("#72808c"), 3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(panel_x + 6, panel_y + 6, panel_w - 12, panel_h - 12, 20, 20)

        center_x = panel_x + panel_w // 2
        center_y = panel_y + panel_h // 2
        radians = math.radians(self.angle_degrees)
        point_x, point_y, info_lines = self.current_demo().calculate_demo_point(
            center_x, center_y, radians, self.angle_degrees
        )

        outer_ring = QRadialGradient(center_x, center_y, 180)
        outer_ring.setColorAt(0.0, QColor("#2b3944"))
        outer_ring.setColorAt(0.7, QColor("#182028"))
        outer_ring.setColorAt(1.0, QColor("#0d1217"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(outer_ring)
        painter.drawEllipse(center_x - 180, center_y - 180, 360, 360)

        inner_screen = QRadialGradient(center_x - 40, center_y - 50, 180)
        inner_screen.setColorAt(0.0, QColor("#2b5772"))
        inner_screen.setColorAt(0.45, QColor("#17364a"))
        inner_screen.setColorAt(0.451, QColor("#6c4f22"))
        inner_screen.setColorAt(1.0, QColor("#3e2f15"))
        painter.setBrush(inner_screen)
        painter.drawEllipse(center_x - 152, center_y - 152, 304, 304)

        axis_pen = QPen(QColor("#dce6ee"), 2)
        grid_pen = QPen(QColor(255, 255, 255, 35), 1)
        vector_pen = QPen(colors["accent"], 4)
        helper_pen = QPen(colors["warning"], 2, Qt.PenStyle.DashLine)

        for offset in range(-140, 141, 35):
            painter.setPen(grid_pen)
            painter.drawLine(center_x - 150, center_y + offset, center_x + 150, center_y + offset)
            painter.drawLine(center_x + offset, center_y - 150, center_x + offset, center_y + 150)

        painter.setPen(axis_pen)
        painter.drawLine(center_x - 160, center_y, center_x + 160, center_y)
        painter.drawLine(center_x, center_y - 160, center_x, center_y + 160)

        self.current_demo().draw_reference_shape(painter, center_x, center_y)

        painter.setPen(helper_pen)
        painter.drawLine(center_x, center_y, int(point_x), center_y)
        painter.drawLine(int(point_x), center_y, int(point_x), int(point_y))

        painter.setPen(vector_pen)
        painter.drawLine(center_x, center_y, int(point_x), int(point_y))

        painter.setBrush(colors["accent"])
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(int(point_x) - 6, int(point_y) - 6, 12, 12)

        painter.setPen(QColor("#edf4fa"))
        painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        painter.drawText(panel_x + 20, panel_y + 28, "PRIMARY ATTITUDE / TRAJECTORY")
        painter.setFont(QFont("Consolas", 11))
        for index, line in enumerate(info_lines):
            painter.drawText(panel_x + 20, panel_y + 54 + index * 24, line)

        painter.setPen(QColor("#edf4fa"))
        painter.drawText(center_x + 148, center_y - 8, "X")
        painter.drawText(center_x + 8, center_y - 148, "Y")

        painter.setPen(QPen(QColor("#9ca8b3"), 2))
        for x, y in (
            (panel_x + 26, panel_y + 26),
            (panel_x + panel_w - 26, panel_y + 26),
            (panel_x + 26, panel_y + panel_h - 26),
            (panel_x + panel_w - 26, panel_y + panel_h - 26),
        ):
            painter.setBrush(QColor("#65717b"))
            painter.drawEllipse(x - 7, y - 7, 14, 14)
            painter.drawLine(x - 3, y, x + 3, y)

    def draw_formula_demo(self, painter: QPainter) -> None:
        panel_x = 500
        panel_y = 100
        panel_w = 450
        panel_h = 420
        colors = self.theme_colors()

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#11171d"))
        painter.drawRoundedRect(panel_x, panel_y, panel_w, panel_h, 24, 24)
        painter.setPen(QPen(QColor("#6f7e8b"), 3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRoundedRect(panel_x + 6, panel_y + 6, panel_w - 12, panel_h - 12, 20, 20)

        graph_left = panel_x + 24
        graph_top = panel_y + 70
        graph_width = 390
        graph_height = 260
        mid_y = graph_top + graph_height // 2

        screen_gradient = QLinearGradient(graph_left, graph_top, graph_left, graph_top + graph_height)
        screen_gradient.setColorAt(0.0, QColor("#07141c"))
        screen_gradient.setColorAt(1.0, QColor("#0f242e"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(screen_gradient)
        painter.drawRoundedRect(graph_left - 8, graph_top - 8, graph_width + 16, graph_height + 16, 12, 12)

        painter.setPen(QPen(QColor(120, 255, 210, 40), 1))
        for row in range(0, graph_height + 1, 32):
            painter.drawLine(graph_left, graph_top + row, graph_left + graph_width, graph_top + row)
        for col in range(0, graph_width + 1, 48):
            painter.drawLine(graph_left + col, graph_top, graph_left + col, graph_top + graph_height)

        painter.setPen(QPen(QColor("#84f7d3"), 2))
        painter.drawLine(graph_left, mid_y, graph_left + graph_width, mid_y)
        painter.drawLine(graph_left, graph_top, graph_left, graph_top + graph_height)

        wave_pen = QPen(colors["accent"], 3)
        painter.setPen(wave_pen)

        previous_x = graph_left
        previous_y = mid_y
        amplitude = 90
        current_radian = math.radians(self.angle_degrees)

        for pixel_x in range(graph_width + 1):
            ratio = pixel_x / graph_width
            x_radian = ratio * math.tau
            y_value = self.current_demo().formula_value_for_graph(x_radian)
            draw_x = graph_left + pixel_x
            draw_y = mid_y - amplitude * y_value

            if pixel_x > 0:
                painter.drawLine(int(previous_x), int(previous_y), int(draw_x), int(draw_y))

            previous_x = draw_x
            previous_y = draw_y

        highlight_x = graph_left + (current_radian / math.tau) * graph_width
        current_value = self.current_demo().formula_value_for_graph(current_radian)
        highlight_y = mid_y - amplitude * current_value

        painter.setPen(QPen(colors["warning"], 2, Qt.PenStyle.DashLine))
        painter.drawLine(int(highlight_x), mid_y, int(highlight_x), int(highlight_y))

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(colors["warning"])
        painter.drawEllipse(int(highlight_x) - 6, int(highlight_y) - 6, 12, 12)

        painter.setPen(QColor("#edf4fa"))
        painter.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        painter.drawText(panel_x + 20, panel_y + 28, "NAV / RESPONSE MONITOR")
        painter.setFont(QFont("Consolas", 11))
        formula_title, formula_text = self.current_demo().formula_descriptions()
        painter.drawText(panel_x + 20, panel_y + 56, formula_text)
        painter.drawText(panel_x + 20, panel_y + 360, f"current x = {current_radian:6.3f} rad")
        painter.drawText(panel_x + 20, panel_y + 386, f"current value = {current_value:6.3f}")
        painter.setPen(colors["accent"])
        painter.drawText(panel_x + 20, panel_y + 412, f"display = {formula_title.upper()}")

    def sizeHint(self):
        return self.minimumSize()


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Aircraft Instrument Dashboard")
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)

        self.canvas = GraphicsCanvas()
        self.info_label = QLabel()
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setStyleSheet(
            "font-family: Consolas; font-size: 14px; font-weight: 600; "
            "color: #e9f1f7; background-color: #11181f; border: 2px solid #55616d; "
            "border-radius: 10px; padding: 10px;"
        )

        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setRange(0, 360)
        self.slider.setValue(30)
        self.slider.valueChanged.connect(self.on_slider_changed)
        self.slider.setStyleSheet(
            "QSlider::groove:horizontal {"
            "height: 10px;"
            "background: #17232d;"
            "border: 1px solid #4d5a67;"
            "border-radius: 5px;"
            "}"
            "QSlider::sub-page:horizontal {"
            "background: #3db7e4;"
            "border-radius: 5px;"
            "}"
            "QSlider::handle:horizontal {"
            "background: #ffd166;"
            "width: 18px;"
            "margin: -6px 0;"
            "border-radius: 9px;"
            "border: 1px solid #6b5311;"
            "}"
        )

        self.auto_timer = QTimer(self)
        self.auto_timer.timeout.connect(self.animate)
        self.auto_timer.start(40)

        layout = QVBoxLayout()
        layout.addWidget(self.canvas)
        layout.addWidget(self.info_label)
        layout.addWidget(self.slider)

        container = QWidget()
        container.setLayout(layout)
        container.setStyleSheet("background-color: #202830;")
        self.setCentralWidget(container)

        self.build_menu()
        self.on_slider_changed(self.slider.value())

    def build_menu(self) -> None:
        mode_menu = self.menuBar().addMenu("Modes")

        circle_action = mode_menu.addAction("Circle")
        circle_action.triggered.connect(lambda: self.set_mode(CIRCLE_MODE))

        ellipse_action = mode_menu.addAction("Ellipse")
        ellipse_action.triggered.connect(lambda: self.set_mode(ELLIPSE_MODE))

        skew_ellipse_action = mode_menu.addAction("Skew Ellipse")
        skew_ellipse_action.triggered.connect(lambda: self.set_mode(SKEW_ELLIPSE_MODE))

    def set_mode(self, mode: str) -> None:
        self.canvas.set_mode(mode)
        self.on_slider_changed(self.slider.value())

    def on_slider_changed(self, value: int) -> None:
        self.canvas.set_angle(float(value))
        self.info_label.setText(self.canvas.current_demo().status_text(value))

    def animate(self) -> None:
        next_value = (self.slider.value() + 1) % 361
        self.slider.blockSignals(True)
        self.slider.setValue(next_value)
        self.slider.blockSignals(False)
        self.on_slider_changed(next_value)


def main() -> None:
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
