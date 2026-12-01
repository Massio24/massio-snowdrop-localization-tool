# Massio Snowdrop Localization Tool

**Version 0.6.2 Alpha** · Converter engine 0.2.2 · Massio Localizations

An unofficial Python toolkit for working with localization files used by the Snowdrop engine. Currently tested with **Avatar: Frontiers of Pandora v2.7**. The GUI supports Ukrainian and English, with immediate switching and a saved language preference.

![Massio Snowdrop Localization Tool logo](massio_logo.png)

## Features

- Bilingual Ukrainian/English GUI with persistent language preference.
- Branded Windows window and taskbar icons.
- PO export with 14 target-language metadata options and an independently saved preference. This does not translate game text or guarantee in-game font or language compatibility.
- Automatic output filenames that preserve manually entered paths.
- Local Ctrl+A/C/V/X shortcuts and bilingual right-click menus in text widgets, with read-only protection for conflict previews and logs.
- Inspect and round-trip verify supported LOCPACKBIN formats (types 6 and 7), with SHA-256 reporting.
- Export English source texts to gettext PO files for editing in Poedit.
- Build new LOCPACKBIN files from approved PO translations, skipping fuzzy entries.
- Bidirectional subtitle synchronization when IDs, original text and metadata match.
- Interactive conflict review, custom translation entry, tag validation, backups and JSON reports.
- Translation progress statistics for individual PO files.

## Getting started (Windows)

Requires Python 3.10+ with Tkinter. Windows 11 / Python 3.13.17 was used for manual testing. No third-party Python packages are required. Poedit is optional for editing PO files.

Create a separate local project folder, with these subfolders:

```text
MyLocalizationProject/
  01_Original_EN/    # your own extracted English originals
  03_Converter/      # the files from this repository
  04_PO_Files/       # working translations
  06_Backups/        # backups
  07_Testing/        # generated files and reports
```

Place the repository files in `03_Converter`, then run `start_gui.bat`. You can also launch from CMD using `py -3 -X utf8 massio_gui.py`. Select your project folder in the GUI and check the paths before running an operation. Export a clean PO, translate in Poedit, save and close it, then build a new LOCPACKBIN using the corresponding original. Verify the generated file before testing it in the game. This tool does not extract game archives or install mods automatically.

For synchronization, first run a preview, then create new PO copies. Review conflicts and verify the resulting files before replacing working copies. Keep backups. Use only game resources you are entitled to use.

## Documentation / Документація

- [v0.6.2 — bilingual guide](README_V062.txt) (current version)
- [v0.6.1 — corrections](README_V061.txt) (historical)
- [v0.6.0 — branding and multilingual export](README_V06.txt) (historical)
- [v0.5.0 — bilingual guide](README_V05.txt) (historical)
- [v0.4.0 — Ukrainian guide](README_V04_UK.txt) (historical; core workflow reference)
- [v0.3.0 — GUI guide](README_GUI_UK.txt) (historical)
- [v0.2.0 — CLI guide](README_UK.txt) (historical)

Older guides describe earlier versions and may contain superseded testing notes.

## Testing and limitations

The main v0.4.0 manual workflow passed ten planned checks on Windows 11, including conflict resolution, custom translations, preserving different translations, rejection of an unexpected tag, byte-identical backups and a subtitle build of 65,565 records with a successful round trip. The final SHA-256 matched a previously game-tested build. The v0.5.0 manual workflow passed ten planned checks on Windows 11 on 1 December 2026: launch, English UI, project paths, language switching, preference persistence, synchronization preview, PO statistics, original-file verification, conflict resolution and subtitle build with round-trip verification. The resulting 65,565-record subtitle file (65,043 nonempty) had SHA-256 `f386e115a06f7551ad4ef2f1c9d7da51b86e98e93916014f812bbdf420e3e65d`, matching the previously game-tested v0.4.0 build. The v0.5.0 output was not separately tested in the game; backups were not independently rechecked in this session. These checks are not a guarantee of compatibility with other games, game updates or DLC.

