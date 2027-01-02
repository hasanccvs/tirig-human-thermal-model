# TIRIG: Model Description

[Türkçe](MODEL.md) · English

This document contains the equations and numbers needed to build the model without looking at the papers. It is a translation of [MODEL.md](MODEL.md); the numbers, equations and tables are the same.

**Units.** The source tables use kcal/h; they are not converted, so that they can be compared with the source. Convert to SI units when loading them in code: `1 kcal/h = 1.163 W`, `1 kcal/°C = 4186.8 J/K`. For blood, a flow of `1 L/h` carries `1 kcal/h°C` of heat.

**Confidence labels.** Every coefficient carries one of these labels (the code uses the words in parentheses):

| Label | Meaning |
|---|---|
| `published` (`yayin`) | Given directly in the paper |
| `derived` (`turetilmis`) | Calculated from published numbers |
| `graph` (`grafik`) | Read from a graph in the paper, approximate |
| `assumed` (`varsayim`) | No source; to be tuned with an experiment |

---

## 1. Structure

6 segments × 4 layers + central blood = **25 nodes**.

- Segments: head, trunk, arms, hands, legs, feet (right and left together)
- Layers (from inside to outside): core, muscle, fat, skin
- Node number: `N = 4*segment + layer` (starting at 0), central blood `N = 24`

Write the code so that the trunk can later be divided into chest/back/abdomen: the segment count must not be hard-coded as 6.

## 2. Heat balance

For every tissue node:

```
C * dT/dt = Q - E - BF*(T - Tblood) + (conduction from inside) - (conduction to outside) - (if skin: heat to the surroundings)
```

Central blood:

```
Cblood * dTblood/dt = sum( BF * (T - Tblood) )
```

- Conduction between neighbouring layers: `TC * (T_inner - T_outer)`
- Muscle: `Q = QB + DAG*Work + CHILM*Shivering`, `BF = BFB + (Q - QB)` (in kcal/h and L/h)
- Core and fat: `Q` and `BF` stay at their basal values

`Work` = total metabolic heat - basal heat - mechanical work done on the outside.

`DAG` is the distribution of the heat above basal over the regions. It depends on the activity type:

| Activity type | DAG | Confidence |
|---|---|---|
| `exercise` (cycling) | WORKM, Table 3.3 | `published` |
| `rest` (sitting/resting) | head 0; for the others, the sum of QB over the region's four layers / the sum of QB outside the head | `assumed` |

- In both types the heat, and the blood flow that goes with it, is given to the muscle layer.
- The `rest` shares are calculated from the person's own body. In the standard man: head 0; trunk 0.863; arms 0.032; hands 0.006; legs 0.095; feet 0.004.
- The head gets no share because its basal heat comes from the brain; the heat above basal while sitting is not produced there.
- The default type is `exercise` in the core and `rest` for a new study in the interface. Older study files that do not state a type are opened as `exercise`, so their results do not change.

### Respiratory loss (from the trunk core)

```
E_resp = 0.0023 * (total metabolism, kcal/h) * (44 - Pa)      Pa: vapour pressure of the air, mmHg
```

Total metabolism here = basal + work. Shivering heat is not included; the equation of the source is the same (`74.4 + WORKI`).

> The text of the source says 0.023, which is a misprint. The source's own code and Gordon 1976 use 0.0023.

## 3. Adult man: basic tables

Standard man: 172 cm, 74.4 kg, 1.8877 m², 15% fat. Source: Stolwijk 1971 (NASA CR-1855). Confidence: `published`.

### Table 3.1 Nodes

Mass kg; C kcal/°C; QB kcal/h; EB kcal/h; BFB L/h; Tset °C.

| Segment | Layer | Mass | C | QB | EB | BFB | Tset |
|---|---|---|---|---|---|---|---|
| head | core | 3.01 | 2.22 | 12.84 | 0 | 45.00 | 36.96 |
| head | muscle | 0.37 | 0.33 | 0.10 | 0 | 0.12 | 35.07 |
| head | fat | 0.37 | 0.22 | 0.11 | 0 | 0.13 | 34.81 |
| head | skin | 0.27 | 0.24 | 0.08 | 0.63 | 1.44 | 34.58 |
| trunk | core | 12.18 | 9.82 | 45.38 | 9.00 | 210.00 | 36.89 |
| trunk | muscle | 17.90 | 16.15 | 5.00 | 0 | 6.00 | 36.28 |
| trunk | fat | 7.07 | 4.25 | 2.13 | 0 | 2.56 | 34.53 |
| trunk | skin | 1.35 | 1.21 | 0.40 | 3.25 | 2.10 | 33.62 |
| arms | core | 2.25 | 1.41 | 0.70 | 0 | 0.84 | 35.53 |
| arms | muscle | 3.37 | 3.04 | 0.95 | 0 | 1.14 | 34.12 |
| arms | fat | 0.97 | 0.58 | 0.17 | 0 | 0.20 | 33.59 |
| arms | skin | 0.48 | 0.43 | 0.13 | 1.20 | 0.50 | 33.25 |
| hands | core | 0.26 | 0.14 | 0.08 | 0 | 0.10 | 35.41 |
| hands | muscle | 0.07 | 0.06 | 0.20 | 0 | 0.24 | 35.38 |
| hands | fat | 0.15 | 0.09 | 0.03 | 0 | 0.04 | 35.30 |
| hands | skin | 0.19 | 0.17 | 0.05 | 0.45 | 2.00 | 35.22 |
| legs | core | 6.94 | 4.24 | 2.23 | 0 | 2.69 | 35.81 |
| legs | muscle | 10.19 | 9.17 | 2.86 | 0 | 3.43 | 35.30 |
| legs | fat | 2.38 | 1.43 | 0.43 | 0 | 0.52 | 34.31 |
| legs | skin | 1.20 | 1.08 | 0.32 | 2.85 | 2.85 | 34.10 |
| feet | core | 0.43 | 0.23 | 0.13 | 0 | 0.16 | 35.14 |
| feet | muscle | 0.07 | 0.06 | 0.02 | 0 | 0.02 | 35.03 |
| feet | fat | 0.22 | 0.13 | 0.04 | 0 | 0.05 | 35.11 |
| feet | skin | 0.24 | 0.22 | 0.07 | 0.62 | 3.00 | 35.04 |
| blood | - | 2.50 | 2.25 | 0 | 0 | 0 | 36.71 |

