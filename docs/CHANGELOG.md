# pyLIBS Changelog

------------------------------------------------------------

## 1.4.1 — 2026-12-19

### Bug fixes

- Corrected Main Database trace search filtering, ranking, visible-range handling and per-ion line limits.
- Started with no active template while preserving explicit template loading and session restoration.
- Improved file chooser ownership and focus across GTK and Tk dialogs.
- Refreshed the spectrum plot before minimizing Search and Fit windows after successful operations.
- Adjusted Saha-Boltzmann window sizing so both diagnostics buttons remain visible.

------------------------------------------------------------

## 1.4.0 — 2026-11-16

### What's New

- Added sparse AsLS and airPLS baseline removal with configurable parameters, preview, optional negative-intensity clipping, and reusable processing for individual and batch spectra.
- Added Baseline Removal to Signal Processing and Baseline correction to Batch Operations, with `_baseline_corrected` output files.
- Improved Batch Operations layout, including the 15-point gap between Baseline correction and Time-Resolved Spectra.
- Standardized the user-facing terminology to **Self-absorption compensation** and **IRSAC**.
- Updated the self-absorption compensation mode order and default to **Stark where available, else IRSAC (recommended)**.

------------------------------------------------------------

## 1.3.1 — 2026-11-12

### Maintenance release

This maintenance release incorporates the fixes merged through PR #3, including improvements to wavelength calibration and line tracing, corrections to Stark handling, and fixes across IRSAC and related analysis workflows.

## 1.3.0 — 2026-11-01

### What's New in pyLIBS 1.3.0

- Added a modern GUI with an improved icon system and classic theme option.
- Added multi-monitor window positioning and saved window layouts.
- Added LTE and plasma diagnostics, Monte Carlo uncertainty estimation, and outlier and spectral-line influence diagnostics.
- Added the IRSAC2 self-absorption workflow with uncertainty and safety checks.
- Added session save and restore.
- Expanded analysis reports and CSV/XLSX exports.
- Preserved existing spectrum import and analysis capabilities, including Andor SIF, Aryelle, and time-resolved spectra.
- Updated the application version and release metadata.

------------------------------------------------------------

## 1.2.1 — 2026-10-26

### What's New in pyLIBS 1.2.1

- Added native support for **LTB ARYELLE (.ary)** spectrum files.
- ARYELLE spectra can now be imported directly into pyLIBS.
- Added batch conversion from ARYELLE files to ASCII spectra.
- Improved the layout of the Batch Operations window.
- Minor fixes and improvements.

------------------------------------------------------------

## 1.2.0 — 2026-10-26

### What's New

- **Time-Resolved Spectra:** Added the capability to generate time-resolved LIBS spectral files by subtracting spectra acquired at different delays, following Grifoni et al. (2014).
- **Bug fixes:** Various bug fixes and GUI improvements.

### Reference

Grifoni, E., Legnaioli, S., Lezzerini, M., Lorenzetti, G., Pagnotta, S., and Palleschi, V. (2014). *Extracting Time-Resolved Information from Time-Integrated Laser-Induced Breakdown Spectra*. Journal of Spectroscopy, 2014, Article ID 849310.

https://doi.org/10.1155/2014/849310

------------------------------------------------------------

## Unreleased

### Added

- Added a dedicated mercury-lamp wavelength calibration window for measuring a reference-line offset, applying it temporarily and saving instrument-specific calibration profiles.
- `Trace Lines` can now use either the persistent analytical-line library or the complete element database across the detector windows that were actually acquired. Peak-filtered assignment creates usable fit rows even for elements absent from the persistent list.
- Right-clicking the main spectrum now restores the original full-scale view.

### Fixed

- `Clear Graph` now removes stale fitted lines and Saha-Boltzmann state while preserving the persistent analytical-line library for the next measurement.
- Global wavelength shifts and saved calibration profiles are now applied consistently during peak identification without changing the assigned NIST transition wavelength.
- Historical IRSAC selections are migrated to the single visible IRSAC2 workflow, and Aki filtering is shared consistently by its line adapter.
- Corrected the historical `Stark.db` conversion from HWHM in nm to FWHM in the active wavelength unit, including the Fe I 4260.4702 Angstrom entry that was ten times too small.

### Changed

