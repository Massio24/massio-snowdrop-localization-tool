"""GUI translations and local language preference. Core reports remain unchanged."""
import json
import os
from target_languages import LANGUAGES
from pathlib import Path

EN = {'Вирізати':'Cut', 'Копіювати':'Copy', 'Вставити':'Paste',
 'Видалити':'Delete', 'Виділити все':'Select all',
 'Готово до роботи': 'Ready',
 'Попередження оформлення: ': 'Branding warning: ',
 'Localization Tool  v0.6.2 Alpha  •  рушій 0.2.2  •  Massio Localizations': 'Localization Tool  v0.6.2 '
                                                                             'Alpha  •  engine 0.2.2  •  '
                                                                             'Massio Localizations',
 'Папка проєкту': 'Project folder',
 'Обрати…': 'Browse…',
 'Завантажити шляхи': 'Load paths',
 'Синхронізація': 'Synchronization',
 'Два англійські оригінали та їхні PO. Вихідні копії — у новій папці.': 'Two English originals and their PO '
                                                                        'files. Output copies go into a new '
                                                                        'folder.',
 'Оригінал: звичайні': 'Original: standard',
 'Оригінал: розширені': 'Original: closed captions',
 'PO: звичайні': 'PO: standard',
 'PO: розширені': 'PO: closed captions',
 'Папка для результатів': 'Output folder',
 'Попередній аналіз': 'Preview synchronization',
 'Створити нові PO': 'Create new PO files',
 'Вхідні PO не перезаписуються.': 'Input PO files are not overwritten.',
 'Перевірка': 'Verification',
 'Перевірка формату, round-trip та SHA-256.': 'Check format, round-trip and SHA-256.',
 'Файл LOCPACKBIN': 'LOCPACKBIN file',
 'Експорт PO': 'Export PO',
 'Створення чистого PO з англійського оригіналу.': 'Create a clean PO from the English original.',
 'Оригінал LOCPACKBIN': 'Original LOCPACKBIN',
 'Новий PO-файл': 'New PO file',
 'Збирання': 'Build',
 'Збирання LOCPACKBIN із затверджених перекладів; fuzzy пропускаються.': 'Build LOCPACKBIN from approved '
                                                                         'translations; fuzzy entries are '
                                                                         'skipped.',
 'Переклад PO': 'Translation PO',
 'Новий LOCPACKBIN': 'New LOCPACKBIN',
 'Перевірити': 'Verify',
 'Експортувати': 'Export',
 'Зібрати файл': 'Build file',
 'Нова назва результату': 'New output name',
 'Звіти та конфлікти': 'Reports & conflicts',
 'Перегляд звітів та ручне вирішення конфліктів затверджених перекладів.': 'View reports and resolve '
                                                                           'conflicts between approved '
                                                                           'translations.',
 'Папку звіту ще не вибрано': 'No report folder selected',
 'Відкрити папку звіту…': 'Open report folder…',
 'Статистика': 'Statistics',
 'Конфлікти': 'Conflicts',
 'Автоматичні перенесення': 'Automatic transfers',
 'Вирішити конфлікти…': 'Resolve conflicts…',
 'Прогрес PO': 'PO progress',
 'Статистика за англійським оригіналом: затверджені, чернетки, порожні та помилки.': 'Statistics against the '
                                                                                     'English original: '
                                                                                     'approved, fuzzy, empty '
                                                                                     'and invalid entries.',
 'Розрахувати прогрес': 'Calculate progress',
 'Журнал виконання / перегляд звітів': 'Execution log / report viewer',
 'Папка результату': 'Output folder',
 'Копіювати журнал': 'Copy log',
 'Очистити': 'Clear',
 'Усі файли': 'All files',
 'Файли ': 'Files ',
 'Заповніть усі поля вхідних файлів.': 'Fill in all input file fields.',
 'Вкажіть шлях результату.': 'Specify an output path.',
 'Оберіть наявну папку для результатів.': 'Choose an existing output folder.',
 'Підтвердження': 'Confirmation',
 'Папка результату не існує.': 'The output folder does not exist.',
 'Результат уже існує. Оберіть нову назву.': 'Output already exists. Choose a new name.',
 'Перевірка шляхів': 'Path validation',
 'Виконується…': 'Running…',
 'Виконується: ': 'Running: ',
 '(немає повідомлень)': '(no messages)',
 'Виконано успішно': 'Completed successfully',
 'Помилка — див. журнал': 'Error — see log',
 'Звіт': 'Report',
 'Спочатку виконайте синхронізацію або оберіть папку звіту.': 'Run synchronization or select a report folder '
                                                              'first.',
 'Спочатку оберіть папку звіту.': 'Select a report folder first.',
 'Звичайні → розширені': 'Standard → closed captions',
 'Розширені → звичайні': 'Closed captions → standard',
 'Показано перші 1000; повний перелік у sync_report.json.': 'Showing the first 1000; see sync_report.json '
                                                            'for the full list.',
 'Показник консервативний: незмінені назви й терміни не зараховуються як перекладені.': 'Conservative count: '
                                                                                        'unchanged names and '
                                                                                        'terms are not '
                                                                                        'counted as '
                                                                                        'translated.',
 'Статистику розраховано': 'Statistics calculated',
 'Спочатку оберіть звіт режиму apply.': 'Select an apply-mode report first.',
 'Немає конфліктів двох затверджених коректних перекладів. Інші проблеми перегляньте у звіті та Poedit.': 'No '
                                                                                                          'conflicts '
                                                                                                          'between '
                                                                                                          'valid '
                                                                                                          'approved '
                                                                                                          'translations. '
                                                                                                          'See '
                                                                                                          'the '
                                                                                                          'report '
                                                                                                          'and '
                                                                                                          'Poedit '
                                                                                                          'for '
                                                                                                          'other '
                                                                                                          'issues.',
 'Результат': 'Result',
 'Ще немає успішного результату.': 'No successful output yet.',
 'Папка': 'Folder',
 'Виконання': 'Operation in progress',
 'Операція ще виконується. Закрийте вікно після завершення.': 'An operation is running. Close the window '
                                                              'after it finishes.',
 'Massio • Менеджер конфліктів': 'Massio • Conflict manager',
 'Вирішення конфліктів': 'Resolve conflicts',
 'Англійський оригінал': 'English original',
 'Звичайні субтитри': 'Standard subtitles',
 'Розширені субтитри': 'Closed captions',
 'Обрати звичайні': 'Choose standard',
 'Обрати розширені': 'Choose closed captions',
 'Залишити різними': 'Keep different',
 'Пропустити': 'Skip',
 'Власний переклад для обох файлів': 'Custom translation for both files',
 'Підтвердити власний переклад': 'Confirm custom translation',
 '← Попередній': '← Previous',
 'Наступний →': 'Next →',
 'Зберегти нові PO…': 'Save new PO files…',
 'звичайні': 'standard',
 'розширені': 'closed captions',
 'власний': 'custom',
 'залишити різними': 'keep different',
 'не вирішено': 'unresolved',
 'Переклад': 'Translation',
 'Підтвердьте хоча б одне рішення.': 'Confirm at least one decision.',
 'Рішення збережено': 'Decisions saved',
 'Збереження': 'Save',
 'Закриття': 'Close',
 'Закрити без збереження рішень?': 'Close without saving decisions?',
 'Мова інтерфейсу': 'Interface language',
 'Оберіть операцію. Для синхронізації спочатку запустіть попередній аналіз.\nЗбережіть і закрийте PO у Poedit перед виконанням.\n': 'Choose '
                                                                                                                                    'an '
                                                                                                                                    'operation. '
                                                                                                                                    'Run '
                                                                                                                                    'a '
                                                                                                                                    'preview '
                                                                                                                                    'before '
                                                                                                                                    'synchronizing.\n'
                                                                                                                                    'Save '
                                                                                                                                    'and '
                                                                                                                                    'close '
                                                                                                                                    'PO '
                                                                                                                                    'files '
                                                                                                                                    'in '
                                                                                                                                    'Poedit '
                                                                                                                                    'before '
                                                                                                                                    'running '
                                                                                                                                    'operations.\n',
 'Файл не знайдено:\n': 'File not found:\n',
 'Створити нові PO і резервні копії?\nВхідні файли залишаться без змін.\n\n': 'Create new PO files and '
                                                                              'backups?\n'
                                                                              'Input files will remain '
                                                                              'unchanged.\n'
                                                                              '\n',
 'Перенесення: ': 'Transfers: ',
 ' | режим: ': ' | mode: ',
 'Чернетки fuzzy: ': 'Fuzzy drafts: ',
 'Порожні: ': 'Empty: ',
 'Збігаються з англійським: ': 'Same as English: ',
 'Некоректні: ': 'Invalid: ',
 'Відсутні в PO: ': 'Missing from PO: ',
 'Невідомі ID: ': 'Unknown IDs: ',
 'Затверджено змінених перекладів: ': 'Approved changed translations: ',
 'Рішень: ': 'Decisions: ',
 'Зберегти {n} рішень у нових PO?\nВхідні файли не змінюються.\n{dest}': 'Save {n} decisions in new PO '
                                                                         'files?\n'
                                                                         'Input files are not modified.\n'
                                                                         '{dest}',
 'Збережено рішень: {n}\nЗмінено звичайних: {l}\nЗмінено розширених: {r}\nНерозглянутих: {u}\nРезультат: {dest}': 'Decisions '
                                                                                                                  'saved: '
                                                                                                                  '{n}\n'
                                                                                                                  'Standard '
                                                                                                                  'changed: '
                                                                                                                  '{l}\n'
                                                                                                                  'Closed '
                                                                                                                  'captions '
                                                                                                                  'changed: '
                                                                                                                  '{r}\n'
                                                                                                                  'Unreviewed: '
                                                                                                                  '{u}\n'
                                                                                                                  'Output: '
                                                                                                                  '{dest}',
 'У папці немає повного звіту синхронізації. Оберіть папку sync_apply або sync_preview.': 'The folder does '
                                                                                          'not contain a '
                                                                                          'complete '
                                                                                          'synchronization '
                                                                                          'report. Choose a '
                                                                                          'sync_apply or '
                                                                                          'sync_preview '
                                                                                          'folder.',
 'Захист запису: ': 'Record protection: ',
 'Не вдалося однозначно знайти записи PO.': 'Could not uniquely locate PO entries.',
 'Контроль змін PO не пройдено.': 'PO change verification failed.',
 'Для редагування потрібен звіт режиму apply. Спочатку створіть нові PO.': 'Editing requires an apply-mode '
                                                                           'report. Create new PO files '
                                                                           'first.',
 'Однакові назви PO.': 'PO filenames are identical.',
 'PO змінилися після синхронізації. Створіть новий звіт; старий не можна застосувати.': 'PO files changed '
                                                                                        'after '
                                                                                        'synchronization. '
                                                                                        'Create a new '
                                                                                        'report; the old '
                                                                                        'report cannot be '
                                                                                        'applied.',
 'Англійські оригінали змінилися.': 'English originals have changed.',
 'Потрібні оригінали субтитрів типу 7.': 'Type 7 subtitle originals are required.',
 'Невідоме рішення.': 'Unknown decision.',
 'Переклад не може бути порожнім.': 'Translation cannot be empty.',
 'Некоректний переклад: ': 'Invalid translation: ',
 'Папка результату вже існує.': 'Output folder already exists.',
 'Спочатку підтвердьте хоча б одне рішення.': 'Confirm at least one decision first.',
 'Вхідні PO або звіт змінилися. Відкрийте новий звіт.': 'Input PO files or report changed. Open a new '
                                                        'report.',
 'Оригінали змінилися.': 'Originals have changed.',
 'PO змінилися під час підготовки.': 'PO files changed during preparation.',
 'теги / порядок тегів': 'tags / tag order',
 'плейсхолдери': 'placeholders',
 'нульовий символ': 'null character',
 'довжина UTF-8 понад 65535': 'UTF-8 length exceeds 65535'}

