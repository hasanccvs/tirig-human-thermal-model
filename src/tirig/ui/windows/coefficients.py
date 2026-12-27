"""Searchable, read-only table of every coefficient."""
import numpy as np
from PySide6.QtCore import QAbstractTableModel, QSortFilterProxyModel, Qt
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QHBoxLayout, QHeaderView, QLineEdit,
                               QTableView, QVBoxLayout)

from ...core import parameters as p
from .. import theme
from ..widgets.basics import label

# Coefficients with a remark although they are not assumed
NOTED = {"head_target_child", "limit_sweat", "limit_skin_flow"}
# Units that contain words and so need translating
WORDED_UNITS = {"child_share", "basal_metabolism"}
COLUMNS = ("name", "value", "unit", "confidence", "source")


def folded(text):
    """Case-insensitive form that treats the Turkish i letters as one."""
    return text.replace("İ", "i").replace("I", "i").lower().replace("ı", "i")


class _Model(QAbstractTableModel):
    def __init__(self, t):
        super().__init__()
        self._t = t
        self._entries = [(c, index) for c in p.all_coefficients() for index in np.ndindex(c.values.shape)]
        self.refresh()

    def refresh(self):
        t = self._t
        self.beginResetModel()
        self._rows, self._numbers, self._notes = [], [], []
        for c, index in self._entries:
            parts = [t(f"axis.{axis}.{p.AXES[axis][i]}") for axis, i in zip(c.axes, index)]
            value = float(c.values[index])
            self._numbers.append(value)
            self._rows.append((", ".join([t(f"coefficient.{c.key}"), *parts]), t.compact(round(value, 6)),
                               t(f"coefficient_unit.{c.key}") if c.key in WORDED_UNITS else c.unit, t(f"confidence.{c.confidence_of(index).value}"), c.source))
            noted = c.confidence is p.Confidence.ASSUMED or c.key in NOTED
            self._notes.append(t(f"coefficient_note.{c.key}") if noted else None)
        self.endResetModel()

    def rowCount(self, _=None):
        return len(self._entries)

    def columnCount(self, _=None):
        return len(COLUMNS)

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        row, column = index.row(), index.column()
        if role == Qt.ItemDataRole.DisplayRole:
            return self._rows[row][column]
        if role == Qt.ItemDataRole.ToolTipRole:
            return self._notes[row] or self._rows[row][column]
        if role == Qt.ItemDataRole.UserRole:
            return self._numbers[row] if COLUMNS[column] == "value" else folded(self._rows[row][column])
        if role == Qt.ItemDataRole.TextAlignmentRole and COLUMNS[column] == "value":
            return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return None

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return self._t(f"coefficients.{COLUMNS[section]}")
        if role == Qt.ItemDataRole.TextAlignmentRole and COLUMNS[section] == "value":
            return int(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        return None

    def matches(self, row, words):
        text = folded(" ".join((*self._rows[row], self._notes[row] or "")))
        return all(word in text for word in words)


class _Filter(QSortFilterProxyModel):
    words = ()

    def search(self, text):
        self.beginFilterChange()
        self.words = folded(text).split()
        self.endFilterChange()

    def filterAcceptsRow(self, row, _):
        return self.sourceModel().matches(row, self.words)


class CoefficientsWindow(QDialog):
    def __init__(self, t, parent=None):
        super().__init__(parent)
        self._t = t
        self.resize(1040, 620)
        column = QVBoxLayout(self)
        column.setContentsMargins(16, 12, 16, 12)
        column.setSpacing(2 * theme.STEP)
        row = QHBoxLayout()
        self._caption, self.search, self.count = label("muted"), QLineEdit(), label("muted")
        self._caption.setBuddy(self.search)
        row.addWidget(self._caption)
        row.addWidget(self.search, 1)
        row.addWidget(self.count)
        column.addLayout(row)
        self.model, self.proxy = _Model(t), _Filter()
        self.proxy.setSourceModel(self.model)
        self.proxy.setSortRole(Qt.ItemDataRole.UserRole)
        self.table = QTableView()
        self.table.setModel(self.proxy)
        self.table.setSortingEnabled(True)
        self.table.horizontalHeader().setSortIndicator(-1, Qt.SortOrder.AscendingOrder)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.verticalHeader().hide()
        self.table.verticalHeader().setDefaultSectionSize(28)
        head = self.table.horizontalHeader()
        head.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        head.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        head.setStretchLastSection(True)
        for i, width in enumerate((330, 90, 140, 110)):
            self.table.setColumnWidth(i, width)
        column.addWidget(self.table, 1)
        self.search.textChanged.connect(self._on_search)
        self.retranslate()

    def _on_search(self, text):
        self.proxy.search(text)
        self._show_count()

    def _show_count(self):
        self.count.setText(self._t("coefficients.count", shown=self.proxy.rowCount(),
                                   total=self.model.rowCount()))

    def retranslate(self):
        self.setWindowTitle(self._t("coefficients.title"))
        self._caption.setText(self._t("coefficients.search"))
        self.model.refresh()
        self._show_count()
