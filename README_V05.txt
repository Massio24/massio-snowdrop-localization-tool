MASSIO SNOWDROP LOCALIZATION TOOL 0.5.0 ALPHA
Massio Localizations

УКРАЇНСЬКА

1. Закрийте попередню версію. Створіть копію 03_Converter у 06_Backups.
2. Розпакуйте архів у 03_Converter та запустіть start_gui.bat.
3. У верхньому правому куті виберіть Українська або English. Інтерфейс
   перемикається без перезапуску; вибрані шляхи, вкладка та журнал
   зберігаються. Під час операції перемикач вимкнено.
4. Мова зберігається у %LOCALAPPDATA%\MassioSnowdrop\settings.json
   (на Linux: ~/.config/MassioSnowdrop/settings.json, якщо LOCALAPPDATA
   не визначено). Якщо файл налаштувань відсутній або некоректний,
   програма використовує українську. Налаштування не містять перекладів.
5. В англійському режимі перекладено вкладки, кнопки, основні повідомлення,
   статистику, менеджер конфліктів і показ основних звітів. Збережені
   TXT/JSON звіти, деякі технічні помилки й CLI можуть залишатися
   українською. Раніше відкритий журнал не перекладається заднім числом.
6. Мова інтерфейсу не змінює дані PO. Експортовані PO, як і раніше,
   мають український заголовок Language/Plural-Forms. Для інших мов
   налаштуйте мову каталогу у Poedit. Підтримка множин відсутня.
7. Ядро конвертера, синхронізації й рішень конфліктів не змінено.
   Рішення залишити переклади різними ще не запам'ятовуються між
   незалежними синхронізаціями. EXE ще не створено.
8. Перевірено автоматично у Linux; 10 запланованих ручних перевірок
   у Windows 11 пройдено 01.12.2026. Див. README.md щодо обмежень.
   Інструкція щодо функцій v0.4 — README_V04_UK.txt.

ENGLISH

1. Close the previous version and back up your 03_Converter directory.
2. Extract into 03_Converter, then run start_gui.bat. Requires Python
   3.10+ and Tkinter; no external Python packages are needed.
3. Select English in the language selector at the upper right. Switching
   is immediate; form paths, the current tab and the existing log are
   retained. Language switching is disabled while an operation runs.
4. The preference is stored in %LOCALAPPDATA%\MassioSnowdrop\settings.json
   (Linux fallback: ~/.config/MassioSnowdrop/settings.json).
   Ukrainian is the default when preferences are missing or invalid.
5. English covers the tabs, buttons, main messages, progress statistics,
   conflict manager and primary report views. Saved TXT/JSON reports,
   some technical diagnostics and the underlying CLI may remain Ukrainian.
   Existing log contents are not retroactively translated.
6. UI language does not alter game or PO text. Exported PO headers still
   specify Ukrainian Language/Plural-Forms; set your target catalog
   language in Poedit for other languages. Plural entries are unsupported.
7. Converter, synchronization and conflict resolution engines are unchanged.
   Deliberately different translations may reappear as conflicts in later
   synchronizations. No standalone executable is included yet.
8. Automated tests passed on Linux with a virtual display. Ten planned
   manual Windows 11 checks passed on 1 December 2026. See README.md
   for limitations. This is alpha software; use copies and backups.

TESTS — run separately (GUI tests require a graphical display):
py -3 -m unittest -v test_sync
py -3 -m unittest -v test_gui
py -3 -m unittest -v test_review
py -3 -m unittest -v test_i18n
py -3 -m unittest -v test_gui_en
