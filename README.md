<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="src/tirig/assets/logo/tirig-logo-dark.svg">
    <img src="src/tirig/assets/logo/tirig-logo.svg" alt="TIRIG" width="300">
  </picture>
</p>

# TIRIG: Human Body Thermal Model

<p align="center">English · <a href="README.tr.md">Türkçe</a></p>

<p align="center"><a href="https://github.com/hasanccvs/tirig-human-thermal-model/actions/workflows/tests.yml"><img src="https://github.com/hasanccvs/tirig-human-thermal-model/actions/workflows/tests.yml/badge.svg?branch=main" alt="Test status"></a></p>

<h3 align="center">Which part of the body gets how warm, and when, with every coefficient traced to its source.</h3>

<p align="center">TIRIG simulates human thermoregulation in men, women and children: how skin and core temperature, sweating, skin blood flow and shivering respond to the surroundings, clothing and activity. These are quantities that thermal comfort research works with, but TIRIG does not calculate a comfort score such as PMV. It is one desktop app, and everything is calculated on your own computer.</p>

<p align="center"><a href="#what-it-is-for">What it is for</a> · <a href="#examples">Examples</a> · <a href="#what-you-can-do">What you can do</a> · <a href="#model-physics">Model physics</a> · <a href="#checked-in-numbers">Checked, in numbers</a> · <a href="#where-it-can-go">Where it can go</a> · <a href="#run-it">Run it</a> · <a href="#use-it-from-python">Python</a> · <a href="#known-limits">Known limits</a> · <a href="#references">References</a></p>

<p align="center"><img src="docs/media/animation_en.gif" alt="Skin temperature of a man moving from 29 °C to 17 °C and then to 42 °C" width="420"></p>

<p align="center"><sub>Three hours in ten seconds: an hour at 29 °C, one at 17 °C, one at 42 °C. Each region has one colour because the model calculates one value for it.</sub></p>

> **Status: early version, 0.1.0. Not for medical use.** Do not use TIRIG for medical or safety decisions. Results are model estimates for an average person.


## What it is for

TIRIG helps when you want to see how a body responds over time, not only whether a room feels warm.

- **Teaching:** show why hands cool before the core, or what sweating does, with a figure students can play.
- **Research:** try conditions before an experiment, or compare a measured curve with a model whose sources are visible.
- **Clothing and environments:** compare outfits, air speeds or radiant heat for the same person.
- **Children and adults:** put both in the same room and see the difference.
- **Figures for papers and slides:** export at 300 dpi, as SVG or as an animation, in English or Turkish.

It is not for medical or safety decisions, and it does not rate comfort.

## Examples

Open these from **File > Open study**; the files are in [`examples`](examples).

**A cold room.** What cools first? Hands and feet: after an hour at 17 °C they are at 25.3 and 23.2 °C, while the trunk core has dropped by 0.4 °C.

<p align="center"><img src="docs/media/cold_room_en.png" alt="Six body figures side by side, cooling from 0 to 120 minutes" width="860"></p>

**A child and an adult in the heat.** Same room, same hour at 40 °C: the ten-year-old's mean skin ends 0.7 °C warmer.

<p align="center"><img src="docs/media/child_and_adult_en.png" alt="Comparison window: man and boy on one colour scale with a table of differences" width="820"></p>

**Clothing in a cool room.** What does a shirt, jacket and trousers change after two hours at 20 °C? Mean skin is 3.2 °C warmer, and shivering heat falls from 26 to 1.3 W/m².

<p align="center"><img src="docs/media/clothing_en.png" alt="Comparison window: the same man nude and dressed at 20 °C" width="820"></p>

<sub>Files: [cold_room](examples/cold_room.json) · [hot_room_man](examples/hot_room_man.json) · [hot_room_boy](examples/hot_room_boy.json) · [cool_room_nude](examples/cool_room_nude.json) · [cool_room_suit](examples/cool_room_suit.json) · [cold_to_hot](examples/cold_to_hot.json). These are model results, not measurements.</sub>

## What you can do

Conditions on the left, the body in the middle, numbers on the right. The time slider moves all of them together.