_language = 'uk'
def get_language(): return _language
def set_language(value):
    global _language
    if value not in ('uk','en'): raise ValueError('Unsupported language')
    _language = value
def tr(text): return EN.get(text,text) if _language=='en' else text
def error_text(text):
    if _language!='en': return text
    if text in EN: return EN[text]
    if text.startswith('Некоректний переклад: '):
        return EN['Некоректний переклад: ']+', '.join(EN.get(x,x) for x in text.split(': ',1)[1].split(', '))
    if text.startswith('Захист запису: '): return EN['Захист запису: ']+text.split(': ',1)[1]
    for old,new in (('Непідтримуваний заголовок: ','Unsupported header: '),('Зайві байти після записів: ','Extra bytes after records: '),('Відсутній або повторний msgctxt: ','Missing or duplicate msgctxt: '),('Некоректні лапки PO: рядок ','Invalid PO quoting: line '),('Невідомі ID у PO: ','Unknown IDs in PO: ')):
        if text.startswith(old): return new+text[len(old):]
    m=re.fullmatch(r'Збірку заблоковано: (\d+) проблем\. Файл не створено\.',text)
    if m: return f'Build blocked: {m[1]} issues. No file was created.'
    m=re.fullmatch(r'Запис (\d+): (.*)',text)
    if m: return f'Record {m[1]}: '+error_text(m[2])
    m=re.fullmatch(r'Непідтримуваний PO-синтаксис у рядку (\d+) \(plural тощо\)\.',text)
    if m: return f'Unsupported PO syntax at line {m[1]} (plural, etc.).'
    return text
