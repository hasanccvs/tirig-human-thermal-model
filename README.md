<picture>
  <source media="(prefers-color-scheme: dark)" srcset="src/tirig/assets/logo/tirig-logo-dark.svg">
  <img src="src/tirig/assets/logo/tirig-logo.svg" alt="TIRIG" height="90">
</picture>

**Human thermal model.** [Türkçe](README.tr.md)

TIRIG answers one question: which part of a person's body reaches which temperature, and when? Choose a man, woman or child, their clothing and the surroundings. The program calculates body temperatures over time and shows them on a body figure and a chart.

The name comes from Old Turkic *tirig*, "alive".

![Main window](docs/screenshots/main_en.png)

> **Not for medical use.** Do not use TIRIG for medical or safety decisions. Results are model estimates for an average person.

## What it does

- 25-node model: 6 body regions, 4 layers each (core, muscle, fat, skin) and central blood, solved over time
- Sweating, skin blood flow and shivering
- Body built from sex, age, height, weight and body fat, for ages 6 to 90
- Nude and five measured clothing ensembles, with separate air and radiant temperatures
- Every coefficient listed with its source and confidence level
- Two runs side by side on one colour scale
- Output as PNG, SVG, GIF, CSV and a study file that can be reopened
- Turkish and English, switched while running

![Skin temperature over time](docs/examples/time_series_en.png)

## Install and run

You need Python 3.11 or newer. The program is developed and tested on Windows. In the project folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[ui]"
.venv\Scripts\python -m tirig
```

The calculation also works without the interface:

```python
from tirig.core.body import Person, Sex
from tirig.core.scenario import Scenario, Surroundings

person = Person(Sex.MALE, age=25, height=172, weight=74.4, fat=15)
room = Surroundings(minutes=60, air=40, humidity=40, velocity=0.1)
result = Scenario(person, "nude", (room,), activity=58).run()
print(result.at(3600).mean_skin)
```

## How well does it match experiments?

| Comparison | Result |
|---|---|
| Adult man, Stolwijk's published tables (exercise, 48 °C, 17 °C) | Trunk core within 0.21 °C, mean skin within 0.45 °C |
| Children and men exercising at 35 °C (Leites 2016) | Core rise 0.55 °C against 0.6 measured in children, 0.67 against 0.7 and 0.33 against 0.3 in men |
| The same experiment, sweat | About half of the measured amount |
| Children and men cooled to 17 °C (Inoue 2006) | Core 36.8 °C against 37.5 measured in children, 36.6 against 37.2 in men. Child's forearm 2.2 °C and thigh 2.7 °C too warm; abdomen 1.5 °C too cold in children and 2.2 °C in men |
| Children and men heated to 40 °C (Inoue 2009) | Used to check the child factors, so it is not independent validation. Core rise 0.35 °C against 0.07 measured in children, 0.30 against 0.08 in men. Mean skin 0.4 °C too low in both |

Known limits:

- Not validated for girls or for ages 12 to 18. The effects of ageing are not included.
- The female model has not been compared with an experiment.
- Clothed results have not been compared with an experiment. Clothing was measured on an adult male manikin.
- The tests cover air temperatures of 17 to 48 °C; outside that range the program shows a warning. Being inside it does not mean the result is validated.
- In long cold exposure the real core cools faster.
- In extreme heat the model can give impossible values, such as a core of 46 °C after an hour at 50 °C and 100% humidity. The program then warns that the result is outside physiological limits, but does not change it.
- At rest, heat above the basal level is distributed as in cycling, which makes the legs too warm.

The equations, coefficients and tests are in [docs/MODEL.md](docs/MODEL.md) (Turkish).

## Tests

```
.venv\Scripts\python -m pip install -e ".[ui,test]"
.venv\Scripts\python -m pytest
```

`validation/` holds the scripts that compare the model with the published measurements.

## Main source

Stolwijk JAJ (1971). *A mathematical model of physiological temperature regulation in man.* NASA CR-1855. The full list is in [docs/MODEL.md](docs/MODEL.md).

## License

[MIT](LICENSE)