<p align="center"><img src="docs/media/first_run_en.gif" alt="Adding a cold phase, calculating, playing the result and selecting the feet" width="860"></p>

<p align="center"><sub>Add a phase, press Calculate, play the result. Clicking a region shows its layers over time.</sub></p>

| **Compare two people.** A man and a ten-year-old boy in the same room, first at 29 °C and then at 40 °C. Figures and numbers move together. | **Check where a number comes from.** Search the coefficients by name, source or confidence. Searching for "assumed" shows what rests on an assumption. |
|---|---|
| <img src="docs/media/compare_en.gif" alt="Comparison window playing a man and a boy on one colour scale"> | <img src="docs/media/sources_en.gif" alt="Searching the coefficient table"> |

| Area | What it does |
|---|---|
| Person | Man, woman or child, ages 6 to 90; age, height, weight and body fat change the body itself |
| Surroundings | Any number of phases with air and radiant temperature, humidity and air speed |
| Activity | Sitting/rest or exercise (cycling), which decides where the extra heat is produced, and how much heat |
| Clothing | Nude and five ensembles measured on a thermal manikin |
| Body figure | Skin, core or difference, on a colour scale that stays fixed while time runs |
| Comparison | Two runs side by side on one scale |
| Coefficients | Every value with its unit, source and confidence, searchable |
| Output | PNG at 300 dpi, SVG, GIF, CSV and a study file; figures in English or Turkish |
| Two languages | English and Turkish, switched while the program runs |

If a result depends on an assumed coefficient, the right panel names it. If a result is outside physiological limits, the program says so and leaves the numbers as they are.

## Model physics

The body has 25 nodes: six regions with four layers each (core, muscle, fat, skin) and the central blood. Every tissue node follows one heat balance:

$$C \frac{dT}{dt} = Q - E - BF (T - T_{blood}) + TC_{in} (T_{in} - T) - TC_{out} (T - T_{out}) - H_{env}$$

Q is the heat produced, E evaporation, BF blood flow, TC conductance to the neighbouring layers and H the heat lost from the skin to the surroundings. The controller drives sweating, skin blood flow and shivering from how far temperatures are from their set points.

Heat above basal goes to the muscles. In exercise it follows Stolwijk's cycling pattern, 60% in the legs. At rest it follows each region's share of basal heat, without the head: the head's basal heat comes from the brain, which does not produce the extra heat of sitting. This is an assumption.

[Read all equations and coefficients →](docs/MODEL.en.md)

## Checked, in numbers

**Against Stolwijk's published results.** TIRIG's equations come from Stolwijk, so this shows that they are implemented correctly. It is not independent validation.

| Case | Quantity | TIRIG | Stolwijk 1971 |
|---|---|---:|---:|
| Man, exercise, 180 min | Trunk core | 38.11 °C | 38.32 °C |
| Man, two hours at 48 °C | Trunk core | 37.42 °C | 37.56 °C |
| Man, two hours at 17 °C | Mean skin | 28.33 °C | 28.78 °C |

**Against measurements in people.**

| Experiment | Quantity | TIRIG | Measured |
|---|---|---:|---:|
| Boys, exercise at 35 °C (Leites 2016) | Core rise | 0.55 °C | 0.6 °C |
| | Sweat | 282 mL | 500 mL |
| Men, same heat per kg (Leites 2016) | Core rise | 0.67 °C | 0.7 °C |
| | Sweat | 564 mL | 1122 mL |
| Men, same heat in watts (Leites 2016) | Core rise | 0.33 °C | 0.3 °C |
| | Sweat | 305 mL | 710 mL |
| Boys, sitting, cooled to 17 °C (Inoue 2006) \* | Core | 37.1 °C | 37.5 °C |
| | Thigh skin | 31.4 °C | 29.7 °C |
| | Abdomen skin | 30.5 °C | 31.7 °C |
| | Metabolic heat | 72 W/m² | 76 W/m² |
| Men, sitting, cooled to 17 °C (Inoue 2006) \* | Core | 36.8 °C | 37.2 °C |
| | Thigh skin | 30.9 °C | 31.0 °C |
| | Abdomen skin | 29.8 °C | 31.9 °C |
| | Metabolic heat | 66 W/m² | 63 W/m² |
| Boys, sitting, heated to 40 °C (Inoue 2009) \* | Core rise | 0.19 °C | 0.07 °C |
| | Mean skin, end | 36.3 °C | 36.8 °C |
| Men, sitting, heated to 40 °C (Inoue 2009) \* | Core rise | 0.14 °C | 0.08 °C |
| | Mean skin, end | 35.7 °C | 36.2 °C |

