MASSIO SNOWDROP LOCALIZATION TOOL 0.6.1 ALPHA
Massio Localizations • converter engine 0.2.2 • 1 December 2026

УКРАЇНСЬКА

Оновлення v0.6.1 виправляє механізм системної іконки Windows і
оновлює Project-Id-Version нового PO. Інші можливості v0.6.0 збережено.

1. Закрийте програму, збережіть копію 03_Converter у 06_Backups
   (03_Converter_v0.6.0), розпакуйте весь архів у 03_Converter із
   заміною старих файлів програми. Не чіпайте оригінали гри та робочі PO.
   Запустіть start_gui.bat. Потрібні Python 3.10+ та Tkinter.
2. До створення Tk-вікна у Windows встановлюється власний AppUserModelID.
   Системна іконка задається через iconphoto з PNG 16/32/48/64 px;
   резервний ICO містить 7 розмірів із 32-бітними DIB-зображеннями.
   PNG-іконка більше не замінюється ICO після успішного завантаження.
   Якщо обидва способи не працюють, журнал містить попередження.
   Цей механізм ще потребує перевірки в Windows; закріплена іконка
   Python може залишатися окремо. EXE ще не входить до архіву.
3. Нові каталоги PO отримують Project-Id-Version: Massio Snowdrop
   Localization Tool 0.6.1. Мова й тексти не змінюються; старі PO
   не переписуються. Алгоритми читання, конвертації та синхронізації
   не змінено. Версію рушія підвищено тільки через метадані експорту.
4. У Linux пройдено 13 тестів у семи окремих наборах; перевірено
   14 мовних заголовків, автоматичне іменування Build і фактичний текст
   англійського діалогу підтвердження. Windows API перевірено імітацією,
   не в реальній Windows. Контрольна збірка на оригіналі субтитрів
   Avatar v2.7 з трьома тестовими перекладами має 65 565 записів,
   65 043 непорожні; round-trip OK; SHA-256:
   f386e115a06f7551ad4ef2f1c9d7da51b86e98e93916014f812bbdf420e3e65d
5. Windows-перевірки: значок у заголовку та на панелі завдань; новий
   заголовок PO в Poedit; автоматичне ім'я Build та збереження ручного
   шляху; Save 1 decision; контрольний Build/Verify. v0.6.1 ще не
   тестувалася в грі. Звіти та частина діагностики можуть лишатися UA.
6. Alpha; ліцензія MLSL-1.0 у приватному GitHub-репозиторії.

ENGLISH

v0.6.1 corrects the window-icon implementation and PO project metadata.
Close the app, back up 03_Converter under 06_Backups, extract all files
into 03_Converter and run start_gui.bat. Do not overwrite game originals
or working PO catalogs. Python 3.10+ with Tkinter is required.

Windows AppUserModelID is set before creating Tk. The window uses
multi-size PNG iconphoto (16/32/48/64 px), with an uncompressed DIB ICO
fallback. A successful photo icon is not replaced by an ICO. Branding
failures are reported in the startup log. Native Windows title-bar and
taskbar appearance require manual validation; pinned Python shortcuts
may remain separate. No standalone EXE is included yet.

New PO headers use Project-Id-Version: Massio Snowdrop Localization Tool
0.6.1. Existing PO catalogs are untouched. The converter version is
0.2.2 because export metadata changed; conversion algorithms are intact.

Linux: 13 tests passed in seven separate suites, including 14 target
headers, Build auto-name/manual-name behavior, actual English confirmation
text, and mocked Windows API/ICO fallback. A real Windows test is pending.
A three-translation build from actual Avatar v2.7 subtitle data had
65,565 records, 65,043 nonempty; round-trip OK; SHA-256 matched the
previous game-tested result. No fresh in-game test of v0.6.1 was run.

Check Windows window/taskbar icons, PO project header, Build auto naming,
manual output preservation, singular decision confirmation and Build/Verify.
Alpha software: retain backups. Some reports and diagnostics remain UA.
Project license MLSL-1.0 is in the private GitHub repository.

TESTS (run separately; GUI suites need a graphical desktop):
py -3 -m unittest -v test_sync
py -3 -m unittest -v test_review
py -3 -m unittest -v test_gui
py -3 -m unittest -v test_gui_en
py -3 -m unittest -v test_i18n
py -3 -m unittest -v test_v06
py -3 -m unittest -v test_v061
