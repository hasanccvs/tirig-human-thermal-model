"""Recreate the example studies and every picture used by the READMEs.

Run from the project root: .venv/Scripts/python tools/readme_media.py tr
(and once more with en). The studies in examples/ are written by both.
"""
import sys
from pathlib import Path

from tirig import export, ui  # noqa: F401  (ui loads Qt safely)
from tirig.core.body import Person, Sex
from tirig.core.results import write_csv
from tirig.core.scenario import Scenario, Surroundings, notices, result_notices, write_study
from tirig.i18n.translator import Translator
from tirig.run import Run, View
from tirig.ui import theme
from tirig.ui.main_window import MainWindow
from tirig.ui.windows.coefficients import CoefficientsWindow
from tirig.ui.windows.compare import CompareWindow

from PySide6.QtCore import Qt  # isort: skip
from PySide6.QtWidgets import QApplication  # isort: skip

ROOT = Path(__file__).resolve().parents[1]
MEDIA, EXAMPLES = ROOT / "docs" / "media", ROOT / "examples"
MAN, BOY = Person(Sex.MALE, 25, 172, 74.4, 15), Person(Sex.MALE, 10, 138, 32, 15)
NEUTRAL = Surroundings(60, 29, 40, 0.1)
STUDIES = {
    "cold_room": Scenario(MAN, "nude", (NEUTRAL, Surroundings(60, 17, 40, 0.3)), 58.0),
    "hot_room_man": Scenario(MAN, "nude", (NEUTRAL, Surroundings(60, 40, 40, 0.1)), 58.0),
    "hot_room_boy": Scenario(BOY, "nude", (NEUTRAL, Surroundings(60, 40, 40, 0.1)), 58.0),
    "cool_room_nude": Scenario(MAN, "nude", (Surroundings(120, 20, 40, 0.1),), 58.0),
    "cool_room_suit": Scenario(MAN, "G", (Surroundings(120, 20, 40, 0.1),), 58.0),
    "cold_to_hot": Scenario(MAN, "nude", (NEUTRAL, Surroundings(60, 17, 40, 0.3),
                                          Surroundings(60, 42, 40, 0.1)), 58.0),
}


def main(language):
    app = QApplication([])
    theme.apply(app)
    t, runs = Translator(language), {}
    for number, (name, scenario) in enumerate(STUDIES.items(), start=1):
        write_study(EXAMPLES / f"{name}.json", scenario)
        result = scenario.run()
        runs[name] = Run(number, scenario, result, (*result_notices(result), *notices(scenario)))
        end = result.at(result.time[-1])
        print(f"{name}: trunk core {end.tissue[1, 0]:.2f}, mean skin {end.mean_skin:.2f}, "
              f"hands {end.tissue[3, 3]:.1f}, feet {end.tissue[5, 3]:.1f}, "
              f"rise {end.tissue[1, 0] - result.tissue[0, 1, 0]:+.2f}, {runs[name].notices}")
    write_csv(EXAMPLES / "cold_room.csv", runs["cold_room"].result)
    export.sequence(MEDIA / f"cold_room_{language}.png", runs["cold_room"],
                    [i * 1440 for i in range(6)], View(), t)
    export.animation(MEDIA / f"animation_{language}.gif", runs["cold_to_hot"], View(), t, 0, 10800, 18)

    def picture(widget, name):
        widget.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        widget.show()
        for _ in range(20):
            app.processEvents()
        widget.grab().save(str(MEDIA / f"{name}_{language}.png"))

    for name, pair in (("child_and_adult", ("hot_room_man", "hot_room_boy")),
                       ("clothing", ("cool_room_nude", "cool_room_suit"))):
        window = CompareWindow(t, [runs[p] for p in pair])
        window.resize(1080, 640)
        picture(window, name)
    table = CoefficientsWindow(t)
    table.search.setText({"tr": "çocuk", "en": "child"}[language])
    table.resize(1040, 380)
    picture(table, "coefficients")
    window = MainWindow(t)
    window.resize(1280, 720)
    window.inputs.load(STUDIES["cold_to_hot"])
    window.calculate()
    while window.worker is not None:
        app.processEvents()
    window.timeline.set_time(95 * 60)
    picture(window, "main")


if __name__ == "__main__":
    main(sys.argv[1])
