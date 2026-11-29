import locale

TRANSLATIONS = {
    'en': {
        'app_title': 'CoinsHush',
        'tab_home': 'Home',
        'tab_statistics': 'Statistics',
        'tab_settings': 'Settings',
        'total_spent': 'Total spent',
        'recent_expenses': 'Recent expenses',
        'no_expenses': 'No expenses yet',
        'add_expense': 'New expense',
        'amount': 'Amount',
        'category': 'Category',
        'choose_category': 'Choose category',
        'custom_category': 'Your category',
        'save': 'Save',
        'cancel': 'Cancel',
        'expense_saved': 'Expense saved',
        'invalid_amount': 'Enter a positive amount',
        'invalid_category': 'Choose a category',
        'period_day': 'Day',
        'period_week': 'Week',
        'period_month': 'Month',
        'period_all': 'All time',
        'record_count': 'Records',
        'by_category': 'By category',
        'language': 'Language',
        'theme': 'Theme',
        'currency': 'Currency',
        'system': 'System',
        'ru': 'Russian',
        'en': 'English',
        'light': 'Light',
        'dark': 'Dark',
        'github': 'Open project on GitHub',
        'food': 'Food',
        'transport': 'Transport',
        'home_category': 'Home',
        'entertainment': 'Entertainment',
        'health': 'Health',
        'shopping': 'Shopping',
        'other': 'Other',
    },
    'ru': {
        'app_title': 'CoinsHush',
        'tab_home': 'Главная',
        'tab_statistics': 'Статистика',
        'tab_settings': 'Настройки',
        'total_spent': 'Всего потрачено',
        'recent_expenses': 'Последние расходы',
        'no_expenses': 'Пока нет расходов',
        'add_expense': 'Новый расход',
        'amount': 'Сумма',
        'category': 'Категория',
        'choose_category': 'Выберите категорию',
        'custom_category': 'Своя категория',
        'save': 'Сохранить',
        'cancel': 'Отмена',
        'expense_saved': 'Расход сохранён',
        'invalid_amount': 'Введите положительную сумму',
        'invalid_category': 'Выберите категорию',
        'period_day': 'День',
        'period_week': 'Неделя',
        'period_month': 'Месяц',
        'period_all': 'Всё время',
        'record_count': 'Записей',
        'by_category': 'По категориям',
        'language': 'Язык',
        'theme': 'Тема',
        'currency': 'Валюта',
        'system': 'Системный',
        'ru': 'Русский',
        'en': 'Английский',
        'light': 'Светлая',
        'dark': 'Тёмная',
        'github': 'Открыть проект на GitHub',
        'food': 'Еда',
        'transport': 'Транспорт',
        'home_category': 'Дом',
        'entertainment': 'Развлечения',
        'health': 'Здоровье',
        'shopping': 'Покупки',
        'other': 'Прочее',
    },
}


def detect_system_language() -> str:
    '''Определяет язык ru или en по системной локали.'''
    language_code = locale.getlocale()[0] or locale.getdefaultlocale()[0] or ''
    return 'ru' if language_code.lower().startswith('ru') else 'en'


class LanguageService:
    '''Определяет язык интерфейса и переводы.'''
    def __init__(self, preference: str) -> None:
        self.preference = preference

    def resolve_language(self) -> str:
        '''Возвращает активный код языка ru или en.'''
        if self.preference in ('ru', 'en'):
            return self.preference
        return detect_system_language()

    def translate(self, text_key: str, language_code: str) -> str:
        '''Возвращает переведённую строку интерфейса.'''
        language_strings = TRANSLATIONS.get(
            language_code, TRANSLATIONS['en']
        )
        return language_strings.get(text_key, text_key)

    def set_preference(self, preference: str) -> None:
        '''Обновляет выбранный язык.'''
        self.preference = preference
