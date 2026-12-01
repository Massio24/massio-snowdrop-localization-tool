"""Supported target gettext catalog languages (singular entries only)."""
# GNU gettext-style language identifiers and conventional plural headers.
LANGUAGES = {
    'uk': ('Українська', 'Ukrainian', 'nplurals=3; plural=(n%10==1 && n%100!=11 ? 0 : n%10>=2 && n%10<=4 && (n%100<10 || n%100>=20) ? 1 : 2);'),
    'en': ('Англійська', 'English', 'nplurals=2; plural=(n != 1);'),
    'pl': ('Польська', 'Polish', 'nplurals=3; plural=(n==1 ? 0 : n%10>=2 && n%10<=4 && (n%100<12 || n%100>14) ? 1 : 2);'),
    'de': ('Німецька', 'German', 'nplurals=2; plural=(n != 1);'),
    'fr': ('Французька', 'French', 'nplurals=2; plural=(n > 1);'),
    'es': ('Іспанська', 'Spanish', 'nplurals=2; plural=(n != 1);'),
    'it': ('Італійська', 'Italian', 'nplurals=2; plural=(n != 1);'),
    'pt': ('Португальська', 'Portuguese', 'nplurals=2; plural=(n != 1);'),
    'pt_BR': ('Португальська (Бразилія)', 'Portuguese (Brazil)', 'nplurals=2; plural=(n > 1);'),
    'ro': ('Румунська', 'Romanian', 'nplurals=3; plural=(n==1 ? 0 : (n==0 || (n%100>0 && n%100<20)) ? 1 : 2);'),
    'cs': ('Чеська', 'Czech', 'nplurals=3; plural=(n==1 ? 0 : n>=2 && n<=4 ? 1 : 2);'),
    'ja': ('Японська', 'Japanese', 'nplurals=1; plural=0;'),
    'ko': ('Корейська', 'Korean', 'nplurals=1; plural=0;'),
    'zh_CN': ('Китайська (спрощена)', 'Chinese (Simplified)', 'nplurals=1; plural=0;'),
}