- Totals (for checking): C 59.17; QB 74.45; EB 18.00; BFB 285.13; skin BFB 11.89.
- **Tset of leg fat:** the source prints 35.31; the equilibrium calculation gives 34.3. Use 34.31 (`derived`).
- The EB value of the trunk core (9.00) is the respiratory loss. Use the formula in section 2 instead in the calculation; do not add both.

### Table 3.2 Segments

TC kcal/h°C; area m²; hr and hc kcal/m²h°C (nude, 0.1 m/s).

| Segment | TC core-muscle | TC muscle-fat | TC fat-skin | Area | hr | hc |
|---|---|---|---|---|---|---|
| head | 1.38 | 11.40 | 13.80 | 0.1326 | 5.50 | 2.75 |
| trunk | 1.37 | 4.75 | 19.80 | 0.6804 | 4.50 | 2.15 |
| arms | 1.20 | 8.90 | 26.20 | 0.2536 | 4.30 | 3.00 |
| hands | 5.50 | 9.65 | 9.90 | 0.0946 | 3.00 | 3.35 |
| legs | 9.00 | 12.40 | 64.00 | 0.5966 | 4.00 | 2.75 |
| feet | 14.00 | 17.70 | 14.10 | 0.1299 | 4.00 | 3.00 |

### Table 3.3 Control distributions

| Segment | SKINR | SKINS | SKINV | SKINC | WORKM | CHILM |
|---|---|---|---|---|---|---|
| head | 0.0695 | 0.081 | 0.132 | 0.05 | 0.00 | 0.02 |
| trunk | 0.4935 | 0.481 | 0.322 | 0.15 | 0.30 | 0.85 |
| arms | 0.0686 | 0.154 | 0.095 | 0.05 | 0.08 | 0.05 |
| hands | 0.1845 | 0.031 | 0.121 | 0.35 | 0.01 | 0.00 |
| legs | 0.1505 | 0.218 | 0.230 | 0.05 | 0.60 | 0.07 |
| feet | 0.0334 | 0.035 | 0.100 | 0.35 | 0.01 | 0.00 |

SKINR: skin sensitivity, SKINS: sweating, SKINV: vasodilation, SKINC: vasoconstriction, WORKM: work (cycling; only in the `exercise` type, section 2), CHILM: shivering. CHILM adds up to 0.99 in the source; leave it as it is.

## 4. Control system

```
Err[N]  = T[N] - Tset[N]
WARMS   = sum( SKINR * max( Err_skin, 0) )
COLDS   = sum( SKINR * max(-Err_skin, 0) )          always >= 0
Err1    = Err of the head core
COLD1   = max(-Err1, 0)

SWEAT = 320 * Err1 + 29  * (WARMS - COLDS)      kcal/h
DILAT = 117 * Err1 + 7.5 * (WARMS - COLDS)      L/h
STRIC = -5 * (Err1 + WARMS - COLDS)             dimensionless
CHILL = 21 * COLD1 * COLDS                      kcal/h
```

In all four, a negative result is set to zero. Then, in every segment:

```
E_skin  = (EB + SKINS*SWEAT) * 2^(Err_skin/10)         at most Emax
BF_skin = (BFB + SKINV*DILAT) / (1 + SKINC*STRIC) * 2^(Err_skin/10)
```

- **Note on the sign:** the FORTRAN code of the source leaves COLD negative; the definition in its text (positive) is the right one. Use the form above.
- The local effect on blood flow is 10 °C in one place of the source and 6 °C in another. Use 10, and make the value a parameter.

## 5. Surroundings, clothing, evaporation

Nude skin:

```
hc(v)  = hc * (v / 0.1)^0.5
Heat   = Area * [ hr*(Tskin - Tradiant) + hc(v)*(Tskin - Tair) ]
Emax   = Area * 2.2 * hc(v) * (Psat(Tskin) - Pa)        kcal/h, mmHg
```

Lewis ratio 2.2 (mmHg, kcal) = 16.5 K/kPa (SI). If the air speed falls below 0.1 m/s, use 0.1.

Saturation vapour pressure (Nomoto 2020, equation 9; confidence: `published`):

```
Psat(T) = exp( 16.653 - 4030.18 / (T + 235) )        kPa, T: °C
```

Clothed skin (in SI units):

```
Rcl = 0.155 * Icl                      m²K/W
fcl = 1 + 0.31 * Icl
Dry   = Area * (Tskin - To) / ( Rcl + 1/(fcl*(hc+hr)) )
Emax  = Area * (Psat - Pa) / ( Recl + 1/(fcl*16.5*hc) )
To    = (hr*Tradiant + hc*Tair) / (hr + hc)
```

