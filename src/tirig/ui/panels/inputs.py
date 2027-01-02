"""Left panel: person, clothing, environment, activity and the Calculate button."""
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QComboBox, QGridLayout, QHBoxLayout, QScrollArea, QToolButton,
                               QVBoxLayout, QWidget)

from ...core.body import Person, Sex
from ...core.parameters import ACTIVITY_TYPES, ENSEMBLES
from ...core.scenario import ADULT_AGE, Scenario, Surroundings
from .. import theme
from ..widgets.basics import Field, NumberEdit, Segmented, button, label, line

# Group: age, height, weight, fat (docs/ARAYUZ.md section 2)
DEFAULTS = {
    "male": (25, 172, 74.4, 15),
    "female": (25, 163, 60, 25),
    "child": (10, 138, 32, 15),
}
PERSON_LIMITS = {"age": (6, 90), "height": (100, 210), "weight": (15, 150), "fat": (5, 50)}
PHASE_FIELDS = ("minutes", "air", "radiant", "humidity", "velocity")
PHASE_LIMITS = {"minutes": (1, 600), "air": (-10, 60), "radiant": (-10, 90),
                "humidity": (0, 100), "velocity": (0, 5)}
FIRST_PHASE = (60, 29, None, 40, 0.1)
ACTIVITIES = {"sitting": 58.0, "standing": 70.0, "manual": None}
ACTIVITY_LIMITS = (40, 600)  # W/m²


class PhaseTable(QWidget):
    edited = Signal()

    def __init__(self, t):
        super().__init__()
        self._t, self.rows, self._errors = t, [], []
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(theme.STEP)
        self._grid = QGridLayout()
        self._grid.setSpacing(theme.STEP)
        self._heads = []
        for i in range(len(PHASE_FIELDS)):
            head = label("muted", "small")
            head.setAlignment(Qt.AlignmentFlag.AlignRight)
            self._grid.addWidget(head, 0, i)
            self._grid.setColumnStretch(i, 1)
            self._heads.append(head)
        column.addLayout(self._grid)
        self.message = label("error", "small", wrap=True)
        self.message.hide()
        self.hint = label("muted", "small", wrap=True)
        self.add = button("link")
        self.add.clicked.connect(self._add_copy)
        column.addWidget(self.message)
        column.addWidget(self.hint)
        column.addWidget(self.add, 0, Qt.AlignmentFlag.AlignLeft)
        self.add_row(FIRST_PHASE)
        self.retranslate()

    def add_row(self, values):
        edits = [NumberEdit(self._t, v) for v in values]
        remove = QToolButton()
        remove.setText("×")
        remove.setAutoRaise(True)
        remove.setFixedWidth(max(26, remove.sizeHint().width()))
        row = (edits, remove)
        remove.clicked.connect(lambda: self._remove(row))
        for edit in edits:
            edit.setMinimumWidth(0)
            edit.textEdited.connect(self.edited)
        self.rows.append(row)
        self._place()

    def _add_copy(self):
        def copy(edit):
            try:
                return edit.value()
            except ValueError:
                return None

        self.add_row([copy(e) for e in self.rows[-1][0]])
        self.retranslate()
        self.edited.emit()

    def load(self, surroundings):
        for row in list(self.rows):
            self._drop(row)
        for s in surroundings:
            self.add_row([getattr(s, name) for name in PHASE_FIELDS])
        self.retranslate()

    def _drop(self, row):
        self.rows.remove(row)
        for widget in (*row[0], row[1]):
            self._grid.removeWidget(widget)
            widget.hide()
            widget.deleteLater()

    def _remove(self, row):
        self._drop(row)
        self._place()
        self.edited.emit()

    def _place(self):
        for r, (edits, remove) in enumerate(self.rows, start=1):
            for c, edit in enumerate(edits):
                self._grid.addWidget(edit, r, c)
            self._grid.addWidget(remove, r, len(edits))
            remove.setEnabled(len(self.rows) > 1)

    def read(self):
        """All rows as Surroundings, or None with the reasons shown."""
        self._errors, result = [], []
        for number, (edits, _) in enumerate(self.rows, start=1):
            values = {}
            for name, edit in zip(PHASE_FIELDS, edits):
                low, high = PHASE_LIMITS[name]
                error = None
                try:
                    value = edit.value()
                    if value is None and name != "radiant":
                        raise ValueError
                    if value is not None and not low <= value <= high:
                        error = ("error.range", dict(low=low, high=high))
                    values[name] = value
                except ValueError:
                    error = ("error.number", {})
                edit.mark(error is not None)
                if error:
                    self._errors.append((number, name, *error))
            if len(values) == len(PHASE_FIELDS):
                result.append(Surroundings(**values))
        self._show_errors()
        return None if self._errors else tuple(result)

    def _show_errors(self):
        self.message.setVisible(bool(self._errors))
        self.message.setText("\n".join(
            self._t("error.phase", row=row, field=self._t(f"environment.field.{name}"),
                    message=self._t(key, **values))
            for row, name, key, values in self._errors[:3]))

    def retranslate(self):
        for head, name in zip(self._heads, PHASE_FIELDS):
            head.setText(self._t(f"environment.{name}"))
        self.hint.setText(self._t("environment.radiant_hint"))
        self.add.setText("+ " + self._t("environment.add"))
        for number, (edits, remove) in enumerate(self.rows, start=1):
            remove.setToolTip(self._t("environment.remove"))
            remove.setAccessibleName(self._t("environment.remove"))
            for name, edit in zip(PHASE_FIELDS, edits):
                edit.retranslate()
                edit.setAccessibleName(f"{number}. {self._t(f'environment.field.{name}')}")
        self._show_errors()