The v0.6.0 workflow passed 11 of 12 functional checks on Windows; the Windows system icon issue was corrected in v0.6.1. All eight planned v0.6.1 checks passed, including taskbar/title-bar icons, PO project metadata, automatic and manual output naming, singular confirmation wording and build verification. For v0.6.2, seven of eight planned Windows checks passed (launch, Ukrainian and English keyboard shortcuts, Ukrainian and English context menus, read-only conflict fields, and subtitle build/verification). The Polish keyboard layout check was skipped because it was not installed. No failures were reported among the executed v0.6.2 checks. The final output again contained 65,565 records (65,043 nonempty), with three changed translations, round-trip OK and the same SHA-256 as above. The new build was not separately tested in the game. The reported Linux/Xvfb automated test run passed 19 tests in eight separate suites. See the current guide for scope and limitations.

- Some saved reports, technical diagnostics and CLI messages remain Ukrainian; existing logs are not translated retroactively.
- PO target languages affect new catalog metadata, not game text. Ukrainian is the default; Polish metadata was also verified in Poedit.
- Physical Windows shortcuts were confirmed with Ukrainian and English layouts; Polish and other layouts remain unverified. Native file dialogs and language dropdowns are unchanged.
- Always check the output path and match the original LOCPACKBIN with its corresponding PO.
- Alpha software: use test copies; never overwrite your only working files.
- Intentionally different translations may appear as conflicts again on the next synchronization.
- Tag validation is limited; it does not guarantee linguistic quality or correct timing.
- PO support is limited to the supported UTF-8 singular-entry format with context IDs; plurals are not supported.
- The GUI requires Python and Tkinter; no standalone EXE is included.
- GUI tests need a graphical desktop. Run each test suite separately, because combined GUI test execution has previously hung.

```bat
py -3 -m unittest -v test_sync
py -3 -m unittest -v test_gui
py -3 -m unittest -v test_review
py -3 -m unittest -v test_i18n
py -3 -m unittest -v test_gui_en
py -3 -m unittest -v test_v06
py -3 -m unittest -v test_v061
py -3 -m unittest -v test_v062
```

## Українською

Massio Snowdrop Localization Tool — неофіційна програма для роботи з файлами локалізації Snowdrop, створена в межах Massio Localizations. Версія 0.6.2 Alpha має український та англійський інтерфейс, фірмову іконку Windows, експорт PO з метаданими 14 мов, автоматичне іменування, синхронізацію, менеджер конфліктів, статистику, гарячі клавіші та двомовне контекстне меню. На Windows 11 пройдено сім із восьми запланованих перевірок v0.6.2; польську розкладку не тестували. Контрольна збірка субтитрів Avatar: Frontiers of Pandora v2.7 містить 65 565 записів (65 043 непорожні), round-trip OK, SHA-256 збігається з раніше перевіреною в грі збіркою v0.4.0. Окремого нового запуску гри не проводили. Програма потребує Python і Tkinter; EXE ще немає. Докладніше — в актуальній інструкції вище.

## Disclaimer and license status

This independent project is not affiliated with or endorsed by Ubisoft. No original game assets, third-party translations, or mod-loader binaries are distributed here. The project is currently in private pre-release preparation.

## License / Ліцензія

Copyright © 2026 Massio Localizations. The Software is licensed under the **Massio Localizations Software License 1.0 (MLSL-1.0)**, a custom source-available license, not an OSI-approved open-source license.

- Free non-commercial use and personal modifications are permitted.
- Sale of the Software and use for paid localizations or other commercial activities require prior written permission.
- Distribution of modified versions requires prior written permission, subject to the GitHub platform terms.
- Voluntary donations for freely accessible localizations are permitted under the conditions of the license.

Read the full [English license](LICENSE) and [Ukrainian version](LICENSE.uk.md). The full license terms apply.

Програма поширюється за власною ліцензією Massio Localizations Software License 1.0: безкоштовне некомерційне використання, добровільні пожертви за безкоштовні локалізації та модифікації для власних потреб дозволено. Поширення змінених версій, продаж і комерційне використання потребують попереднього письмового дозволу з урахуванням умов GitHub. Докладніше — в [українській версії ліцензії](LICENSE.uk.md).