`Psat` and `Pa` are in kPa; `Recl` comes from the table as m²Pa/W, **divide it by 1000** to get m²kPa/W.

hr/hc for sitting (W/m²K, Munir 2009): head 6.4/3.2; trunk 5.2/2.5; arms 5.0/3.5; hands 3.5/3.9; legs 4.7/3.2; feet 4.7/3.5. Confidence: `published`.

### Table 5.1 Clothing ensembles

Source: Nomoto 2020, seated male manikin. Converted from 13 regions to 6 segments, weighted by area (`derived`). Icl clo; Recl m²Pa/W.

| Code | Ensemble | Property | head | trunk | arms | hands | legs | feet |
|---|---|---|---|---|---|---|---|---|
| nude | Nude / swimming trunks | Icl | 0 | 0 | 0 | 0 | 0 | 0 |
| nude | | Recl | 0 | 0 | 0 | 0 | 0 | 0 |
| A | T-shirt, shorts, sneakers | Icl | 0.00 | 1.10 | 0.21 | 0.00 | 0.24 | 0.62 |
| A | | Recl | 0.0 | 29.3 | 3.9 | 1.7 | 4.2 | 18.2 |
| C | Polo shirt, long trousers, sneakers | Icl | 0.01 | 0.93 | 0.18 | 0.00 | 0.49 | 0.65 |
| C | | Recl | 0.0 | 21.4 | 1.8 | 0.0 | 6.7 | 25.0 |
| E | Short-sleeved shirt, trousers, shoes | Icl | 0.01 | 1.23 | 0.29 | 0.00 | 0.59 | 0.99 |
| E | | Recl | 0.0 | 24.8 | 5.2 | 0.9 | 11.5 | 47.3 |
| G | Long-sleeved shirt, jacket, trousers, shoes | Icl | 0.02 | 2.38 | 1.68 | 0.15 | 0.78 | 0.97 |
| G | | Recl | 0.0 | 45.3 | 33.0 | 4.5 | 13.7 | 59.3 |
| H | Work jacket, work trousers, work shoes | Icl | 0.00 | 1.29 | 0.78 | 0.08 | 0.53 | 1.12 |
| H | | Recl | 0.0 | 32.5 | 17.4 | 2.9 | 8.3 | 58.5 |

These were measured for an adult man. For women and children the same values are used with the label `assumed`. Thick winter clothing and contact with a chair are not in the first version.

## 6. Body builder: from a person to the tables

Input: sex, age, height H (cm), weight M (kg), body fat BF (%).

1. **Surface area** (DuBois): `A = 0.007184 * H^0.725 * M^0.425`
2. **Segment areas:** ratios of Table 6.1 × A
3. **Segment masses:** ratios of Table 6.1 × M. The central blood, `2.5 * M/74.45` kg, is taken from the trunk core.
4. **Layers:** the total fat `M*BF/100` is shared between the segments with the fat distribution of the standard man. The remaining mass is divided into core, muscle and skin with the standard ratios.
5. **Heat capacity:** `C = C_std * mass/mass_std` (for every node)
6. **Basal heat:** `QB = QB_std * mass/mass_std`; then all are scaled with one factor so that the total equals the value of Table 6.2.
7. **Basal blood flow:** core, muscle, fat `BFB_std * QB/QB_std`; skin `BFB_std * area/area_std`
8. **EB (skin):** `EB_std * area/area_std`
9. **Conductance:** `TC = TC_std * G/G_std`. G comes from the geometry below.
10. **Control gains:** the coefficients of SWEAT, DILAT and CHILL are multiplied by `A/1.8877`.
11. **Set points:** control off, no work, 0.1 m/s, 30% humidity. Search the air temperature (by bisection) at which the head core reaches its target. The 25 temperatures found are the set points. Targets: man 36.96; woman 36.7; child 37.26 °C.

Geometry (Stolwijk and Hardy 1966). Segment volume V (1 kg = 1 L), area S:

```
r = 2V/S          L = S² / (4*pi*V)
outer radius of a layer   ro = sqrt( cumulative volume / (pi*L) )
centre of a layer         rm = sqrt( (ri² + ro²) / 2 )
G = 2*pi*L * (rm1 + rm2)/2 / (rm2 - rm1)
```

For the trunk, calculate G with the mass before the central blood is taken out. G is calculated with the same formula for the person and for the standard man, so the table values come back exactly for the standard man.

### Table 6.1 Segment ratios (%)

| Segment | Male area | Female area | Male mass | Female volume / Male volume |
|---|---|---|---|---|
| head | 7.00 | 6.49 | 5.40 | 5.58 / 5.34 |
| trunk | 36.02 | 36.07 | 55.10 | 57.00 / 56.70 |
| arms | 13.41 | 12.70 | 9.50 | 6.52 / 7.78 |
| hands | 5.00 | 4.50 | 0.90 | 0.90 / 0.88 |
| legs | 31.74 | 33.92 | 27.80 | 28.70 / 27.90 |
| feet | 6.86 | 6.32 | 1.30 | 1.34 / 1.43 |

Source: Stolwijk 1971. Female mass: male mass ratio × (female volume / male volume), then the total is brought to 100 (`derived`).