\* Not independent: these two experiments guided how resting heat is spread over the body, and the 2009 one was also used to check the child factors. In the Leites rows the air speed was not reported; it was worked out from that experiment's heat loss.

Core temperature during exercise agrees well. In the Leites experiment sweat is about half of what was measured. Part of that gap in men is probably sweat that dripped off, which the model does not calculate: at 35 °C almost no heat leaves the skin dry, and if that loss is taken as zero, the heat to be removed could evaporate only about 773 mL (same heat per kg), 493 mL (same watts) and 474 mL (boys), while 1122, 710 and 500 mL were measured.

### Independent validation: Gagnon 2013

Men cycled for 90 minutes after an hour of sitting, in seven combinations of heat production (219 to 496 W) and air temperature (30 to 45 °C). None of these data were used to tune or choose anything in TIRIG. Each error is RMSE / mean absolute error / mean deviation over the seven conditions.

| Quantity | Measured | TIRIG | Error |
|---|---:|---:|---:|
| Core rise, 90 min (°C) | 0.2 to 0.8 | 0.18 to 0.76 | 0.09 / 0.07 / +0.02 |
| Mean skin, 90 min (°C) | 34.2 to 38.1 | 34.3 to 36.2 | 0.88 / 0.67 / −0.40 |
| Sweat, mean of 90 min, with breathing (g/min) | 2.9 to 10.3 | 2.7 to 9.8 | 0.59 / 0.54 / −0.54 |
| Evaporation, start of cycling (W) | 42 to 255 | 39 to 240 | 11 / 9 / −9 |
| Evaporation, 10 min (W) | 72 to 370 | 29 to 329 | 61 / 57 / −57 |
| Evaporation, 30 min (W) | 114 to 429 | 110 to 397 | 26 / 23 / −23 |
| Evaporation, 60 min (W) | 135 to 429 | 136 to 423 | 15 / 11 / −11 |
| Evaporation, 90 min (W) | 153 to 441 | 143 to 433 | 9 / 7 / −7 |

Core temperature agrees well, and so does evaporation from the first hour on. Two things do not:

- **Sweating starts too late.** In the first 10 to 15 minutes evaporation rises about 5 to 7 minutes behind the measurement. This is the main reason why TIRIG gives about 8% too little sweat over the whole ride.
- **Skin is too cool in strong heat.** At 45 °C it comes out about 2 °C below the measurement (36.2 instead of 38.1 °C). In the hardest exercise it is 0.8 °C too warm.

