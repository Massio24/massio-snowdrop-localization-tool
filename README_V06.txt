MASSIO SNOWDROP LOCALIZATION TOOL 0.6.0 ALPHA
Massio Localizations • converter engine 0.2.1

УКРАЇНСЬКА

1. Закрийте програму. Зробіть резервну копію папки 03_Converter
   у 06_Backups (наприклад 03_Converter_v0.5.0). Не змінюйте оригінали гри,
   робочі PO та інші папки проєкту. Розпакуйте весь архів у 03_Converter
   із заміною старих файлів програми. Запустіть start_gui.bat.
2. Затверджена іконка MS у заголовку програми (massio_header.png),
   іконка вікна Windows (massio_snowdrop.ico), повнорозмірна іконка
   (massio_snowdrop_icon.png) та банер (massio_logo.png) входять до архіву.
3. На вкладці Експорт PO / Export PO виберіть цільову мову каталогу.
   Доступні uk, en, pl, de, fr, es, it, pt, pt_BR, ro, cs, ja, ko, zh_CN.
   Змінюються лише заголовки Language та Plural-Forms нового PO.
   Англійський оригінал, ID, теги та текст гри не змінюються.
   Це НЕ автоматичний переклад або підтвердження підтримки гри цією мовою.
   Програма працює лише з одниною gettext; записи plural не підтримуються.
4. Мови інтерфейсу та каталогу зберігаються незалежно в settings.json
   (%LOCALAPPDATA%/MassioSnowdrop або ~/.config/MassioSnowdrop на Linux).
   Старі налаштування сумісні; за замовчуванням цільова мова — українська.
5. При зміні оригіналу у вкладках Експорт та Збирання автоматично
   запропонована назва результату оновлюється. Власноруч заданий шлях
   не змінюється. Кнопка Нова назва результату створює нову автопропозицію.
   Завжди перевіряйте шлях; наявні файли не перезаписуються.
6. Виправлено англійське Save 1 decision, перекладено додаткові
   технічні помилки. Збережені звіти, CLI й частина діагностики можуть
   залишатися українською; старий журнал не перекладається заднім числом.
7. Перевірено у Linux: 10 автоматичних тестів у шести окремих наборах,
   усі 14 мовних заголовків; порівняно побайтово дві збірки v0.5/v0.6
   на оригіналі субтитрів Avatar: Frontiers of Pandora v2.7 (65 565 записів,
   65 043 непорожні, три затверджені переклади). SHA-256:
   f386e115a06f7551ad4ef2f1c9d7da51b86e98e93916014f812bbdf420e3e65d
   Round-trip OK. Windows, зокрема значок у заголовку та на панелі
   завдань, і запуск цієї збірки в грі ще не перевірялися.
8. Alpha. Потрібні Python 3.10+ та Tkinter. EXE ще не входить до архіву.
   Ліцензія проєкту MLSL-1.0: див. приватний репозиторій GitHub.

ENGLISH

1. Close the app and back up 03_Converter into 06_Backups. Extract all
   files into 03_Converter, replacing old program files only. Do not
   replace game originals, working PO files, or other project folders.
   Run start_gui.bat. Requires Python 3.10+ with Tkinter.
2. The approved MS icon is displayed in the header. The package also
   contains the Windows ICO, full-size PNG icon and full logo banner.
3. Export PO has a separate target language selector with 14 presets:
   uk, en, pl, de, fr, es, it, pt, pt_BR, ro, cs, ja, ko, zh_CN.
   Only Language and Plural-Forms metadata in new PO catalogs change.
   Source text, IDs and tags remain intact. This is not machine translation
   or proof of game support for those languages. Plural entries remain
   unsupported. CLI example:
   py -3 massio_snowdrop.py export input.locpackbin output.po --language pl
4. Interface and target preferences are saved independently, with
   backward-compatible settings and Ukrainian as the default PO target.
5. Suggested output names follow changed originals on Export and Build.
   Manually selected output paths are retained; New output name explicitly
   regenerates a suggestion. Existing output files are never overwritten.
6. Singular English confirmation and additional diagnostics are fixed.
   Saved reports, CLI and some errors remain Ukrainian; existing logs
   are not translated retroactively.
7. Linux validation: 10 automated tests in six separate suites, 14 catalog
   headers, byte-identical v0.5/v0.6 test builds from actual Avatar subtitle
   data (65,565 records, 65,043 nonempty, 3 approved changes, round-trip OK).
   Windows manual validation and a fresh in-game test are still pending.
8. Alpha software. No standalone executable yet. Project license MLSL-1.0
   is available in the private GitHub repository.

TESTS (run separately; GUI tests need a graphical desktop):
py -3 -m unittest -v test_sync
py -3 -m unittest -v test_review
py -3 -m unittest -v test_gui
py -3 -m unittest -v test_gui_en
py -3 -m unittest -v test_i18n
py -3 -m unittest -v test_v06