**Proportions of children.** In the Lund-Browder table the share of head+neck is 15% at ages 5-9, 13% at 10-14, 11% at 15 and 9% in adults; the share of thigh+calf is 27%, 29%, 31% and 33% respectively. Other regions do not change with age.

- Age nodes 7.5 / 12.5 / 15 / 18; linear in between, constant below 7.5.
- Area: male ratio × (child's share / adult's share), then brought to 100 (`derived`).
- Mass: male ratio × (child's share / adult's share)^1.5, then brought to 100 (`assumed`; to be replaced when Jensen 1986 is found).

### Table 6.2 Basal metabolism (kcal/day = a*M + b)

Source: Schofield equations. Confidence: `published`.

| Age | Male a | Male b | Female a | Female b |
|---|---|---|---|---|
| 3-10 | 22.706 | 504.3 | 20.315 | 485.9 |
| 10-18 | 17.686 | 658.2 | 13.384 | 692.6 |
| 18-30 | 15.057 | 692.2 | 14.818 | 486.6 |
| 30-60 | 11.472 | 873.1 | 8.126 | 845.6 |
| 60+ | 11.711 | 587.7 | 9.082 | 658.5 |

The standard man (Table 3.1) does not use this equation but his own value of 74.45 kcal/h.

## 7. Differences between groups

| Coefficient | Man | Woman | Child (6-12) | Source, confidence |
|---|---|---|---|---|
| Target of the head core | 36.96 °C | 36.7 °C | 37.26 °C | Stolwijk `published`; Li 2017 `published`; +0.2-0.4 °C in four experiments `derived` |
| Sweating factor | 1.0 | 0.5 | 0.7 (range 0.5-0.9) | Li 2017 (111/223) `published`; child `assumed`, to be tuned |
| Vasodilation, trunk | 1.0 | 1.0 | 1.5 (range 1.2-2.5) | Inoue 2009, Shibasaki 1999; `assumed`, to be tuned |
| Vasodilation, other | 1.0 | 1.0 | 1.0 | Same experiments: no difference at forearm and thigh |
| Sweating distribution | Table 3.3 | Table 3.3 | Table 3.3 | Regional data of children disagree; do not change |

- Shivering is known to start earlier and more strongly in women (Stolwijk 1971), but there is no number. Do not change the coefficient; show a note on the screen.
- **We have no experimental data for girls.** A girl can be selected, but a "not validated" warning appears.

### Limits of validity

| Situation | Behaviour |
|---|---|
| Below age 6 | Do not calculate, show an explanation |
| Ages 6-12 | Child model |
| Ages 13-17 | Calculate, "not validated" warning. The factors are linear between the values at age 12 and age 18 (`assumed`) |
| Above age 60 | Calculate, "the effect of ageing is not in the model" warning |
| Air below 17 °C or above 48 °C | "Outside the tested range (17-48 °C)" warning. The tests in section 9 are in this range; being inside it does not mean that the result is validated |
| The result passes a physiological limit | "The result is outside physiological limits" warning; the result is not clipped. The limits are below |
| Long cold exposure | Known error: the real core cools faster |

### Limits of the result

Only for the warning; they do not enter the calculation. Approved by the project owner: 2026-12-27.

| Quantity | Limit | Source |
|---|---|---|
| Head or trunk core | 42.0 °C | Bynum 1978: estimated critical maximum in humans 41.6-42.0 °C |
| Sweating | 3.7 L/h | Armstrong 1986: measured in an Olympic marathon runner |
| Skin blood flow | 8 L/min (480 L/h) | Charkoudian 2010: upper value in severe heat stress |

The limits of sweating and blood flow are scaled to the person with `area / 1.8877` (`assumed`). Sweating is converted from W to L/h with 2438 kJ/kg (1048 Btu/lbm, NASA report 20150004602).

## 8. Solution method

- `scipy.integrate.solve_ivp`, `method="LSODA"`, `rtol=1e-6`, `atol=1e-6`. The equations are stiff: the time constant of the hand muscle is about 14 seconds, and an explicit method needs small steps.
- When the surroundings or the work change suddenly, split the solution at that moment and start the new part from the last temperatures.
- Check the energy balance in every run: the difference between stored heat and heat in minus heat out must not exceed 0.5% of the total metabolic heat.
- Start: the set points, or equilibrium in surroundings chosen by the user.

### Convergence

The solver chooses its own steps, so there is no fixed step to refine. Instead `rtol` and `atol` were changed together from 1e-4 to 1e-9, and every result was compared with 1e-9 (`validation/convergence.py`, raw data `validation/results/convergence.csv`). The table gives the largest temperature difference over all minutes and 25 nodes, °C:

| Tolerance | Heat, man (Test 9) | Cold, boy (Test 10) | Exercise, man (Test 11) |
|---|---|---|---|
| 1e-4 | 0.0016 | 0.0043 | 0.0026 |
| 1e-5 | 0.00089 | 0.00042 | 0.00041 |
| **1e-6 (default)** | 0.00009 | 0.00007 | 0.00008 |
| 1e-7 | 0.00001 | 0.00001 | 0.00002 |
| 1e-8 | 0.000003 | 0.0000006 | 0.0000009 |

At the default tolerance the numerical error is below 0.0001 °C, which is negligible next to the model's deviation from measurements. The default was not changed.

## 9. Tests

The **Reference** columns are results calculated with an independent trial code of this recipe; new code must reproduce them within 0.05 °C. The **Table** columns are the values published by Stolwijk.

**Test 1. Totals.** The check totals in section 3 must hold.

