"""Background workers."""
import logging
import threading

from PySide6.QtCore import QThread, Signal

from ..core.scenario import notices, result_notices
from ..core.solver import Cancelled

_log = logging.getLogger(__name__)


class Worker(QThread):
    """Runs one scenario away from the window."""

    done = Signal(object, object)  # result, notices
    failed = Signal()
    cancelled = Signal()

    def __init__(self, scenario, parent=None):
        super().__init__(parent)
        self._scenario, self._stop = scenario, threading.Event()

    def cancel(self):
        self._stop.set()

    def run(self):
        try:
            result = self._scenario.run(should_stop=self._stop.is_set)
            self.done.emit(result, (*result_notices(result), *notices(self._scenario)))
        except Cancelled:
            self.cancelled.emit()
        except Exception:
            _log.exception("simulation failed")
            self.failed.emit()


class Task(QThread):
    """Runs one function away from the window."""

    done = Signal()
    failed = Signal()

    def __init__(self, function, parent=None):
        super().__init__(parent)
        self._function = function

    def run(self):
        try:
            self._function()
        except Exception:
            _log.exception("background task failed")
            self.failed.emit()
        else:
            self.done.emit()