- The OPC window now accepts nominal compositions as either `Mass %` or `Number %`. Mass input is converted internally to Number % with database atomic masses before the unchanged Palleschi OPC ratio is evaluated.
- Authoritative Voigt fitting now defaults to Palleschi's local-linear baseline. The optional BIC comparison is diagnostic only and never replaces Palleschi areas with a constant-baseline result.
- Only explicitly selected analytical lines enter the quantitative multi-Voigt model. Residual neighbouring peaks are no longer inserted automatically and must be selected deliberately before refitting.
- Added `File > Load independent windows...`: detector windows can now remain analytically separate, with no interpolation or cross-fade in overlaps. Voigt fitting selects one real window per line group, honours the `Active Spectra` choice in overlaps and rejects groups that would bridge windows.
- Saha-Boltzmann, ordinary Boltzmann, IRSAC observations and their diagnostic points now use the assigned NIST transition wavelength for the radiometric ordinate and Apply After response lookup; the observed Voigt center is retained only for peak localization, coverage and fit diagnostics.
- Boltzmann, Saha-Boltzmann, CF-LIBS, OPC and theoretical synthesis now share the radiometric ordinate `ln[5.0341166e15 * Icorr * lambda_nm / abs(Aki*gk)]`; the theoretical and OPC paths use its exact inverse.
- `pyLIBS.ini` now stores option groups as INI sections instead of `//` comment separators, while still reading legacy files.
- The Help > Manual command now opens `docs/pyLIBS_Manual.pdf` through the system PDF viewer and shows a clear warning if the file is missing or cannot be opened.
- Voigt line fitting now requires exactly as many spectrum points as free model parameters, and it keeps expanding the current X window by 50% until that condition is met.
- Added View menu commands to save and load window positions for the main window, fit windows, Trace, Template, Saha-Boltzmann, Show SA, and CF-LIBS.
- Saha-Boltzmann now builds and plots fitted template-line points with session electron-density input, Unit27 temperature iteration, and safe Apply After response correction.
- Saha-Boltzmann mean temperature can exclude/include individual elements without changing their fitted temperatures.
- Saha-Boltzmann now auto-excludes out-of-range element temperatures and redraws fixed-temperature intercept-only fit lines.
- Saha-Boltzmann fixed-temperature fit lines now span the full usable plot x-range.
- Saha-Boltzmann now computes automatically on window open and applies plot margins.
- Added a Single Fit command and toolbar button for fitting only the currently visible template lines.
- Added the first auto-populated CF-LIBS analysis window with fixed-temperature Boltzmann plots and concentration output.
- CF-LIBS results table was simplified and can now be saved as a text report.
- CF-LIBS reports now export a complete HTML/text analysis report with spectrum metadata, a spectrum PNG, response-normalization details, template contents, H-alpha information, Saha-Boltzmann temperatures, plasma parameters, and final concentrations.
- CF-LIBS concentration display and reports now show normalized Number % and Mass % values instead of raw concentration fractions.
- CF-LIBS reports are now generated through a single Report Preview window with Save and Close actions, and no longer include the H-alpha electron-density formula/source field.
- CF-LIBS Show Report now opens temporary HTML reports in the system default HTML viewer and falls back to source preview if the viewer cannot be launched.
- Saha-Boltzmann and CF-LIBS plots now support LIBS++-style Shift-click analytical point exclusion/reactivation using the sign of template Aki.
- CF-LIBS includes Palleschi's One Point Calibration on nominal number percentages and saves wavelength-dependent `.opc` response calibration files. OPC number references remain separate from the mass percentages stored by Standard Correction in `.STD` files.
- Manual Fit now stores residuals after a successful Voigt fit and shows them in a single compact LIBS++-style Residuals plot window on request.
- Manual Fit and Automatic Fit no longer show the legacy Expand button.
- Voigt fitting now automatically expands the current X window by 50% and retries when too few spectrum points are available.
- Spectrum open dialogs now use a shared filter list with lowercase/uppercase extensions for TXT, DAT, ROH, TRT, MCH, JND, ASC, and CSV files.
- Toolbar buttons now use the newly supplied PNG icons for Clear, Active Spectra, templates, H-alpha, and fit actions.
- Remaining Italian user-visible messages in dialogs and status text were translated to English.
- File > Save with Labels now exports the main spectrum as CSV with nearest-point template identification labels.
- Batch Average now loads saved average and optional standard-deviation spectra into the comparison view after saving.
- Drop-down menus now show and activate LIBS++-style keyboard accelerators and small menu icons where matching pyLIBS icons are available.

------------------------------------------------------------

## v8.18

### Added

- Git repository
- AGENTS.md
- project documentation
- TODO list
- architecture documentation
- project state

### Fixed

- legacy pyLIBS.ini positional parsing
- GridX persistence
- GridY persistence
- LogX persistence
- LogY persistence
- background color persistence

### Internal

- Codex development workflow introduced

------------------------------------------------------------

Future releases should be added at the top of this file.