**Test 2. Set points.** Control off, 29.45 °C, 30% humidity, 0.1 m/s, no work: all 25 nodes must be at most 0.15 °C from Tset (largest difference in the reference 0.12).

**Test 3. Exercise.** 30 °C, 30% humidity; 30 minutes each: rest, M=124.3, rest, M=223.5, rest, M=370.2 kcal/m²h, rest. All of M is heat; mechanical work has already been subtracted. Air speed 0.1 at rest and **0.43 m/s** in exercise.

| Minute | Trunk core table | Trunk core reference | Mean skin table | Mean skin reference |
|---|---|---|---|---|
| 30 | 37.08 | 36.91 | 34.00 | 34.14 |
| 60 | 37.26 | 37.08 | 34.25 | 34.35 |
| 120 | 37.70 | 37.53 | 34.81 | 34.66 |
| 180 | 38.32 | 38.11 | 35.41 | 35.39 |
| 210 | 37.20 | 37.05 | 34.90 | 34.71 |

Acceptance: at most 0.25 °C from the table.

> The text of the source says 0.1 m/s in exercise. With that speed skin temperature is off by 1.8 °C; 0.43 m/s was calculated back from the percentage of wetted area (`derived`).

**Test 4. Heat and cold.** 30% humidity, 0.1 m/s, no work.

| Condition | Time | Trunk core table | Trunk core reference | Mean skin table | Mean skin reference |
|---|---|---|---|---|---|
| 30 min at 30 °C, 120 min at 48 °C | min 150 | 37.56 | 37.42 | 36.82 | 36.70 |
| 60 min at 43 °C, 120 min at 17 °C | min 180 | 36.54 | 36.37 | 28.78 | 28.33 |

Acceptance: 0.2 °C in the heat, 0.5 °C in the cold. Mean skin is weighted by heat capacity in the tests; use the area-weighted mean in the interface.

**Test 5. Clothing limit.** With Icl=0 and Recl=0 the clothed formula must give the same result as the nude formula.

**Test 6. Direction.** In the same surroundings, skin temperature must not fall when clothing increases. In the heat, Emax must fall when humidity increases.

**Test 7. Back to itself.** For a man of 172 cm, 74.45 kg and 15% fat, TC values must differ from the table by at most 3%, and total basal heat by at most 3%.

> The TC limit was 2% at first; the largest measured deviation was 2.96%, and the project owner decided on 3% (2026-12-27). The deviation has two causes: the DuBois area (1.874 m²) is smaller than the table area (1.888 m²), and the printed ratios of Table 6.1 do not fully agree with Tables 3.1-3.2.

**Test 8. Body builder references.**

| Person | Area m² | Basal kcal/h | Neutral air °C (set point search) |
|---|---|---|---|
| Man 25 y, 172 cm, 74.45 kg, 15% | 1.874 | 75.5 | 29.29 |
| Woman 25 y, 163 cm, 60 kg, 25% | 1.644 | 57.3 | 30.12 |
| Boy 9.6 y, 135 cm, 30.4 kg, 14.9% | 1.074 | 49.8 | 28.65 |

**Test 9. Inoue 2009, heat: tuning experiment.** Activity type `rest`. Nude (swimming trunks), sitting. 60 min at 28 °C, then linearly to 40 °C in 50 minutes, then 10 min at 40 °C. Humidity 40%. The air speed was not reported; use 0.1 m/s. Metabolic heat was not measured; use the values of the same subjects from Inoue 2006: child 65, adult 54 W/m².

| Measurement | Child (9.6 y, 135 cm, 30.4 kg, 14.9%) | Adult (22.1 y, 173 cm, 66.7 kg, 13.9%) |
|---|---|---|
| Rectal, start / end | 37.54 / 37.61 | 37.11 / 37.19 |
| Mean skin at 0, 20, 40, 60 min (`graph`) | 33.95 / 35.05 / 36.3 / 36.8 | 33.9 / 34.8 / 35.8 / 36.2 |

The only coefficients that may be tuned are the child's sweating factor and trunk vasodilation factor. Result of the trial code with the starting coefficients of section 7 (without tuning), start / minute 60: child rectal 37.07 / 37.42, skin 34.04 / 36.40; adult rectal 36.74 / 37.04, skin 33.46 / 35.79. These reference values were calculated with the `exercise` distribution, and the test checks them that way. Mean skin is area-weighted here.

> **Result of the tuning (2026-12-27):** The factors stayed at 0.7 and 1.5. Judged by the skin difference between child and adult, these values are already in the best region, but that region is wide (from 0.7/1.2 to 0.9/2.5 there is almost no difference). Judged only by the child's absolute skin temperature, the result would have been 0.5 / 2.5; this was not chosen because it would put the common deviation of about 0.4 °C in the adult model on the child coefficients. The confidence label stays `assumed`.
>
> This scan was made with the `exercise` distribution. Repeated with `rest` (2027-01-01), 0.7 / 1.5 is still in the best region: the RMSE of the child-adult difference is 0.315 °C, the best of the scan 0.310 °C. The factors were not changed.

**Test 10. Inoue 2006, cold: an experiment that guided the distribution.** Activity type `rest`. Same subjects, swimming trunks, sitting. 60 min at 28 °C, 10 min at 30 °C, then linearly to 17 °C in 60 minutes. Humidity 40%.

