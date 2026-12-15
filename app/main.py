import os
import webbrowser
from datetime import datetime

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.factory import Factory
from kivy.graphics import Color, Rectangle
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import ListProperty, StringProperty
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivymd.app import MDApp
from kivymd.uix.appbar import MDTopAppBar, MDTopAppBarTitle
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import (
    MDDialog,
    MDDialogButtonContainer,
    MDDialogContentContainer,
    MDDialogHeadlineText,
)
from kivymd.uix.label import MDLabel
from kivymd.uix.list import (
    MDList,
    MDListItem,
    MDListItemHeadlineText,
    MDListItemLeadingIcon,
    MDListItemSupportingText,
    MDListItemTrailingIcon,
    MDListItemTrailingSupportingText,
)
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.navigationbar import MDNavigationItem
from kivymd.uix.progressindicator import MDLinearProgressIndicator
from kivymd.uix.recycleview import MDRecycleView
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.segmentedbutton import (
    MDSegmentButtonLabel,
    MDSegmentedButton,
    MDSegmentedButtonItem,
)
from kivymd.uix.textfield import MDTextField, MDTextFieldHintText

from error_handler import run_with_error_handling
from data_base.init_db import Database, get_database_path, initialize_database
from models.finance import (
    CATEGORIES,
    CUSTOM_CATEGORY,
    CURRENCIES,
    format_amount,
    parse_amount,
)
from models.settings import LANGUAGES, Settings, THEMES
from repositories.finance_repository import FinanceRepository
from repositories.settings_repository import SettingsRepository
from services.finance_services import FinanceService
from services.language_service import LanguageService
from services.settings_service import SettingsService

GITHUB_URL = 'https://github.com/Pidroyder/CoinsHush'


class NavigationTab(MDNavigationItem):
    '''Вкладка нижней навигации.'''
    screen_name = StringProperty('')


class AddNavigationItem(MDNavigationItem):
    '''Кнопка добавления расхода в нижней навигации.'''
    def on_release(self) -> None:
        '''Открывает диалог добавления расхода.'''
        app = MDApp.get_running_app()
        if app is not None:
            app.open_expense_dialog()


Factory.register('NavigationTab', cls=NavigationTab)
Factory.register('AddNavigationItem', cls=AddNavigationItem)