class InputPanel(QWidget):
    edited = Signal()
    calculate = Signal()
    cancel = Signal()

    def __init__(self, t):
        super().__init__()
        self._t, self._titles, self._running = t, [], False
        self.setObjectName("left")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground)
        self.setFixedWidth(theme.SIDE_PANEL)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 1, 0)
        outer.setSpacing(0)
        body = QWidget()
        body.setObjectName("scrolled")
        column = QVBoxLayout(body)
        column.setContentsMargins(16, 12, 16, 12)
        column.setSpacing(2 * theme.STEP)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)

        self._section(column, "person.title")
        self.group = Segmented(t, {g: f"person.{g}" for g in DEFAULTS}, "male")
        self.child_sex = Segmented(t, {"boy": "person.boy", "girl": "person.girl"}, "boy")
        self.child_sex.hide()
        column.addWidget(self.group)
        column.addWidget(self.child_sex)
        grid = QGridLayout()
        grid.setHorizontalSpacing(3 * theme.STEP)
        grid.setVerticalSpacing(2 * theme.STEP)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        self.fields = {}
        for i, (name, limits) in enumerate(PERSON_LIMITS.items()):
            field = Field(t, f"person.{name}", *limits)
            field.edited.connect(self.edited)
            grid.addWidget(field, i // 2, i % 2, Qt.AlignmentFlag.AlignTop)
            self.fields[name] = field
        column.addLayout(grid)
        column.addWidget(line())

        self._section(column, "clothing.title")
        self.clothing = QComboBox()
        self.clothing.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        for code in ENSEMBLES:
            self.clothing.addItem("", code)
        column.addWidget(self.clothing)
        column.addWidget(line())

        self._section(column, "environment.title")
        self.phases = PhaseTable(t)
        column.addWidget(self.phases)
        column.addWidget(line())

        self._section(column, "activity.title")
        self.activity_type = Segmented(t, {a: f"activity.{a}" for a in ACTIVITY_TYPES}, "rest")
        self.activity_hint = label("muted", "small", wrap=True)
        self.activity = QComboBox()
        for code in ACTIVITIES:
            self.activity.addItem("", code)
        self.manual = Field(t, "activity.value", *ACTIVITY_LIMITS)
        self.manual.edit.set_value(ACTIVITIES["sitting"])
        self.manual.hide()
        column.addWidget(self.activity_type)
        column.addWidget(self.activity_hint)
        column.addWidget(self.activity)
        column.addWidget(self.manual)
        column.addStretch(1)

        foot = QVBoxLayout()
        foot.setContentsMargins(16, 8, 16, 12)
        foot.setSpacing(theme.STEP)
        self.stale = label("warning", "small", wrap=True)
        self.stale.hide()
        self.run = button("primary")
        self.run.setFont(theme.font(bold=True))
        foot.addWidget(self.stale)
        foot.addWidget(self.run)
        outer.addWidget(line())
        outer.addLayout(foot)

        self._apply_defaults()
        self.group.changed.connect(self._on_group)
        self.child_sex.changed.connect(lambda _: self.edited.emit())
        self.clothing.currentIndexChanged.connect(lambda _: self.edited.emit())
        self.activity_type.changed.connect(lambda _: self.edited.emit())
        self.activity.currentIndexChanged.connect(self._on_activity)
        self.manual.edited.connect(self.edited)
        self.phases.edited.connect(self.edited)
        self.run.clicked.connect(
            lambda: (self.cancel if self._running else self.calculate).emit())
        self.retranslate()

    def _section(self, column, key):
        title = label(size="subtitle", bold=True)
        column.addWidget(title)
        self._titles.append((title, key))

    def _on_group(self, group):
        self.child_sex.setVisible(group == "child")
        self._apply_defaults()
        self.edited.emit()

    def _apply_defaults(self):
        for field, value in zip(self.fields.values(), DEFAULTS[self.group.value]):
            field.set_default(value)

    def _on_activity(self):
        self.manual.setVisible(self.activity.currentData() == "manual")
        self.edited.emit()

    def set_running(self, running):
        self._running = running
        self.retranslate_button()

    def set_stale(self, stale):
        self.stale.setVisible(stale)

    def scenario(self):
        """The scenario on screen, or None with the reasons next to the fields."""
        group = self.group.value
        values = {name: field.read() for name, field in self.fields.items()}
        age = values["age"]
        if age is None:
            self._explain_young_age()
        elif group == "child" and age >= ADULT_AGE:
            values["age"] = self.fields["age"].show_error("error.child_age")
        elif group != "child" and age < ADULT_AGE:
            values["age"] = self.fields["age"].show_error("error.adult_age")
        phases = self.phases.read()
        activity = ACTIVITIES[self.activity.currentData()]
        if activity is None:
            activity = self.manual.read()
        if None in values.values() or phases is None or activity is None:
            return None
        female = group == "female" or (group == "child" and self.child_sex.value == "girl")
        person = Person(Sex.FEMALE if female else Sex.MALE, **values)
        return Scenario(person, self.clothing.currentData(), phases, activity,
                        self.activity_type.value)

    def load(self, scenario):
        """Put a saved scenario on screen."""
        person, female = scenario.person, scenario.person.sex is Sex.FEMALE
        self.blockSignals(True)
        if person.age < ADULT_AGE:
            self.child_sex.choose("girl" if female else "boy")
            self.group.choose("child")
        else:
            self.group.choose("female" if female else "male")
        for name, field in self.fields.items():
            field.touched = True
            field.edit.set_value(getattr(person, name))
        self.clothing.setCurrentIndex(ENSEMBLES.index(scenario.clothing))
        self.phases.load(scenario.surroundings)
        self.activity_type.choose(scenario.activity_type)
        known = {heat: code for code, heat in ACTIVITIES.items() if heat is not None}
        code = known.get(scenario.activity, "manual")
        self.activity.setCurrentIndex(list(ACTIVITIES).index(code))
        if code == "manual":
            self.manual.edit.set_value(scenario.activity)
        self.blockSignals(False)
        self.edited.emit()

    def _explain_young_age(self):
        try:
            typed = self.fields["age"].edit.value()
        except ValueError:
            return
        if typed is not None and 0 <= typed < PERSON_LIMITS["age"][0]:
            self.fields["age"].show_error("error.too_young")

    def retranslate_button(self):
        self.run.setText(self._t("menu.cancel" if self._running else "menu.calculate"))

    def retranslate(self):
        for title, key in self._titles:
            title.setText(self._t(key))
        for i, code in enumerate(ENSEMBLES):
            self.clothing.setItemText(i, self._t(f"clothing.{code}"))
            self.clothing.setItemData(i, self._t(f"clothing.{code}"), Qt.ItemDataRole.ToolTipRole)
        for i, code in enumerate(ACTIVITIES):
            self.activity.setItemText(i, self._t(f"activity.{code}"))
        self.clothing.setAccessibleName(self._t("clothing.title"))
        self.activity.setAccessibleName(self._t("activity.title"))
        self.activity_hint.setText(self._t("activity.type_hint"))
        self.stale.setText(self._t("status.stale"))
        self.retranslate_button()
        for widget in (self.group, self.child_sex, *self.fields.values(), self.phases,
                       self.activity_type, self.manual):
            widget.retranslate()