| Minute 60 | Child | Adult |
|---|---|---|
| Forearm skin | 29.0 | 29.9 |
| Abdomen skin | 31.7 | 31.9 |
| Foot skin | 28.3 | 28.0 |
| Thigh skin (`graph`) | 29.7 | 31.0 |
| Rectal (`graph`) | 37.5 | 37.2 |
| Metabolic heat W/m², start / end (`graph`) | 65 / 76 | 54 / 63 |

**Test 11. Leites 2016, exercise: validation.** Activity type `exercise`. Shorts and shoes, 35 °C, 35% humidity, 4 × 20 min cycling with 10 min of rest in between (110 min in total). The air speed was not reported; about 2.5 m/s was calculated from the heat loss (`derived`); look at the sensitivity in the range 0.5-2.5.

| Group | Person | Heat production | Rectal rise | Sweat |
|---|---|---|---|---|
| Child | 11.5 y, 152.1 cm, 42.3 kg, 17.4% | 233.6 W | 0.6 ± 0.2 °C | 500 mL |
| Adult, same heat per kg | 22.9 y, 174.5 cm, 71.1 kg, 16.7% | 396.5 W | 0.7 ± 0.2 °C | 1122 mL |
| Adult, same watts | same | 233.6 W | 0.3 ± 0.2 °C | 710 mL |

> **Comment on sweat:** In this experiment the model's sweat is about half of the measured amount. If dry heat loss at 35 °C is taken as zero, the water that can evaporate = (heat produced - heat stored) / 2438 kJ/kg; the heat stored is 3.47 kJ/(kg K) × mass × rectal rise, and production in the breaks is basal. The result is about 773 / 493 / 474 mL (same heat per kg / same watts / child), while the measured sweat is 1122 / 710 / 500 mL. Part of the difference in adults is probably sweat that dripped off; the model does not calculate this.

### Test 12. Gagnon 2013

**Exercise: independent validation.** Not used for any tuning or choice. `validation/gagnon_2013.py`; raw data `validation/results/gagnon_2013_points.csv`.

- Person: man, 28 y, 181 cm, 82.7 kg, 18% fat. Shorts and sandals, taken as `nude`.
- Protocol: 60 min sitting in the same room (`rest`, 58 W/m², `assumed`), then 90 min cycling (`exercise`).
- The air speed was not reported: 0.1 m/s (`assumed`), with 0.2 and 0.3 m/s for sensitivity.
- Skin: Ramanathan, 0.6 trunk + 0.4 legs. Core: trunk core. The rise is from the start of cycling to minute 90.
- The measured evaporation includes breathing. In the model, 0.0173·M·(5.87 - pa) W is added to skin evaporation (ASHRAE; M W, pa kPa). External work was not given, so M-W was used in place of M; the share of breathing is therefore slightly low. For g/min, 2426 J/g.
- Sweat and evaporation were read from graphs (`graph`, Figure 2 and Figure 1).

Measured / TIRIG, 0.1 m/s. Sweat is the mean of minutes 0-90 and includes breathing:

| Air °C | M-W, W | pa kPa | Rectal rise °C | Skin, end °C | Sweat g/min | Evaporation min 0 W | min 10 | min 30 | min 90 |
|---|---|---|---|---|---|---|---|---|---|
| 30.17 | 219 | 1.3 | 0.2 / 0.18 | 34.5 / 34.3 | 2.9 / 2.72 | 42 / 39 | 72 / 29 | 114 / 110 | 153 / 143 |
| 30.17 | 377 | 1.3 | 0.5 / 0.47 | 34.2 / 34.4 | 6.5 / 6.07 | 42 / 39 | 197 / 123 | 271 / 258 | 296 / 298 |
| 30.17 | 496 | 1.3 | 0.8 / 0.76 | 34.4 / 35.2 | 9.4 / 8.34 | 44 / 39 | 305 / 201 | 394 / 353 | 422 / 403 |
| 30.33 | 292 | 0.8 | 0.4 / 0.31 | 34.4 / 34.3 | 4.75 / 4.32 | 50 / 41 | 115 / 75 | 203 / 181 | 225 / 218 |
| 35.16 | 292 | 0.8 | 0.3 / 0.37 | 35.4 / 34.8 | 6.65 / 6.15 | 115 / 99 | 207 / 162 | 271 / 256 | 291 / 288 |
| 40.12 | 292 | 0.8 | 0.3 / 0.40 | 36.3 / 35.4 | 8.6 / 7.98 | 183 / 166 | 297 / 245 | 363 / 332 | 362 / 359 |
| 45.27 | 292 | 0.8 | 0.3 / 0.47 | 38.1 / 36.2 | 10.3 / 9.75 | 255 / 240 | 370 / 329 | 429 / 397 | 441 / 433 |

RMSE / mean absolute error / mean deviation (model - measured), seven conditions:

