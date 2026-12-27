"""About: version, medical warning, known limits, citation, license."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QVBoxLayout

from ... import __version__
from .. import theme
from ..widgets.basics import Logo, button, label, line


class AboutWindow(QDialog):
    def __init__(self, t, parent=None):
        super().__init__(parent)
        self._t, self._texts = t, []
        self.setFixedWidth(480)
        column = QVBoxLayout(self)
        column.setContentsMargins(24, 20, 24, 16)
        column.setSpacing(2 * theme.STEP)

        def add(key, **style):
            widget = label(wrap=True, **style)
            column.addWidget(widget)
            self._texts.append((widget, key))

        self._logo = Logo("tirig-logo", 64)
        column.addWidget(self._logo)
        column.addSpacing(theme.STEP)
        add("app.subtitle", size="subtitle", bold=True)
        add("about.version", role="muted")
        add("about.purpose")
        for section in ("medical", "limits", "citation", "license"):
            column.addWidget(line())
            add(f"about.{section}_title", bold=True)
            add(f"about.{section}")
        self.close_button = button()
        self.close_button.clicked.connect(self.accept)
        column.addStretch(1)
        column.addWidget(self.close_button, 0, Qt.AlignmentFlag.AlignRight)
        self.retranslate()

    def retranslate(self):
        self.setWindowTitle(self._t("about.title"))
        self._logo.setAccessibleName(self._t("app.title"))
        for widget, key in self._texts:
            values = {"version": __version__} if key == "about.version" else {}
            widget.setText(self._t(key, **values))
        self.close_button.setText(self._t("button.close"))
        # Wrapped text reports its height only for a known width.
        self.setFixedHeight(self.layout().totalHeightForWidth(self.width()))
