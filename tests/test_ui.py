"""Acceptance criteria 1-4 and 7 of docs/ARAYUZ.md section 8."""
import json
import time
from importlib.resources import files

import pytest

pytest.importorskip("PySide6")

from tirig import ui  # noqa: E402, F401  (loads Qt safely)
from PySide6.QtCore import QEvent, QPointF, QSettings, Qt  # noqa: E402
from PySide6.QtGui import QMouseEvent  # noqa: E402
from PySide6.QtWidgets import (QAbstractButton, QApplication, QComboBox, QLabel, QStyle,  # noqa: E402
                               QStyleOptionComboBox, QWidget)

from tirig.core.parameters import SEGMENTS  # noqa: E402
from tirig.i18n.translator import Translator  # noqa: E402
from tirig.ui import theme  # noqa: E402
from tirig.ui.app import first_language  # noqa: E402
from tirig.ui.main_window import MainWindow  # noqa: E402
from tirig.ui.widgets.body_view import load_figure  # noqa: E402
from tirig.ui.windows.about import AboutWindow  # noqa: E402
from tirig.ui.windows.coefficients import CoefficientsWindow  # noqa: E402
from tirig.ui.windows.compare import CompareWindow  # noqa: E402


@pytest.fixture(scope="session")
def app():
    app = QApplication.instance() or QApplication([])
    theme.apply(app)
    return app


@pytest.fixture
def window(app):
    w = MainWindow(Translator("tr"))
    w.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    w.resize(1280, 720)
    w.show()
    app.processEvents()
    yield w
    w.close()


def calculate(window):
    window.calculate()
    wait(window)


def wait(window, limit=20):
    end = time.monotonic() + limit
    while window.worker is not None and time.monotonic() < end:
        QApplication.processEvents()
        time.sleep(0.002)
    assert window.worker is None


def type_into(edit, text):
    edit.setText(text)
    edit.textEdited.emit(text)


def leaves(language):
    def walk(tree):
        for value in tree.values():
            if isinstance(value, dict):
                yield from walk(value)
            else:
                yield value
    raw = files("tirig").joinpath("i18n", f"{language}.json").read_text(encoding="utf-8")
    return set(walk(json.loads(raw)))


def texts(root):
    for w in [root, *root.findChildren(QWidget)]:
        yield w.windowTitle()
        yield w.toolTip()
        yield w.accessibleName()
        if isinstance(w, (QLabel, QAbstractButton)):
            yield w.text()
        if isinstance(w, QComboBox):
            yield from (w.itemText(i) for i in range(w.count()))


def test_1_defaults_calculate_and_fill_the_screen(window):
    type_into(window.inputs.phases.rows[0][0][0], "120")
    started = time.monotonic()
    calculate(window)
    assert time.monotonic() - started < 5
    assert set(window.body.values) == set(SEGMENTS)
    assert all("°C" in text for text in window.results.layers.texts())
    assert window.chart.lines[0].getData()[0][-1] == 120


@pytest.mark.parametrize("group, figure, defaults", [
    ("male", "male", ["25", "172", "74,4", "15"]),
    ("female", "female", ["25", "163", "60", "25"]),
    ("child", "child", ["10", "138", "32", "15"]),
])
def test_2_group_changes_figure_and_defaults(window, group, figure, defaults):
    window.inputs.group.choose(group)
    assert window.body.figure == figure
    assert [f.edit.text() for f in window.inputs.fields.values()] == defaults


def test_2_typed_values_survive_a_group_change(window):
    type_into(window.inputs.fields["weight"].edit, "55,5")
    window.inputs.group.choose("female")
    assert window.inputs.fields["weight"].edit.text() == "55,5"
    assert window.inputs.fields["height"].edit.text() == "163"


def test_3_switching_language_leaves_no_turkish_text_and_keeps_the_result(window):
    window.inputs.group.choose("child")
    window.inputs.child_sex.choose("girl")
    calculate(window)
    window.runs.append(window.run)
    others = [CompareWindow(window.t, window.runs), CoefficientsWindow(window.t), AboutWindow(window.t)]
    run, time_, values = window.run, window.timeline.time, dict(window.body.values)
    type_into(window.inputs.fields["age"].edit, "4")  # leave an error on screen too
    window.language.choose("en")
    for other in others:
        other.retranslate()
    turkish = leaves("tr") - leaves("en")
    for root in (window, *others):
        for text in texts(root):
            assert not turkish & {text, *text.split("\n")}, text
            assert not set("ğışİĞŞ") & set(text), text
    assert window.run is run and window.timeline.time == time_ and window.body.values == values
    assert window.inputs.fields["height"].edit.text() == "138"
    assert "." in window.results.layers.texts()[0]
    menus = [a.text() for a in window.actions_.values()]
    assert not turkish & set(menus)