| Quantity | 0.1 m/s | 0.2 m/s | 0.3 m/s |
|---|---|---|---|
| Rectal rise, °C | 0.09 / 0.07 / +0.02 | 0.09 / 0.08 / -0.01 | 0.09 / 0.09 / -0.02 |
| Mean skin, °C | 0.88 / 0.67 / -0.40 | 1.00 / 0.64 / -0.64 | 0.98 / 0.66 / -0.66 |
| Sweat, g/min | 0.59 / 0.54 / -0.54 | 0.61 / 0.55 / -0.49 | 0.77 / 0.70 / -0.51 |
| Evaporation, min 0, W | 11 / 9 / -9 | 12 / 11 / -9 | 17 / 15 / -9 |
| Evaporation, min 2, W | 49 / 46 / -46 | 43 / 42 / -42 | 40 / 38 / -38 |
| Evaporation, min 5, W | 68 / 65 / -65 | 68 / 63 / -63 | 69 / 61 / -61 |
| Evaporation, min 8, W | 63 / 60 / -60 | 69 / 62 / -62 | 74 / 62 / -62 |
| Evaporation, min 10, W | 61 / 57 / -57 | 67 / 59 / -59 | 74 / 62 / -62 |
| Evaporation, min 15, W | 50 / 47 / -47 | 54 / 50 / -50 | 61 / 54 / -53 |
| Evaporation, min 30, W | 26 / 23 / -23 | 23 / 21 / -20 | 29 / 27 / -21 |
| Evaporation, min 60, W | 15 / 11 / -11 | 17 / 15 / -8 | 24 / 21 / -9 |
| Evaporation, min 90, W | 9 / 7 / -7 | 15 / 14 / -5 | 24 / 22 / -5 |

- **Definition of sweat:** the sweat in Figure 2 is the mean of the whole 90 minutes and includes breathing. Evidence: the trapezoidal mean of the Figure 1 readings over minutes 0-90 agrees with Figure 2 with an RMSE of 0.06 g/min; for minutes 30-90 the difference is 0.56 g/min. Page 2932 of the paper also says that the reported sweat includes respiratory loss.
- **Amount of sweat:** the model gives about 8% too little sweat. The main reason is that sweating starts late: about two thirds of the missing evaporation occurs in the first 30 minutes.
- **Poor result, onset:** in the first 10-15 minutes sweat rises late. The model reaches the evaporation measured at minutes 5 and 10 on average 6-7 minutes later.
- **Poor result, skin:** at 45 °C skin is about 2 °C too cool; at 496 W it is 0.8 °C too warm.
- No coefficient was tuned.

### Change of the resting heat

Until 2027-01-01 the heat above basal was given with the cycling distribution (60% legs) even when the person was sitting. Tests 9 and 10 before (`exercise`) and after (`rest`):

| Quantity | Adult before | Adult after | Adult measured | Child before | Child after | Child measured |
|---|---|---|---|---|---|---|
| Heat: trunk core rise, °C | 0.29 | 0.14 | 0.08 | 0.35 | 0.19 | 0.07 |
| Heat: trunk core start / end, °C | 36.74 / 37.04 | 36.90 / 37.04 | 37.11 / 37.19 | 37.06 / 37.41 | 37.22 / 37.42 | 37.54 / 37.61 |
| Heat: mean skin RMSE, °C | 0.38 | **0.48** | - | 0.25 | **0.34** | - |
| Cold: trunk core, °C | 36.57 | 36.78 | 37.2 | 36.84 | 37.12 | 37.5 |
| Cold: metabolic heat, W/m² | 76 | 66 | 63 | 85 | 72 | 76 |
| Cold: forearm, °C | 30.6 | 30.2 | 29.9 | 31.2 | 30.6 | 29.0 |
| Cold: abdomen, °C | 29.7 | 29.8 | 31.9 | 30.2 | 30.5 | 31.7 |
| Cold: foot, °C | 28.0 | **27.9** | 28.0 | 28.2 | **27.9** | 28.3 |
| Cold: thigh, °C | 31.5 | 30.9 | 31.0 | 32.4 | 31.4 | 29.7 |

Values in bold got worse.

- Inoue 2009 and 2006 guided this change; the improvement above is not independent validation (rule: tuning data and validation data are separate). The distribution was not fitted numerically to these experiments, and no coefficient was changed.
- **Share of the head:** in the first version the head also got its basal share (18%), and head skin warmed by about 1 °C. This share was set to 0 for a physiological reason, and the others were enlarged in proportion. At the start of Test 9 (28 °C, minute 60) the adult's head skin is 34.1 °C. Head skin was not measured in the experiments at hand, so this choice is not tested either.

Effect of the head's share (Tests 9 and 10):

| Quantity | Adult 18% | Adult 0 | Child 18% | Child 0 |
|---|---|---|---|---|
| Heat: trunk core rise, °C | 0.14 | 0.14 | 0.22 | 0.19 |
| Heat: mean skin RMSE, °C | 0.46 | **0.48** | 0.35 | 0.34 |
| Cold: trunk core, °C | 36.71 | 36.78 | 36.99 | 37.12 |
| Cold: metabolic heat, W/m² | 66 | 66 | 75 | **72** |
| Cold: forearm / thigh skin, °C | 30.1 / 30.9 | 30.2 / 30.9 | 30.4 / 31.3 | **30.6** / **31.4** |

### Model comparison: JOS-3

`validation/jos3_comparison.py` calculates the adult male parts of Tests 9-11 with TIRIG and JOS-3 (Takahashi 2021). This is a model comparison, not a validation. The program does not depend on JOS-3; the package is only in the optional `benchmark` group, and no part of its code was used.

- JOS-3 settings: sitting, nude, PAR = heat production / JOS-3's own basal heat; 1 in the breaks of the exercise. Each model starts from its own neutral state. In a linear phase JOS-3 gets the temperature at the middle of each minute.
- Mapping: trunk core and skin = Pelvis, arms = LArm, legs = LThigh, feet = LFoot.
- Sweat: TIRIG gives the sweat secreted. JOS-3 `Esweat` (W, sum of 17 segments) is only the sweat that evaporates; `Wle` (g/s) is the whole weight loss, including diffusion through the skin and breathing.