class CoinsHushApp(MDApp):
    '''Приложение для учёта расходов.'''
    kv_file = ''
    language_code = StringProperty('en')
    surface_color = ListProperty([0.04, 0.08, 0.06, 1])
    surface_variant_color = ListProperty([0.07, 0.14, 0.11, 1])
    surface_elevated_color = ListProperty([0.10, 0.19, 0.15, 1])
    accent_color = ListProperty([0.29, 0.87, 0.50, 1])
    secondary_text_color = ListProperty([0.62, 0.72, 0.66, 1])

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.database: Database | None = None
        self.settings_service: SettingsService | None = None
        self.finance_service: FinanceService | None = None
        self.language_service: LanguageService | None = None
        self.current_settings: Settings | None = None
        self.expense_dialog: MDDialog | None = None
        self.expense_content = None
        self.expense_headline: MDDialogHeadlineText | None = None
        self.expense_cancel_label: MDButtonText | None = None
        self.expense_save_label: MDButtonText | None = None
        self.message_label: MessageLabel | None = None
        self.active_category = ''
        self.active_period = 'month'
        self.menus: dict[str, MDDropdownMenu] = {}
        self._error_dialog = None

    def load_kv(self, filename=None) -> bool:
        '''Пропускает автоматическую загрузку kv-файла.'''
        return False

    def build(self):
        '''Создаёт интерфейс приложения.'''
        Window.softinput_mode = 'pan'
        self.theme_cls.primary_palette = 'Green'
        self.theme_cls.accent_palette = 'Lime'
        self.database = Database(get_database_path())
        initialize_database(self.database)
        settings_repository = SettingsRepository(self.database)
        self.settings_service = SettingsService(settings_repository)
        self.finance_service = FinanceService(FinanceRepository(self.database))
        self.current_settings = self.settings_service.load_settings()
        self.language_service = LanguageService(self.current_settings.language)
        self.language_code = self.language_service.resolve_language()
        self.theme_cls.theme_style = self.current_settings.theme
        self.refresh_theme_colors()
        root = Builder.load_file(
            os.path.join(os.path.dirname(__file__), 'coinshush.kv')
        )
        root.ids.navigation_bar.bind(on_switch_tabs=self.switch_screen)
        Clock.schedule_once(self.refresh_all, 0)
        return root

    def refresh_theme_colors(self) -> None:
        '''Применяет цвета выбранной темы.'''
        if self.theme_cls.theme_style == 'Dark':
            self.surface_color = [0.04, 0.08, 0.06, 1]
            self.surface_variant_color = [0.07, 0.14, 0.11, 1]
            self.surface_elevated_color = [0.10, 0.19, 0.15, 1]
            self.accent_color = [0.29, 0.87, 0.50, 1]
            self.secondary_text_color = [0.62, 0.72, 0.66, 1]
        else:
            self.surface_color = [0.94, 0.98, 0.95, 1]
            self.surface_variant_color = [0.99, 1, 0.99, 1]
            self.surface_elevated_color = [0.89, 0.95, 0.91, 1]
            self.accent_color = [0.03, 0.46, 0.25, 1]
            self.secondary_text_color = [0.32, 0.43, 0.36, 1]

    def translate(self, text_key: str, language_code: str = '') -> str:
        '''Возвращает перевод строки интерфейса.'''
        if self.language_service is None:
            return text_key
        return self.language_service.translate(
            text_key, language_code or self.language_code
        )

    def switch_screen(
        self,
        navigation_bar,
        item=None,
        item_icon: str = '',
        item_text: str = '',
    ) -> None:
        '''Переключает экран по выбранной вкладке.'''
        screen_name = getattr(item, 'screen_name', '')
        if not screen_name:
            return
        self.root.ids.screen_manager.current = screen_name
        self.update_top_bar(screen_name)
        if screen_name == 'home':
            self.refresh_home()
        elif screen_name == 'statistics':
            self.refresh_statistics()
        elif screen_name == 'settings':
            self.refresh_settings_values()

    def update_top_bar(self, screen_name: str) -> None:
        '''Обновляет заголовок верхней панели.'''
        title_keys = {
            'home': 'tab_home',
            'statistics': 'tab_statistics',
            'settings': 'tab_settings',
        }
        title_key = title_keys.get(screen_name, 'tab_home')
        self.root.ids.top_bar_title.text = self.translate(
            title_key, self.language_code
        )

    def refresh_all(self, *_args) -> None:
        '''Обновляет все разделы приложения.'''
        if self.root is None or self.finance_service is None:
            return
        self.refresh_home()
        self.refresh_statistics()
        self.refresh_settings_values()
        screen_name = self.root.ids.screen_manager.current or 'home'
        self.update_top_bar(screen_name)

    def refresh_home(self) -> None:
        '''Обновляет главный экран со списком расходов.'''
        records = self.finance_service.get_recent_records()
        summary = self.finance_service.get_summary('all')
        app_ids = self.root.ids
        app_ids.home_total_hint.text = self.translate(
            'total_spent', self.language_code
        )
        app_ids.home_total.text = self.format_totals(summary)
        app_ids.home_placeholder.text = (
            '' if records else self.translate('no_expenses', self.language_code)
        )
        app_ids.recent_list.data = [
            self.create_expense_row_data(record) for record in records
        ]

    def refresh_statistics(self) -> None:
        '''Обновляет статистику за выбранный период.'''
        summary = self.finance_service.get_summary(self.active_period)
        app_ids = self.root.ids
        app_ids.statistics_total.text = self.format_totals(summary)
        app_ids.statistics_count.text = (
            f'{self.translate("record_count", self.language_code)}: '
            f'{summary.record_count}'
        )
        app_ids.statistics_category_hint.text = self.translate(
            'by_category', self.language_code
        )
        app_ids.statistics_list.data = self.create_statistics_rows(summary)

    def refresh_settings_values(self) -> None:
        '''Обновляет значения в разделе настроек.'''
        settings = self.current_settings
        app_ids = self.root.ids
        app_ids.language_value.text = self.translate(
            self.language_code, self.language_code
        )
        app_ids.theme_value.text = self.translate(
            settings.theme.lower(), self.language_code
        )
        app_ids.currency_value.text = settings.currency

    def create_expense_row_data(self, record) -> dict:
        '''Создаёт данные строки недавнего расхода.'''
        return {
            'headline': self.translate_category(record.category),
            'supporting': self.format_timestamp(record.created_at),
            'trailing': format_amount(record.amount, record.currency),
        }

    def create_statistics_rows(self, summary) -> list[dict]:
        '''Создаёт строки статистики по категориям.'''
        rows = []
        currency_count = len(summary.totals_by_currency)
        for currency, categories in summary.categories_by_currency.items():
            currency_total = summary.totals_by_currency.get(currency, 0.0)
            ordered_categories = sorted(
                categories.items(), key=lambda pair: pair[1], reverse=True
            )
            for category, amount in ordered_categories:
                label = self.translate_category(category)
                if currency_count > 1:
                    label = f'{label} · {currency}'
                share_value = amount / currency_total if currency_total else 0.0
                rows.append({
                    'label_text': label,
                    'amount_text': format_amount(amount, currency),
                    'share_value': share_value,
                })
        return rows

    def format_totals(self, summary) -> str:
        '''Форматирует итоговые суммы по валютам.'''
        if not summary.totals_by_currency:
            default_currency = 'RUB'
            if self.current_settings is not None:
                default_currency = self.current_settings.currency
            return format_amount(0, default_currency)
        return ' · '.join(
            format_amount(amount, currency)
            for currency, amount in summary.totals_by_currency.items()
        )

    def format_timestamp(self, timestamp: str) -> str:
        '''Форматирует дату и время записи.'''
        try:
            moment = datetime.fromisoformat(timestamp)
        except ValueError:
            return timestamp
        return moment.strftime('%d.%m.%Y %H:%M')

    def translate_category(self, category: str) -> str:
        '''Возвращает подпись категории расхода.'''
        if category in CATEGORIES:
            return self.translate(category, self.language_code)
        return category

    def select_period(self, period_key: str) -> None:
        '''Выбирает период статистики.'''
        if period_key not in ('day', 'week', 'month', 'all'):
            return
        self.active_period = period_key
        for item in self.root.ids.period_selector.get_items():
            item.active = getattr(item, 'period_key', '') == period_key
        self.refresh_statistics()

    def open_expense_dialog(self, *_args) -> None:
        '''Открывает диалог добавления расхода.'''
        self.close_expense_dialog()
        self.active_category = ''
        language_code = self.language_code
        headline = MDDialogHeadlineText(
            text=self.translate('add_expense', language_code),
            halign='left',
        )
        content = Factory.ExpenseDialogContent()
        scroll = MDScrollView(
            size_hint=(1, None),
            height=dp(280),
            do_scroll_x=False,
        )
        scroll.add_widget(content)
        cancel_text = MDButtonText(
            text=self.translate('cancel', language_code)
        )
        save_text = MDButtonText(text=self.translate('save', language_code))
        cancel_button = MDButton(
            cancel_text,
            style='text',
            on_release=self.close_expense_dialog,
        )
        save_button = MDButton(
            save_text,
            style='text',
            on_release=self.save_expense,
        )
        button_container = MDDialogButtonContainer(
            Widget(), cancel_button, save_button, spacing=dp(8)
        )
        self.expense_dialog = MDDialog(
            headline,
            MDDialogContentContainer(scroll),
            button_container,
        )
        self.expense_content = content
        self.expense_headline = headline
        self.expense_cancel_label = cancel_text
        self.expense_save_label = save_text
        self.expense_dialog.bind(on_dismiss=self.reset_expense_dialog)
        self.expense_dialog.open()

    def close_expense_dialog(self, *_args) -> None:
        '''Закрывает диалог добавления расхода.'''
        if self.expense_dialog is not None:
            self.expense_dialog.dismiss()

    def reset_expense_dialog(self, *_args) -> None:
        '''Сбрасывает состояние после закрытия диалога.'''
        self.expense_dialog = None
        self.expense_content = None
        self.active_category = ''

    def open_category_menu(self, button) -> None:
        '''Открывает список категорий расхода.'''
        language_code = self.language_code
        content = MDBoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(320),
            spacing=dp(4),
        )
        list_widget = MDList()
        scroll = MDScrollView(size_hint=(1, 1), do_scroll_x=False)
        scroll.add_widget(list_widget)
        content.add_widget(scroll)
        for category_key in CATEGORIES:
            item = MDListItem(
                MDListItemLeadingIcon(
                    icon='check' if category_key == self.active_category else ''
                ),
                MDListItemHeadlineText(
                    text=self.translate(category_key, language_code)
                ),
                on_release=lambda instance, key=category_key: self.select_category(key),
            )
            list_widget.add_widget(item)
        self._category_dialog = MDDialog(
            MDDialogHeadlineText(
                text=self.translate('category', language_code), halign='left'
            ),
            MDDialogContentContainer(content),
            MDDialogButtonContainer(
                Widget(),
                MDButton(
                    MDButtonText(text=self.translate('cancel', language_code)),
                    style='text',
                    on_release=lambda instance: self._close_category_dialog(),
                ),
                spacing=dp(8),
            ),
        )
        self._category_dialog.open()

    def _close_category_dialog(self) -> None:
        if hasattr(self, '_category_dialog') and self._category_dialog is not None:
            self._category_dialog.dismiss()
            self._category_dialog = None

    def select_category(self, category_key: str) -> None:
        '''Выбирает категорию в диалоге расхода.'''
        self.active_category = category_key
        self._close_category_dialog()
        if self.expense_content is None:
            return
        content = self.expense_content
        content.ids.category_label.text = self.translate(
            category_key, self.language_code
        )
        custom_field = content.ids.custom_category_field
        if category_key == CUSTOM_CATEGORY:
            custom_field.disabled = False
            custom_field.opacity = 1
            custom_field.height = dp(64)
        else:
            custom_field.disabled = True
            custom_field.opacity = 0
            custom_field.height = 0

    def save_expense(self, *_args) -> None:
        '''Сохраняет введённый расход.'''
        if self.expense_content is None:
            return
        content = self.expense_content
        amount_text = content.ids.amount_field.text
        try:
            parse_amount(amount_text)
        except ValueError:
            self.show_message(
                self.translate('invalid_amount', self.language_code)
            )
            return
        if not self.active_category:
            self.show_message(
                self.translate('invalid_category', self.language_code)
            )
            return
        custom_text = ''
        if self.active_category == CUSTOM_CATEGORY:
            custom_text = content.ids.custom_category_field.text
            if not custom_text.strip():
                self.show_message(
                    self.translate('invalid_category', self.language_code)
                )
                return
        try:
            self.finance_service.save_expense(
                amount_text,
                self.active_category,
                self.current_settings.currency,
                custom_text,
            )
        except ValueError:
            self.show_message(
                self.translate('invalid_category', self.language_code)
            )
            return
        self.close_expense_dialog()
        self.refresh_all()
        self.show_message(self.translate('expense_saved', self.language_code))

    def open_language_menu(self, caller) -> None:
        '''Открывает список языков интерфейса.'''
        items = []
        preferences = tuple(LANGUAGES)
        for preference in preferences:
            item = {
                'text': self.translate(preference, self.language_code),
                'on_release': (
                    lambda value=preference: self.select_language(value)
                ),
            }
            if preference == self.current_settings.language:
                item['leading_icon'] = 'check'
            items.append(item)
        self.open_menu('language', caller, items)

    def select_language(self, preference: str) -> None:
        '''Применяет выбранный язык интерфейса.'''
        self.close_menu('language')
        self.settings_service.save_language(preference)
        self.language_service.set_preference(preference)
        self.current_settings.language = preference
        self.language_code = self.language_service.resolve_language()
        self.refresh_all()

    def open_theme_menu(self, caller) -> None:
        '''Открывает список тем оформления.'''
        items = []
        for theme in THEMES:
            item = {
                'text': self.translate(theme.lower(), self.language_code),
                'on_release': lambda value=theme: self.select_theme(value),
            }
            if theme == self.current_settings.theme:
                item['leading_icon'] = 'check'
            items.append(item)
        self.open_menu('theme', caller, items)

    def select_theme(self, theme: str) -> None:
        '''Применяет выбранную тему оформления.'''
        self.close_menu('theme')
        self.settings_service.save_theme(theme)
        self.current_settings.theme = theme
        self.theme_cls.theme_style = theme
        self.refresh_theme_colors()
        self.refresh_all()

    def open_currency_menu(self, caller) -> None:
        '''Открывает список валют по умолчанию.'''
        items = []
        for currency in CURRENCIES:
            item = {
                'text': currency,
                'on_release': (
                    lambda value=currency: self.select_currency(value)
                ),
            }
            if currency == self.current_settings.currency:
                item['leading_icon'] = 'check'
            items.append(item)
        self.open_menu('currency', caller, items)

    def select_currency(self, currency: str) -> None:
        '''Применяет выбранную валюту по умолчанию.'''
        self.close_menu('currency')
        self.settings_service.save_currency(currency)
        self.current_settings.currency = currency
        self.refresh_all()

    def open_github(self, *_args) -> None:
        '''Открывает страницу проекта на GitHub.'''
        try:
            opened = webbrowser.open(GITHUB_URL)
        except Exception:
            opened = False
        if not opened:
            self.show_message(GITHUB_URL)

    def open_menu(self, menu_name: str, caller, items: list[dict]) -> None:
        '''Открывает выпадающее меню.'''
        self.close_menu(menu_name)
        menu = MDDropdownMenu(
            caller=caller,
            items=items,
            width=dp(260),
            max_height=dp(400),
        )
        self.menus[menu_name] = menu
        menu.open()

    def close_menu(self, menu_name: str) -> None:
        '''Закрывает выпадающее меню по имени.'''
        menu = self.menus.pop(menu_name, None)
        if menu is not None:
            menu.dismiss()

    def show_message(self, message: str) -> None:
        '''Показывает краткое уведомление.'''
        if self.message_label is not None:
            Window.remove_widget(self.message_label)
            self.message_label = None
        label = MessageLabel(text=message)
        self.message_label = label
        Window.add_widget(label)
        Clock.schedule_once(lambda *_: self.hide_message(label), 2.5)

    def hide_message(self, label) -> None:
        '''Скрывает уведомление.'''
        if self.message_label is label:
            if label.parent is not None:
                Window.remove_widget(label)
            self.message_label = None


class MessageLabel(Label):
    '''Всплывающее уведомление.'''
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.size_hint = (None, None)
        self.halign = 'center'
        self.valign = 'middle'
        self.color = [1, 1, 1, 1]
        self.font_size = '14sp'
        self.width = dp(240)
        self.height = dp(48)
        self.center_x = Window.width / 2
        self.y = dp(96)
        with self.canvas.before:
            Color(0.08, 0.24, 0.15, 0.95)
            self.background_rectangle = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_background, size=self.update_background)
        self.bind(texture_size=self.update_size)

    def update_size(self, widget, value) -> None:
        '''Подстраивает размер уведомления под текст.'''
        max_width = Window.width - dp(32)
        text_width = min(value[0], max_width - dp(32))
        self.text_size = (text_width, None)
        self.width = text_width + dp(32)
        self.height = value[1] + dp(24)
        self.center_x = Window.width / 2
        self.y = dp(96)

    def update_background(self, widget, value) -> None:
        '''Выравнивает фон уведомления.'''
        self.background_rectangle.pos = self.pos
        self.background_rectangle.size = self.size


if __name__ == '__main__':
    run_with_error_handling(CoinsHushApp)
