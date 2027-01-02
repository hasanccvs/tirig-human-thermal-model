# Changelog

All notable changes to TIRIG are listed here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project intends to follow
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

No release has been tagged yet. The program reports itself as version 0.1.0, and everything below
will be part of that first release. Dates are the days of the commits.

## [Unreleased]

### Added

- 25-node thermal model of men, women and children aged 6 to 12, with five clothing ensembles,
  validation scripts, a desktop interface in English and Turkish, and export as PNG, SVG, GIF, CSV
  and study files (2026-12-27).
- Warning when core temperature, sweating or skin blood flow passes a physiological limit. The
  result itself is never changed (2026-12-27).
- Example studies, usage GIFs, references and known limits in both READMEs (2026-12-27).
- Activity type, rest or exercise, which decides where heat above basal is produced. It is part of
  scenarios, study files and the interface (2027-01-01).
- Model comparison with JOS-3 for the adult experiments. This is not a validation (2027-01-01).
- Independent validation of exercise against Gagnon 2013 in seven conditions (2027-01-02).
- English version of the model description, `docs/MODEL.en.md` (2027-01-02).
- Description of the Python interface in both READMEs (2027-01-02).
- Two example notebooks in `examples/notebooks` (2027-01-02).
- Largest absolute error in the JOS-3 comparison (2027-01-02).
- Convergence study of the solver tolerance (2027-01-02).
- Tests on GitHub Actions, this changelog and a contributing guide (2027-01-02).

### Changed

- New studies in the interface start at rest. Resting heat follows each region's share of basal
  heat instead of the cycling pattern, and the head gets none of it. **Results at rest differ from
  earlier versions.** The Python default is still exercise, and study files without an activity type
  open as exercise, so their results stay the same (2027-01-01).
- The air temperature range covered by the tests is stated as 17 to 48 °C (2026-12-27).
- Runs of children are labelled girl or boy on screen, in figures and in file names (2026-12-27).
- "About half of the measured sweat" now refers to the Leites 2016 experiment only, with an
  explanation (2027-01-02).

### Fixed

- Two units that stayed in English in the Turkish coefficient table (2026-12-27).
- Chart axes are empty until the first calculation (2026-12-27).
- Stray commas in the README equation (2026-12-27).
- Sweat in the Gagnon 2013 comparison is averaged over the whole 90 minutes and includes breathing,
  as in the paper. The comparison first used 30 to 90 minutes (2027-01-02).

[Unreleased]: https://github.com/hasanccvs/tirig-human-thermal-model/commits/main