def preference_path(path=None):
    return Path(path) if path is not None else Path(os.environ.get('LOCALAPPDATA') or Path.home()/'.config')/'MassioSnowdrop'/'settings.json'
def _read_preferences(path=None):
    try:
        data=json.loads(preference_path(path).read_text(encoding='utf-8'))
        return data if isinstance(data,dict) else {}
    except (OSError,ValueError): return {}

def _save_preference(key,value,path=None):
    p=preference_path(path); p.parent.mkdir(parents=True,exist_ok=True)
    data=_read_preferences(path); data[key]=value
    tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(data)+'\n',encoding='utf-8'); tmp.replace(p)

def load_language(path=None):
    value=_read_preferences(path).get('language')
    return value if value in ('uk','en') else 'uk'

def save_language(value,path=None):
    if value not in ('uk','en'): raise ValueError('Unsupported language')
    _save_preference('language',value,path)

def load_target(path=None):
    value=_read_preferences(path).get('target_language')
    return value if isinstance(value,str) and value in LANGUAGES else 'uk'

def save_target(value,path=None):
    if value not in LANGUAGES: raise ValueError('Unsupported target language')
    _save_preference('target_language',value,path)

EN.update({
    'Цільова мова PO': 'PO target language',
    'Змінює лише метадані нового PO, не текст гри.': 'Changes only new PO metadata, not game text.',
    'Налаштування': 'Settings',
    'Непідтримувана цільова мова.': 'Unsupported target language.',
    'Зберегти 1 рішення у нових PO?\nВхідні файли не змінюються.\n{dest}': 'Save 1 decision in new PO files?\nInput files are not modified.\n{dest}',
    'Файл коротший за заголовок.': 'File is shorter than its header.',
    'Неповний заголовок запису': 'Incomplete record header',
    'Текст виходить за межі файла': 'Text extends beyond file boundary',
    'Повторний ID': 'Duplicate ID',
    'Побайтова перевірка не пройшла': 'Byte-for-byte verification failed',
    'Внутрішня перевірка не пройшла.': 'Internal verification failed.',
    'Неповний PO-запис': 'Incomplete PO entry',
    'Потрібні чотири різні вхідні файли.': 'Four distinct input files are required.',
    'PO-файли повинні мати різні назви.': 'PO files must have different names.',
    'Синхронізація призначена для двох файлів субтитрів типу 7.': 'Synchronization requires two type-7 subtitle files.',
    'Вхідні файли змінилися під час аналізу. Збережіть і закрийте Poedit.': 'Input files changed during analysis. Save and close Poedit.',
    'Не вдалося однозначно знайти всі msgstr для зміни.': 'Could not uniquely locate all msgstr fields to update.',
    'Контроль PO після зміни не пройдено.': 'PO verification after modification failed.',
    'msgid не збігається з оригіналом': 'msgid does not match the original',
})

