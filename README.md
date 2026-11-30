# Massio Snowdrop Localization Tool

**Version 0.4.0 Alpha** · Massio Localizations

An unofficial Python toolkit for working with localization files used by the Snowdrop engine. Currently tested with **Avatar: Frontiers of Pandora v2.7**. The GUI is in Ukrainian; English documentation and a bilingual interface are planned.

## Features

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

- [v0.4.0 — Ukrainian guide](README_V04_UK.txt) (current features and limitations)
- [v0.3.0 — GUI guide](README_GUI_UK.txt) (historical)
- [v0.2.0 — CLI guide](README_UK.txt) (historical)

Older guides describe earlier versions and may contain superseded testing notes.

## Testing and limitations

The main v0.4.0 manual workflow passed ten planned checks on Windows 11, including conflict resolution, custom translations, preserving different translations, rejection of an unexpected tag, byte-identical backups and a subtitle build of 65,565 records with a successful round trip. The final SHA-256 matched a previously game-tested build. These checks are not a guarantee of compatibility with other games, game updates or DLC.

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
```

## Українською

Massio Snowdrop Localization Tool — неофіційна програма для роботи з файлами локалізації Snowdrop, створена в межах Massio Localizations. Підтримує експорт та збирання LOCPACKBIN, PO, синхронізацію субтитрів, інтерактивне вирішення конфліктів і статистику. Поточна версія 0.4.0 Alpha протестована на Avatar: Frontiers of Pandora v2.7. Докладні інструкції наведено у файлах вище.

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