The air speed was not reported; 0.1 m/s is an assumption, and so is the resting heat of 58 W/m². At 0.2 and 0.3 m/s the skin error is 1.00 and 0.98 °C and the sweat error 0.61 and 0.77 g/min. Sweat and evaporation were read from graphs. The measured sweat is the mean of the whole 90 minutes and includes breathing: it matches the 0 to 90 minute mean of the measured evaporation within 0.06 g/min (RMSE), against 0.56 g/min for 30 to 90 minutes, and the paper (p. 2932) says that breathing is included. [Method and all conditions →](docs/MODEL.en.md#test-12-gagnon-2013)

Spreading resting heat by the basal heat of the regions below the head, instead of the cycling pattern, brought core temperature, shivering and a child's arms and legs closer to the measurements. Some results got worse: mean skin temperature in the heat is now further off (RMS error 0.48 instead of 0.38 °C in men, 0.34 instead of 0.25 °C in boys), and a boy's feet in the cold are 0.4 °C too cool instead of 0.1 °C. [Before and after, in full →](docs/MODEL.en.md#change-of-the-resting-heat)

### Model comparison with JOS-3

The same adult male experiments, calculated by TIRIG and by [JOS-3](https://github.com/TanabeLab/JOS-3), a newer 17-segment model. This compares two models; it is not a validation, because the two Inoue experiments guided TIRIG's resting heat. Each cell is RMSE / mean absolute error / mean deviation from the measurement / largest absolute error of a single point.

| Quantity | Points | TIRIG | JOS-3 |
|---|---:|---:|---:|
| Mean skin, heat (°C) | 4 | 0.48 / 0.48 / −0.48 / 0.51 | 0.20 / 0.17 / +0.16 / 0.27 |
| Core, heat and cold (°C) | 3 | 0.28 / 0.26 / −0.26 / 0.42 | 0.19 / 0.16 / −0.15 / 0.29 |
| Core rise, heat (°C) | 1 | 0.06 / 0.06 / +0.06 / 0.06 | 0.20 / 0.20 / +0.20 / 0.20 |
| Skin of four regions, cold (°C) | 4 | 1.04 / 0.63 / −0.48 / 2.05 | 1.58 / 1.37 / −0.07 / 2.60 |
| Metabolic heat, cold (W/m²) | 1 | 3 / 3 / +3 / 3 | 18 / 18 / +18 / 18 |
| Core rise, exercise at 1 m/s (°C) | 2 | 0.03 / 0.03 / +0.01 / 0.04 | 0.03 / 0.03 / −0.03 / 0.04 |
| Sweat, exercise at 1 m/s (mL) | 2 | 481 / 475 / −475 / 552 | 534 / 529 / −529 / 601 (Esweat)<br>323 / 317 / −317 / 376 (Wle) |

JOS-3 is closer for mean skin and core temperature, TIRIG for the cold skin regions, shivering and core rise in the heat. Both give too little sweat in the Leites experiment. The three sweat values are different quantities: TIRIG counts secreted sweat, Esweat only what evaporates, and Wle the whole weight loss including breathing. With one to four points per row these differences are indications, not a ranking. One run takes 0.2 to 0.6 s in TIRIG and about 0.2 s in JOS-3.

Positions compared: trunk core and trunk skin with Pelvis, arms with LArm, legs with LThigh, feet with LFoot. Results at 0.5 and 2.5 m/s and the raw data are in [`validation/results`](validation/results).

The numerical error of the solver is below 0.0001 °C at its default tolerance, tested from 1e-4 to 1e-9 ([convergence](docs/MODEL.en.md#convergence)). 333 automated tests cover the model, the outputs and the interface.

## Where it can go

| Next | What it would add |
|---|---|
| Gradual phases | Surroundings that change steadily, for example from 28 to 40 °C in 50 minutes. The model can already do this; the interface cannot |
| Resting people, measured independently | A check of the resting heat distribution with an experiment that did not guide it, including head skin |
| Onset of sweating | Sweating that rises as quickly as measured at the start of exercise; now it is about 5 to 7 minutes late |
| Measured child proportions | Segment masses from measurements instead of an assumption |
| Women and girls | Comparison with experiments, which is still missing |

## Run it

You need Python 3.11 or newer. The program is developed and tested on Windows.

```
git clone https://github.com/hasanccvs/tirig-human-thermal-model.git
cd tirig-human-thermal-model
python -m venv .venv
.venv\Scripts\python -m pip install -e ".[ui]"
.venv\Scripts\python -m tirig
```

<details>
<summary>Tests and validation scripts</summary>

```
.venv\Scripts\python -m pip install -e ".[ui,test]"
.venv\Scripts\python -m pytest
.venv\Scripts\python validation\adult_male.py
.venv\Scripts\python validation\child_report.py
.venv\Scripts\python validation\gagnon_2013.py
.venv\Scripts\python validation\convergence.py
.venv\Scripts\python -m pip install -e ".[benchmark]"
.venv\Scripts\python validation\jos3_comparison.py
```

</details>

## Use it from Python

The calculation needs only NumPy and SciPy: `python -m pip install .` in the project folder installs it without the interface.

```python
from tirig.core.body import Person, Sex
from tirig.core.scenario import Scenario, Surroundings

person = Person(Sex.MALE, age=25, height=172, weight=74.4, fat=15)
room = Surroundings(minutes=60, air=40, humidity=40, velocity=0.1)
result = Scenario(person, "nude", (room,), activity=58, activity_type="rest").run()
print(result.at(3600).mean_skin)
```

| Input | Fields and units |
|---|---|
| `Person` | `sex` (`Sex.MALE`, `Sex.FEMALE`), `age` 6 to 90 years, `height` 100 to 210 cm, `weight` 15 to 150 kg, `fat` 5 to 50 % of body mass |
| `Surroundings` | One phase: `minutes`, `air` °C, `humidity` %, `velocity` m/s, and optionally `radiant` °C, which equals `air` when left out |
| `Scenario` | `person`; `clothing` (`"nude"`, `"A"`, `"C"`, `"E"`, `"G"` or `"H"`, see [Table 5.1](docs/MODEL.en.md#table-51-clothing-ensembles)); `surroundings`, a tuple of phases that follow each other; `activity`, heat production in W/m², raised to basal if lower; `activity_type`, `"rest"` or `"exercise"` (the default) |

`Scenario.run()` starts at the set points and returns a `Result`. Its arrays have one row per minute, plus the end of every phase.

| Result | Content | Unit |
|---|---|---|
| `time` | Time from the start | s |
| `tissue` | Temperatures, indexed `[time, region, layer]`; regions are head, trunk, arms, hands, legs, feet and layers are core, muscle, fat, skin | °C |
| `blood` | Central blood temperature | °C |
| `metabolism` | Heat production including shivering | W |
| `sweat` | Sweat secreted, as latent heat | W |
| `skin_evaporation` | Evaporation from the skin | W |
| `skin_blood_flow` | Skin blood flow | L/h |
| `energy_balance_error` | Unexplained share of the heat produced; above 0.005 the run fails | - |
| `at(seconds)` | State at one moment: `tissue`, `blood` and the area-weighted `mean_skin` | °C |

`metabolism`, `sweat` and the other flows are for the whole body; divide by `result.body.total_area` (m²) for W/m². `tirig.core.scenario.notices(scenario)` and `result_notices(result)` return the codes of the warnings that the app would show, and `tirig.core.results.write_csv(path, result)` saves everything.

Two notebooks show complete examples, with their results stored: [a man and a boy at 40 °C](examples/notebooks/man_and_boy_at_40C.ipynb), and [measured and modelled evaporation in the Gagnon 2013 experiment](examples/notebooks/gagnon_2013.ipynb). To run them, install `python -m pip install -e ".[notebook]"` and open them with `python -m jupyter lab`.

## Known limits

- Not validated for girls or for ages 12 to 18. The effects of ageing are not included.
- The female model and clothed results have not been compared with an experiment. Clothing was measured on an adult male manikin.
- The tests cover air temperatures of 17 to 48 °C; outside that range the program shows a warning. Being inside it does not mean the result is validated.
- How resting heat is spread is an assumption, including that the head gets none of it. No experiment used here measured head skin.
- At rest in the heat, mean skin comes out about 0.5 °C too cool.
- In the cold, a child's forearm and thigh come out about 1.6 °C too warm and the abdomen 1.2 °C too cold; a man's abdomen is 2 °C too cold. Core is about 0.4 °C too low in both. In long cold exposure the real core cools faster.
- At the start of exercise, sweating rises about 5 to 7 minutes late.
- In exercise at 45 °C, mean skin comes out about 2 °C too cool.
- Sweat that drips off is not calculated. In the Leites experiment sweat is about half of the measured amount.
- In extreme heat the model can give impossible values, such as a core of 46 °C after an hour at 50 °C and 100% humidity. The program warns but does not change the result.
- Thermal comfort is not predicted.

## Under the hood

| Folder | Content |
|---|---|
| [`src/tirig/core`](src/tirig/core) | Coefficients, body builder, controller, heat exchange and solver (NumPy, SciPy) |
| [`src/tirig/ui`](src/tirig/ui) | Desktop app (PySide6, pyqtgraph) |
| [`src/tirig/export.py`](src/tirig/export.py) | Figures and animations (matplotlib) |
| [`src/tirig/i18n`](src/tirig/i18n) | English and Turkish texts |
| [`validation`](validation) | Comparisons with published measurements |
| [`docs/MODEL.en.md`](docs/MODEL.en.md) | Equations, tables and tests; [Turkish original](docs/MODEL.md) |
| [`CONTRIBUTING.md`](CONTRIBUTING.md), [`CHANGELOG.md`](CHANGELOG.md) | How to take part, and what changed |

The calculation does not depend on the interface and can be used from Python.

## Keywords

human thermal model · thermoregulation · thermophysiology · bioheat transfer · Stolwijk 25-node model · skin temperature · core temperature · heat stress · cold stress · sweating · shivering · clothing insulation · children · transient simulation · biomedical engineering · Python · PySide6

## References

The equations, coefficients and measurements in the app come from these sources. Each coefficient also names its own source in the app.

**Model**

1. Stolwijk JAJ (1971). *A mathematical model of physiological temperature regulation in man.* NASA CR-1855. The 25-node structure, all tables of the standard man, the controller and the adult test cases.
2. Stolwijk JAJ, Hardy JD (1966). Temperature regulation in man: a theoretical study. *Pflügers Archiv* 291:129-162. Cylinder geometry behind the conductances.
3. Gordon RG, Roemer RB, Horvath SM (1976). A mathematical model of the human temperature regulatory system: transient cold exposure response. *IEEE Transactions on Biomedical Engineering* 23(6):434-444. [doi:10.1109/TBME.1976.324601](https://doi.org/10.1109/TBME.1976.324601) Respiratory heat loss coefficient.
4. Munir A, Takada S, Matsushita T (2009). Re-evaluation of Stolwijk's 25-node human thermal model under thermal-transient conditions: prediction of skin temperature in low-activity conditions. *Building and Environment* 44:1777-1787. [doi:10.1016/j.buildenv.2008.11.016](https://doi.org/10.1016/j.buildenv.2008.11.016) Seated radiation and convection coefficients.
5. Li B, Yang Y, Yao R, Liu H, Li Y (2017). A simplified thermoregulation model of the human body in warm conditions. *Applied Ergonomics* 59:387-400. [doi:10.1016/j.apergo.2016.09.010](https://doi.org/10.1016/j.apergo.2016.09.010) Female core target and sweating factor.

**Body and clothing**

6. Du Bois D, Du Bois EF (1916). A formula to estimate the approximate surface area if height and weight be known. *Archives of Internal Medicine* 17:863-871. Surface area.
7. Schofield WN (1985). Predicting basal metabolic rate, new standards and review of previous work. *Human Nutrition: Clinical Nutrition* 39 Suppl 1:5-41. Basal metabolism equations.
8. FAO/WHO/UNU (2004). *Human energy requirements.* FAO Food and Nutrition Technical Report Series 1. Rome. The form of the Schofield equations used here.
9. Lund CC, Browder NC (1944). The estimation of areas of burns. *Surgery, Gynecology and Obstetrics* 79:352-358. Body proportions of children.
10. Nomoto A, Takahashi Y, Yoda S, Ogata M, Tanabe S, Ito S, Aono Y, Yamamoto Y, Mizutani K (2020). Measurement of local evaporative resistance of a typical clothing ensemble using a sweating thermal manikin. *Japan Architectural Review* 3(1). [doi:10.1002/2475-8876.12124](https://doi.org/10.1002/2475-8876.12124) Clothing ensembles, clothing area factor and saturation vapour pressure.
11. Bue G, Watts C, Rhodes R, Anchondo I, Westheimer D, Campbell C, Vogel M, Vonau W, Conger B, Stein J (2015). Experimentally determined overall heat transfer coefficients for spacesuit liquid cooled garments. *45th International Conference on Environmental Systems.* NASA 20150004602. Latent heat of water, for converting sweat to litres.

**Children, and the experiments used for checking**

12. Inoue Y, Ichinose-Kuwahara T, Nakamura S, Ueda H, Yasumatsu H, Kondo N, Araki T (2009). Cutaneous vasodilation response to a linear increase in air temperature from 28 °C to 40 °C in prepubertal boys and young men. *Journal of Physiological Anthropology* 28(3):137-144. [doi:10.2114/jpa2.28.137](https://doi.org/10.2114/jpa2.28.137) Heat experiment, Test 9.
13. Inoue Y, Nakamura S, Yonehiro K, Kuwahara T, Ueda H, Araki T (2006). Regional differences in peripheral vasoconstriction of prepubertal boys. *European Journal of Applied Physiology* 96:397-403. [doi:10.1007/s00421-005-0080-x](https://doi.org/10.1007/s00421-005-0080-x) Cold experiment, Test 10.
14. Leites GT, Cunha GS, Obeid J, Wilk B, Meyer F, Timmons BW (2016). Thermoregulation in boys and men exercising at the same heat production per unit body mass. *European Journal of Applied Physiology* 116(7):1411-1419. [doi:10.1007/s00421-016-3400-4](https://doi.org/10.1007/s00421-016-3400-4) Exercise experiment, Test 11.
15. Shibasaki M, Inoue Y, Kondo N, Aoki K, Hirata K (1999). Relationship between skin blood flow and sweating rate in prepubertal boys and young men. *Acta Physiologica Scandinavica* 167:105-110. [doi:10.1046/j.1365-201x.1999.00597.x](https://doi.org/10.1046/j.1365-201x.1999.00597.x) Trunk vasodilation in children.
16. Notley SR, Akerman AP, Meade RD, McGarr GW, Kenny GP (2020). Exercise thermoregulation in prepubertal children: a brief methodological review. *Medicine and Science in Sports and Exercise* 52(11):2412-2422. [doi:10.1249/MSS.0000000000002391](https://doi.org/10.1249/MSS.0000000000002391) Background on children.
17. Gagnon D, Jay O, Kenny GP (2013). The evaporative requirement for heat balance determines whole-body sweat rate during exercise under conditions permitting full evaporation. *Journal of Physiology* 591(11):2925-2935. [doi:10.1113/jphysiol.2012.248823](https://doi.org/10.1113/jphysiol.2012.248823) Independent validation, Test 12.
18. Ramanathan NL (1964). A new weighting system for mean surface temperature of the human body. *Journal of Applied Physiology* 19(3):531-533. [doi:10.1152/jappl.1964.19.3.531](https://doi.org/10.1152/jappl.1964.19.3.531) Mean skin temperature weights, Test 12.
19. ASHRAE. *ASHRAE Handbook: Fundamentals*, chapter on thermal comfort. Evaporation by breathing, Test 12.

**Physiological limits, for the warning only**

20. Bynum GD, Pandolf KB, Schuette WH, Goldman RF, Lees DE, Whang-Peng J, Atkinson ER, Bull JM (1978). Induced hyperthermia in sedated humans and the concept of critical thermal maximum. *American Journal of Physiology* 235(5):R228-R236. [doi:10.1152/ajpregu.1978.235.5.R228](https://doi.org/10.1152/ajpregu.1978.235.5.R228) Core temperature.
21. Armstrong LE, Hubbard RW, Jones BH, Daniels JT (1986). Preparing Alberto Salazar for the heat of the 1984 Olympic Marathon. *The Physician and Sportsmedicine* 14(3):73-81. [doi:10.1080/00913847.1986.11709011](https://doi.org/10.1080/00913847.1986.11709011) Sweating.
22. Charkoudian N (2010). Mechanisms and modifiers of reflex induced cutaneous vasodilation and vasoconstriction in humans. *Journal of Applied Physiology* 109(4):1221-1228. [doi:10.1152/japplphysiol.00298.2010](https://doi.org/10.1152/japplphysiol.00298.2010) Skin blood flow.

**Model comparison only**

23. Takahashi Y, Nomoto A, Yoda S, Hisayama R, Ogata M, Ozeki Y, Tanabe S (2021). Thermoregulation model JOS-3 with new open source code. *Energy and Buildings* 231:110575. [doi:10.1016/j.enbuild.2020.110575](https://doi.org/10.1016/j.enbuild.2020.110575) No JOS-3 code or coefficient is used in TIRIG.

## Licence

[MIT](LICENSE)
