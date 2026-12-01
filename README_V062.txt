MASSIO SNOWDROP LOCALIZATION TOOL 0.6.2 ALPHA
Massio Localizations • converter engine 0.2.2

УКРАЇНСЬКА

1. Закрийте програму, збережіть резервну копію папки 03_Converter
   окремо, розпакуйте весь архів у 03_Converter із заміною старих
   файлів програми. Не змінюйте оригінали гри та робочі PO.
   Запустіть start_gui.bat (Python 3.10+ із Tkinter).
2. Ctrl+A/C/V/X у текстових полях Windows використовують коди
   клавіш, а не лише символи поточної розкладки. Додано також
   відповідність українських символів. Це локальні обробники Tk,
   не глобальне перехоплення клавіатури. Ctrl+Alt/AltGr та звичайне
   введення символів не перехоплюються.
3. Правою кнопкою миші у полях шляхів, журналі та менеджері
   конфліктів можна відкрити контекстне меню:
   Вирізати / Копіювати / Вставити / Видалити / Виділити все.
   Мова меню відповідає мові інтерфейсу. У полях лише для читання
   (оригінал, варіанти перекладу, журнал) доступні тільки копіювання
   виділеного та виділення всього. Поле власного перекладу редагується.
   Правий клік не скидає поточне виділення. У полях шляхів внутрішні
   переноси рядків не вставляються. Нативні діалоги Windows і списки
   вибору мов не змінено.
4. 19 автоматичних тестів у 8 окремих наборах пройдено в Linux/Xvfb.
   Шість нових тестів перевіряють обробку кодів Windows (імітація),
   операції з буфером, меню UA/EN, захист полів і підключення після
   перемикання мови. У Windows 11 пройдено 7 із 8 запланованих перевірок: запуск,
   гарячі клавіші UA/EN, контекстні меню UA/EN, захист полів і
   контрольне збирання. Польську розкладку не тестували.
   Контрольна збірка Avatar v2.7: 65 565 записів, 65 043 непорожні,
   три змінені переклади, round-trip OK, SHA-256:
   f386e115a06f7551ad4ef2f1c9d7da51b86e98e93916014f812bbdf420e3e65d
   Ідентична попереднім контрольним збіркам. Нового запуску гри не було.
5. Рушій 0.2.2, алгоритми конвертації та синхронізації незмінні.
   Нові PO містять Project-Id-Version з версією програми 0.6.2.
   Програма Alpha; частина технічних звітів залишається українською.
   Ліцензія MLSL-1.0 у приватному GitHub-репозиторії. EXE ще немає.

ENGLISH

Close the app, back up 03_Converter separately, extract all archive
files into 03_Converter and run start_gui.bat. Do not overwrite game
originals or working PO catalogs. Python 3.10+ with Tkinter is required.

Ctrl+A/C/V/X in Windows text fields now use virtual-key codes with a
Cyrillic keysym fallback. Only local Tk text widgets are affected; no
global keyboard hook. AltGr and ordinary typing are not intercepted.
Right-click menus (Cut, Copy, Paste, Delete, Select all) follow the
interface language. Logs and conflict source/translation previews are
read-only: only Copy and Select all are available there. The custom
translation field is editable. Path fields reject embedded newlines.
Native file dialogs and language dropdowns are unchanged.

19 automated tests in eight separate suites passed under Linux/Xvfb,
including six new tests covering simulated Windows keycodes, clipboard
operations, both menu languages, read-only protection and UI rebuilding.
Seven of eight planned Windows 11 checks passed: launch, Ukrainian
and English shortcuts and context menus, read-only conflict fields,
and final build verification. Polish keyboard layout was not installed
and was skipped; no failures among executed checks. A real Avatar v2.7 subtitle build matched the
previous SHA-256 (see above); no separate in-game test was performed.
Converter engine 0.2.2 and conversion algorithms are unchanged; new PO
headers reflect app version 0.6.2. Alpha: retain backups. No EXE yet.
License MLSL-1.0 is in the private GitHub repository.

TESTS (run separately; GUI suites need a graphical desktop):
py -3 -m unittest -v test_sync
py -3 -m unittest -v test_review
py -3 -m unittest -v test_gui
py -3 -m unittest -v test_gui_en
py -3 -m unittest -v test_i18n
py -3 -m unittest -v test_v06
py -3 -m unittest -v test_v061
py -3 -m unittest -v test_v062

WINDOWS MANUAL CHECKLIST
1. Launch v0.6.2, verify branding and existing paths.
2. With Ukrainian keyboard layout, Ctrl+A and Ctrl+V replace a test
   output filename; Ctrl+C and Ctrl+X copy and cut. Restore safe path.
3. Repeat with English and Polish layouts (if installed).
4. Right-click a path field; test menu operations in UA and EN.
5. Open a test conflict report: original, standard and closed captions
   allow copying only; custom translation accepts editing and paste.
6. Build a fresh test subtitle file and Verify; compare SHA-256 above.