def test_4_time_moves_figure_numbers_and_chart_together(window):
    type_into(window.inputs.phases.rows[0][0][1], "45")
    calculate(window)
    for minute in (10, 40):
        window.timeline.set_time(minute * 60)
        state = window.run.result.at(minute * 60)
        assert window.body.values["trunk"] == pytest.approx(state.tissue[1, 3])
        assert window.results.layers.texts()[3] == window.t.number(state.tissue[1, 3]) + " °C"
        assert window.chart.cursor.value() == minute
    window.chart.time_picked.emit(20 * 60)
    assert window.timeline.time == 20 * 60


def test_empty_chart_shows_no_numbers(window):
    axes = window.chart._axes.values()
    assert not any(axis.style["showValues"] for axis in axes)
    calculate(window)
    assert all(axis.style["showValues"] for axis in axes)


def test_clicking_a_region_selects_it_everywhere(window):
    calculate(window)
    for segment in SEGMENTS:
        position = window.body.centre_of(segment)
        event = QMouseEvent(QEvent.Type.MouseButtonPress, QPointF(position), QPointF(position),
                            Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton,
                            Qt.KeyboardModifier.NoModifier)
        window.body.mousePressEvent(event)
        assert window.segment == window.results.segment.currentData() == window.chart.segment == segment


def test_edited_inputs_keep_the_old_result_and_say_so(window):
    calculate(window)
    values = dict(window.body.values)
    type_into(window.inputs.phases.rows[0][0][1], "35")
    assert window.inputs.stale.isVisible() and window.body.values == values
    type_into(window.inputs.phases.rows[0][0][1], "29")
    assert not window.inputs.stale.isVisible()


def test_a_calculation_can_be_cancelled(window):
    type_into(window.inputs.phases.rows[0][0][0], "600")
    window.calculate()
    window.cancel()
    wait(window)
    assert window.run is None
    assert window.status.state.text() == "Hesap iptal edildi"


@pytest.mark.parametrize("group, age, message", [
    ("child", "5", "6 yaşından küçükler için model yok. Hesap yapılamaz."),
    ("child", "18", "18 yaş ve üzeri için Erkek veya Kadın seçin"),
    ("male", "12", "18 yaşından küçükler için Çocuk grubunu seçin"),
    ("male", "x", "Sayı girin"),
])
def test_age_errors_are_explained_next_to_the_field(window, group, age, message):
    window.inputs.group.choose(group)
    type_into(window.inputs.fields["age"].edit, age)
    assert window.inputs.fields["age"].message.text() == message
    window.calculate()
    assert window.worker is None and window.run is None


def test_warning_stays_until_the_result_is_replaced(window):
    type_into(window.inputs.phases.rows[0][0][1], "8")
    calculate(window)
    type_into(window.inputs.phases.rows[0][0][1], "25")
    assert "sınanan aralığın dışında" in window.status.warnings.text()
    calculate(window)
    assert not window.status.warnings.isVisible()


@pytest.mark.parametrize("language, text", [
    ("tr", "Sonuç fizyolojik sınırların dışında"), ("en", "The result is outside physiological limits")])
def test_impossible_result_is_reported_in_the_status_bar(window, language, text):
    window.language.choose(language)
    row = window.inputs.phases.rows[0][0]
    type_into(row[1], "50")
    type_into(row[3], "100")
    calculate(window)
    assert window.status.warnings.isVisible()
    assert text in window.status.warnings.text()
    assert window.run.result.tissue[-1, 1, 0] > 42


def test_scale_is_fixed_while_time_runs_and_can_be_changed(window):
    calculate(window)
    window.timeline.set_time(600)
    assert (window.body.low, window.body.high) == (20, 40)
    window.scale.bottom.setText("30,5")
    window.scale.bottom.editingFinished.emit()
    assert (window.body.low, window.body.high) == (30.5, 40)
    window.scale.bottom.setText("50")  # above the upper limit: refused
    window.scale.bottom.editingFinished.emit()
    assert window.body.low == 30.5


def test_comparison_uses_one_scale(window):
    calculate(window)
    window.inputs.group.choose("child")
    calculate(window)
    compare = CompareWindow(window.t, window.runs)
    left, right = compare.bodies
    assert (left.figure, right.figure) == ("male", "child")
    assert (left.low, left.high) == (right.low, right.high)