# Translate only generated presentation labels, never source text or translations.
import re
SYNC_LABELS = {
    'Ідентичний непорожній оригінал і метадані':'Identical nonempty original and metadata',
    'Перенесення зліва направо':'Standard to closed captions',
    'Перенесення справа наліво':'Closed captions to standard',
    'Різні непорожні переклади':'Different nonempty translations',
    'Різні оригінали':'Different originals',
    'Оригінал порожній лише з одного боку':'Original empty on one side only',
    'Порожні оригінали з обох боків':'Both originals empty',
    'Пропущено чернетки fuzzy':'Fuzzy drafts skipped',
    'Однаковий переклад із fuzzy':'Matching translation with fuzzy flag',
    'Однакові затверджені переклади':'Matching approved translations',
    'Обидва переклади порожні':'Both translations empty',
    'Відсутній запис PO':'Missing PO entry',
    'Унікальний ID':'Unique ID',
    'Різні службові поля':'Different metadata',
    'Некоректний затверджений переклад':'Invalid approved translation',
    'Порожня ціль із fuzzy':'Empty target with fuzzy flag',
}
REPORT_LINES = {
    'Вхідні файли не змінено.':'Input files were not modified.',
    'Докладні записи: sync_report.json.':'Detailed records: sync_report.json.',
    'Конфлікти вирішуйте вручну в Poedit.':'Review conflicts in the conflict manager or Poedit.',
    'Нові PO створено тільки в режимі --apply.':'New PO files are created only in --apply mode.',
    'Massio Snowdrop — конфлікти та проблеми PO':'Massio Snowdrop — conflicts and PO issues',
    'Не змінено автоматично. Пошук у Poedit за ID або оригіналом.':'Not changed automatically. Search in Poedit by ID or original.',
    'Конфліктів перекладу та інших проблем PO цієї категорії не виявлено.':'No translation conflicts or other PO issues of this category found.',
    'Деталі: None':'Details: none',
    'Деталі: додаткових відомостей немає':'Details: none',
}