| Adult man | Air speed m/s | Measured | TIRIG | JOS-3 |
|---|---|---|---|---|
| Heat: mean skin at 0, 20, 40, 60 min, °C | 0.1 | 33.9 / 34.8 / 35.8 / 36.2 | 33.4 / 34.4 / 35.3 / 35.7 | 34.1 / 35.1 / 36.0 / 36.2 |
| Heat: core rise, °C | 0.1 | 0.08 | 0.14 | 0.28 |
| Cold: forearm / abdomen / foot / thigh, °C | 0.1 | 29.9 / 31.9 / 28.0 / 31.0 | 30.2 / 29.8 / 27.9 / 30.9 | 29.4 / 34.5 / 27.0 / 29.6 |
| Cold: core, °C | 0.1 | 37.2 | 36.8 | 36.9 |
| Cold: metabolic heat, W/m² | 0.1 | 63 | 66 | 81 |
| Exercise, same heat per kg: core rise, °C | 0.5 / 1 / 2.5 | 0.7 | 0.68 / 0.68 / 0.67 | 0.69 / 0.66 / 0.60 |
| Exercise, same watts: core rise, °C | 0.5 / 1 / 2.5 | 0.3 | 0.34 / 0.34 / 0.33 | 0.31 / 0.28 / 0.23 |
| Exercise, same heat per kg: sweat, mL | 0.5 / 1 / 2.5 | 1122 | 574 / 570 / 564 | Esweat 566 / 521 / 443; Wle 742 / 746 / 763 |
| Exercise, same watts: sweat, mL | 0.5 / 1 / 2.5 | 710 | 314 / 311 / 305 | Esweat 294 / 252 / 180; Wle 446 / 451 / 474 |

RMSE, mean absolute error, mean deviation and largest absolute error are in the output of the script and in the README; the raw data are in the folder `validation/results/`.

**Additional validation (adult): Munir 2009.** 15 men, on average 170 cm, 66.6 kg; shorts 0.06 clo, 60 W/m². The temperature measurements are only in a graph in the paper; they will be digitised together with the project owner.

| Phase | Duration (min) | Air °C | Humidity % | Air speed m/s |
|---|---|---|---|---|
| 1 | 30 | 29.4 | 46.8 | 0.09 |
| 2 | 20 | 19.5 | 52.8 | 0.21 |
| 3 | 60 | 29.3 | 47.1 | 0.09 |
| 4 | 20 | 38.9 | 46.7 | 0.22 |
| 5 | 20 | 29.4 | 47.1 | 0.10 |

There is no fixed pass/fail limit for Tests 9-12: report the differences as tables and figures; the project owner judges them.

## 10. References

1. Stolwijk JAJ (1971). A mathematical model of physiological temperature regulation in man. NASA CR-1855.
2. Stolwijk JAJ, Hardy JD (1966). Temperature regulation in man: a theoretical study. Pflügers Arch 291:129-162.
3. Gordon RG, Roemer RB, Horvath SM (1976). IEEE Trans Biomed Eng 23(6):434-444.
4. Munir A, Takada S, Matsushita T (2009). Building and Environment 44:1777-1787.
5. Li B et al. (2017). Applied Ergonomics 59:387-400. *Do not use Table 4: the layer shares are in the wrong columns.*
6. Nomoto A et al. (2020). Jpn Archit Rev 3(1). DOI 10.1002/2475-8876.12124
7. Inoue Y et al. (2009). J Physiol Anthropol 28(3):137-144.
8. Inoue Y et al. (2006). Eur J Appl Physiol 96:397-403.
9. Leites GT et al. (2016). Eur J Appl Physiol 116(7):1411-1419.
10. Shibasaki M et al. (1999). Acta Physiol Scand 167:105-110.
11. Notley SR et al. (2020). Med Sci Sports Exerc 52:2412. Review of thermoregulation in children.
12. Schofield (1985), in the form given in the FAO/WHO/UNU (2004) report: basal metabolism equations.
13. Lund CC, Browder NC (1944). Surg Gynecol Obstet 79:352-358.
14. Jensen RK (1986). J Biomech 19(5):359-368. *Not available to us yet; for the segment masses of children.*
15. Bynum GD et al. (1978). Am J Physiol 235(5):R228-R236. DOI 10.1152/ajpregu.1978.235.5.R228
16. Armstrong LE et al. (1986). Phys Sportsmed 14(3):73-81. DOI 10.1080/00913847.1986.11709011
17. Charkoudian N (2010). J Appl Physiol 109(4):1221-1228. DOI 10.1152/japplphysiol.00298.2010
18. Du Bois D, Du Bois EF (1916). Arch Intern Med 17:863-871. Surface area equation.
19. Bue G et al. (2015). ICES 2015, NASA 20150004602. Only for the latent heat of water.
20. Takahashi Y et al. (2021). Energy Build 231:110575. DOI 10.1016/j.enbuild.2020.110575. Only for the model comparison.
21. Gagnon D, Jay O, Kenny GP (2013). J Physiol 591(11):2925-2935. DOI 10.1113/jphysiol.2012.248823. Independent validation, Test 12.
22. Ramanathan NL (1964). J Appl Physiol 19(3):531-533. DOI 10.1152/jappl.1964.19.3.531. Mean skin temperature weights, Test 12.
23. ASHRAE Handbook: Fundamentals, chapter on thermal comfort. Evaporation by breathing, Test 12.