def test_coefficient_search_handles_turkish_letters(window):
    table = CoefficientsWindow(window.t)
    units = {table.model.data(table.model.index(r, 2)) for r in range(table.model.rowCount())}
    assert not any("day" in u or "year" in u for u in units)
    table.search.setText("ISI KAPASİTESİ ayak")
    assert table.proxy.rowCount() == 4
    table.search.setText("varsayım")  # three assumed values, six shares, two limits with an assumed scaling
    assert table.proxy.rowCount() == 11


@pytest.mark.parametrize("language", ["tr", "en"])
@pytest.mark.parametrize("size", [(1280, 720), (1920, 1080)])
def test_7_nothing_overflows(window, language, size):
    window.resize(*size)
    window.language.choose(language)
    window.inputs.group.choose("child")
    window.inputs.child_sex.choose("girl")
    type_into(window.inputs.phases.rows[0][0][1], "8")
    window.bar.choose("difference")
    calculate(window)
    QApplication.processEvents()
    others = [CompareWindow(window.t, window.runs * 2), AboutWindow(window.t)]
    for other in others:
        other.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        other.show()
    QApplication.processEvents()
    for root in (window, *others):
        for w in root.findChildren(QWidget):
            if not w.isVisible() or not w.width():
                continue
            if isinstance(w, QLabel) and w.wordWrap():
                assert w.height() >= w.heightForWidth(w.width()), w.text()
            elif isinstance(w, (QLabel, QAbstractButton)):
                assert w.width() >= w.sizeHint().width(), w.text()
    for combo in (window.inputs.clothing, window.inputs.activity, window.results.segment):
        option = QStyleOptionComboBox()
        combo.initStyleOption(option)
        room = combo.style().subControlRect(QStyle.ComplexControl.CC_ComboBox, option,
                                            QStyle.SubControl.SC_ComboBoxEditField, combo).width()
        for i in range(combo.count()):
            assert combo.fontMetrics().horizontalAdvance(combo.itemText(i)) <= room, combo.itemText(i)


def test_every_figure_has_every_region():
    for name in ("male", "female", "child"):
        assert set(load_figure(name)) == set(SEGMENTS)
    male, child = load_figure("male"), load_figure("child")

    def head_share(figure):
        top, bottom = figure["head"].boundingRect(), figure["feet"].boundingRect()
        return top.height() / (bottom.bottom() - top.top())

    assert head_share(child) > head_share(male)


def test_language_is_remembered(tmp_path):
    settings = QSettings(str(tmp_path / "s.ini"), QSettings.Format.IniFormat)
    assert first_language(settings) in ("tr", "en")
    for code in ("en", "tr"):
        settings.setValue("language", code)
        assert first_language(settings) == code


# --- files (criteria 5 and 6) ------------------------------------------------

def export_window(window):
    from tirig.run import View
    from tirig.ui.windows.export import ExportWindow
    dialog = ExportWindow(window.t, window.run, View(), 1200.0, "legs", window)
    dialog.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    dialog.show()
    return dialog


def finish(dialog, limit=60):
    end = time.monotonic() + limit
    while dialog.task is not None and time.monotonic() < end:
        QApplication.processEvents()
        time.sleep(0.002)
    assert dialog.task is None


def test_6_saved_study_opens_with_the_same_result(window, app, tmp_path):
    inputs = window.inputs
    inputs.group.choose("child")
    inputs.child_sex.choose("girl")
    type_into(inputs.fields["weight"].edit, "33,7")
    inputs.clothing.setCurrentIndex(3)
    inputs.phases.add.click()
    type_into(inputs.phases.rows[1][0][1], "38,5")
    type_into(inputs.phases.rows[1][0][2], "50")
    inputs.activity_type.choose("exercise")
    inputs.activity.setCurrentIndex(2)
    type_into(inputs.manual.edit, "91,5")
    calculate(window)
    window.save_study(str(tmp_path / "s.json"))
    assert "s.json" in window.status.state.text()

    other = MainWindow(Translator("en"))
    other.load_study(str(tmp_path / "s.json"))
    wait(other)
    assert other.run.scenario == window.run.scenario
    assert (other.run.result.tissue == window.run.result.tissue).all()
    assert other.inputs.fields["weight"].edit.text() == "33.7"
    other.close()


