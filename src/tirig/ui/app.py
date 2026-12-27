"""Start the desktop program."""
import ctypes
import sys

from PySide6.QtCore import QLocale, QSettings
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from ..i18n.translator import LANGUAGES, Translator
from ..outlines import LOGO
from . import theme
from .main_window import MainWindow


def first_language(settings):
    """The remembered language, or Turkish on a Turkish system, else English."""
    saved = settings.value("language")
    if saved in LANGUAGES:
        return saved
    turkish = QLocale.system().language() == QLocale.Language.Turkish
    return "tr" if turkish else "en"


def main():
    if sys.platform == "win32":  # otherwise the taskbar shows Python's own icon
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("tirig")
    app = QApplication(sys.argv)
    app.setWindowIcon(QIcon(str(LOGO.joinpath("tirig.ico"))))
    theme.apply(app)
    settings = QSettings(QSettings.Format.IniFormat, QSettings.Scope.UserScope,
                         "tirig", "settings")
    window = MainWindow(Translator(first_language(settings)),
                        on_language=lambda code: settings.setValue("language", code))
    window.show()
    return app.exec()