def display_core(text, kind):
    """English presentation of known success/report formats; retain unknown diagnostics."""
    if get_language() != 'en': return text
    result=[]
    for line in text.splitlines(keepends=True):
        value=line.rstrip('\r\n'); ending=line[len(value):]
        if kind in ('sync','sync_summary.txt','sync_conflicts.txt'):
            if value in REPORT_LINES: value=REPORT_LINES[value]
            elif value.startswith(('Режим: ','Результат: ')):
                prefix,rest=value.split(': ',1); value={'Режим':'Mode','Результат':'Output'}[prefix]+': '+rest
            elif kind=='sync_conflicts.txt':
                if value.startswith('ID: ') and ' | ' in value:
                    left,right=value.split(' | ',1); value=left+' | '+SYNC_LABELS.get(right,right)
                else:
                    for old,new in [('EN ліворуч: ','EN standard: '),('EN праворуч: ','EN closed captions: '),('UA ліворуч (fuzzy=','Translation standard (fuzzy='),('UA праворуч (fuzzy=','Translation closed captions (fuzzy='),('Деталі: ','Details: ')]:
                        if value.startswith(old): value=new+value[len(old):]; break
            else:
                for old,new in SYNC_LABELS.items():
                    if value.startswith(old+': '): value=new+value[len(old):]; break
        elif kind=='verify':
            value=re.sub(r'^Тип (\d+); записів (\d+); непорожніх (\d+); round-trip: OK$',r'Type \1; records \2; nonempty \3; round-trip: OK',value)
        elif kind=='export':
            value=re.sub(r'^Записів: (\d+) пропущено пошкоджених: (\d+)$',r'Records: \1 damaged entries skipped: \2',value)
            value=re.sub(r'^Експортовано: (\d+) чернеток: (\d+) -> ',r'Exported: \1 drafts: \2 -> ',value)
        elif kind=='import':
            value=re.sub(r'^Змінено: (\d+); fuzzy пропущено: (\d+); записів: (\d+) -> ',r'Changed: \1; fuzzy skipped: \2; records: \3 -> ',value)
        if value.startswith('Помилка: '): value='Error: '+error_text(value[len('Помилка: '):])
        result.append(value+ending)
    return ''.join(result)