def test_a_new_study_is_at_rest_and_says_what_it_assumes(window):
    assert window.inputs.scenario().activity_type == "rest"
    calculate(window)
    name = window.t("coefficient.rest_distribution")
    assert name in window.results.confidence.text()
    window.inputs.activity_type.choose("exercise")
    assert window.inputs.stale.isVisible()
    calculate(window)
    assert window.run.scenario.activity_type == "exercise"
    assert name not in window.results.confidence.text()


def test_an_old_study_opens_as_exercise(window, tmp_path):
    path = tmp_path / "old.json"
    calculate(window)
    window.save_study(str(path))
    data = json.loads(path.read_text(encoding="utf-8"))
    del data["inputs"]["activity_type"]
    path.write_text(json.dumps(data), encoding="utf-8")
    window.load_study(str(path))
    wait(window)
    assert window.inputs.activity_type.value == window.run.scenario.activity_type == "exercise"


def test_a_damaged_study_leaves_everything_as_it_was(window, tmp_path):
    calculate(window)
    run, scenario = window.run, window.inputs.scenario()
    (tmp_path / "bad.json").write_text("{", encoding="utf-8")
    window.load_study(str(tmp_path / "bad.json"))
    assert window.run is run and window.inputs.scenario() == scenario
    assert window.status.state.text() == window.t("error.open")


@pytest.mark.parametrize("kind, extension", [
    ("body", "png"), ("sequence", "png"), ("animation", "gif"), ("chart", "png"), ("data", "csv")])
def test_5_every_output_is_written_from_the_window(window, tmp_path, kind, extension):
    calculate(window)
    dialog = export_window(window)
    dialog.kind.setCurrentIndex(dialog.kind.findData(kind))
    type_into(dialog.speed, "30")
    dialog.write(str(tmp_path / "result"))  # the extension is added
    finish(dialog)
    assert (tmp_path / f"result.{extension}").stat().st_size > 1000
    assert dialog.message.text() == f"Kaydedildi: result.{extension}"
    dialog.close()


def test_export_needs_a_result(window):
    assert not window.actions_["export"].isEnabled()
    calculate(window)
    assert window.actions_["export"].isEnabled()


def test_a_file_that_cannot_be_written_is_reported(window, tmp_path):
    calculate(window)
    dialog = export_window(window)
    dialog.write(str(tmp_path / "missing" / "x.png"))
    finish(dialog)
    assert dialog.message.text() == window.t("error.save")
    dialog.close()


def test_bad_export_options_are_explained(window):
    calculate(window)
    dialog = export_window(window)
    dialog.kind.setCurrentIndex(dialog.kind.findData("animation"))
    for start, end, speed, key in (("0", "61", "6", "error.range"), ("30", "10", "6", "export.order"),
                                   ("0", "60", "0,5", "export.too_long"), ("0", "60", "x", "error.number")):
        for edit, text in zip((dialog.start, dialog.end, dialog.speed), (start, end, speed)):
            type_into(edit, text)
        assert not dialog.save.isEnabled(), key
        assert dialog.message.text() == window.t(key, low=0, high="60", limit=60)
    type_into(dialog.speed, "6")
    assert dialog.save.isEnabled() and dialog.message.text() == ""
    dialog.close()


@pytest.mark.parametrize("language", ["tr", "en"])
def test_export_window_nothing_overflows(window, language):
    window.language.choose(language)
    calculate(window)
    dialog = export_window(window)
    for i in range(dialog.kind.count()):
        dialog.kind.setCurrentIndex(i)
        dialog.count.choose("6")
        QApplication.processEvents()
        for w in dialog.findChildren(QWidget):
            if w.isVisible() and isinstance(w, (QLabel, QAbstractButton)):
                if isinstance(w, QLabel) and w.wordWrap():
                    assert w.height() >= w.heightForWidth(w.width()), w.text()
                else:
                    assert w.width() >= w.sizeHint().width(), w.text()
            assert not w.isVisible() or w.mapTo(dialog, w.rect().topRight()).x() < dialog.width()
    dialog.close()


def test_name_and_logo_are_on_screen(window):
    from PySide6.QtGui import QIcon

    from tirig.outlines import LOGO, load_mark
    from tirig.ui.widgets.basics import Logo
    assert window.windowTitle().startswith("TIRIG")
    assert window.findChildren(Logo) and AboutWindow(window.t).findChildren(Logo)
    assert not QIcon(str(LOGO.joinpath("tirig.ico"))).pixmap(32, 32).isNull()
    points, *_ = load_mark()
    assert len(points) == 13
