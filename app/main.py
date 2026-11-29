import os
import webbrowser

from kivy.clock import Clock
from kivy.core.window import Window
from kivy.factory import Factory
from kivy.graphics import Color, Rectangle
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import ListProperty, StringProperty
from kivy.uix.label import Label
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

from data_base.init_db import Database, get_database_path, initialize_database
from models.finance import (
    CATEGORIES,
    CUSTOM_CATEGORY,
    CURRENCIES,
    format_amount,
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


class MessageLabel(Label):
    '''Всплывающее уведомление.'''
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(0.08, 0.24, 0.15, 0.95)
            self.background_rectangle = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_background, size=self.update_background)

    def update_background(self, widget, value) -> None:
        '''Выравнивает фон уведомления.'''
        self.background_rectangle.pos = self.pos
        self.background_rectangle.size = self.size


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

    def load_kv(self, filename=None) -> bool:
        '''Отключает автоматическую загрузку KV.'''
        return False

    def build(self):
        '''Создаёт интерфейс приложения.'''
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
        '''Возвращает переведённую строку интерфейса.'''
        code = language_code or self.language_code
        return self.language_service.translate(text_key, code)

    def category_label(self, category: str, language_code: str = '') -> str:
        '''Возвращает отображаемое название категории.'''
        code = language_code or self.language_code
        if category in CATEGORIES:
            return self.translate(category, code)
        return category

    def switch_screen(
        self, navigation_bar, navigation_item, item_icon, item_text
    ) -> None:
        '''Показывает выбранный экран.'''
        screen_name = navigation_item.screen_name
        self.root.ids.screen_manager.current = screen_name
        self.refresh_top_bar_title()

    def refresh_all(self, interval: float | None = None) -> None:
        '''Обновляет тексты и данные после смены настроек.'''
        self.refresh_top_bar_title()
        self.refresh_settings_texts()
        self.refresh_dialog_texts()
        self.refresh_data()

    def refresh_top_bar_title(self) -> None:
        '''Обновляет заголовок верхней панели.'''
        screen_name = self.root.ids.screen_manager.current
        title_key = f'tab_{screen_name}'
        self.root.ids.top_bar_title.text = self.translate(title_key)

    def refresh_settings_texts(self) -> None:
        '''Обновляет значения настроек на экране настроек.'''
        settings = self.current_settings
        language_text = self.translate(settings.language)
        theme_text = self.translate(settings.theme.lower())
        self.root.ids.language_value.text = language_text
        self.root.ids.theme_value.text = theme_text
        self.root.ids.currency_value.text = settings.currency

    def refresh_dialog_texts(self) -> None:
        '''Обновляет тексты диалога после смены языка.'''
        if self.expense_content is None:
            return
        content_ids = self.expense_content.ids
        content_ids.amount_hint.text = self.translate('amount')
        content_ids.custom_category_hint.text = self.translate(
            'custom_category'
        )
        content_ids.amount_field._set_texture_hint_text_color(
            content_ids.amount_field.focus
        )
        content_ids.custom_category_field._set_texture_hint_text_color(
            content_ids.custom_category_field.focus
        )
        if self.active_category:
            category_text = self.category_label(self.active_category)
        else:
            category_text = self.translate('choose_category')
        content_ids.category_label.text = category_text
        if self.expense_headline is not None:
            self.expense_headline.text = self.translate('add_expense')
        if self.expense_cancel_label is not None:
            self.expense_cancel_label.text = self.translate('cancel')
        if self.expense_save_label is not None:
            self.expense_save_label.text = self.translate('save')

    def refresh_data(self) -> None:
        '''Перезагружает данные главного экрана и статистики.'''
        self.refresh_home()
        self.refresh_statistics()

    def refresh_home(self) -> None:
        '''Обновляет главный экран.'''
        summary = self.finance_service.get_summary('all')
        self.root.ids.home_total.text = self.format_totals(
            summary.totals_by_currency
        )
        records = self.finance_service.get_recent_records()
        total_label = self.translate('total_spent')
        no_expenses_text = self.translate('no_expenses')
        recent_data = []
        for record in records:
            record_time = record.created_at.replace('T', ' ')
            recent_data.append(
                {
                    'headline': self.category_label(record.category),
                    'supporting': record_time,
                    'trailing': format_amount(record.amount, record.currency),
                }
            )
        self.root.ids.recent_list.data = recent_data
        self.root.ids.home_placeholder.text = (
            no_expenses_text if not recent_data else ''
        )
        self.root.ids.home_total_hint.text = total_label

    def format_totals(self, totals_by_currency: dict[str, float]) -> str:
        '''Форматирует суммы для отображения.'''
        if not totals_by_currency:
            return self.translate('no_expenses')
        total_lines = []
        for currency, total in sorted(totals_by_currency.items()):
            total_label = self.translate('total_spent')
            total_lines.append(
                f'{total_label}: {format_amount(total, currency)}'
            )
        return '\n'.join(total_lines)

    def refresh_statistics(self) -> None:
        '''Обновляет экран статистики.'''
        summary = self.finance_service.get_summary(self.active_period)
        self.root.ids.statistics_total.text = self.format_totals(
            summary.totals_by_currency
        )
        count_label = self.translate('record_count')
        category_label = self.translate('by_category')
        self.root.ids.statistics_count.text = (
            f'{count_label}: {summary.record_count}'
        )
        self.root.ids.statistics_category_hint.text = category_label
        category_data = []
        for currency, category_totals in sorted(
            summary.categories_by_currency.items()
        ):
            currency_total = summary.totals_by_currency.get(currency, 0.0)
            ordered_totals = sorted(
                category_totals.items(),
                key=lambda item: item[1],
                reverse=True,
            )
            for category, amount in ordered_totals:
                share = amount / currency_total if currency_total else 0.0
                category_data.append(
                    {
                        'label_text': (
                            f'{self.category_label(category)} · {currency}'
                        ),
                        'amount_text': format_amount(amount, currency),
                        'share_value': share,
                    }
                )
        self.root.ids.statistics_list.data = category_data

    def select_period(self, period_key: str) -> None:
        '''Обновляет статистику за выбранный период.'''
        self.active_period = period_key
        self.refresh_statistics()

    def open_expense_dialog(self) -> None:
        '''Открывает диалог ввода расхода.'''
        if self.expense_dialog is None:
            self.create_expense_dialog()
        self.active_category = ''
        self.expense_content.ids.amount_field.text = ''
        self.expense_content.ids.custom_category_field.text = ''
        self.toggle_custom_category(False)
        self.refresh_dialog_texts()
        self.expense_dialog.open()

    def create_expense_dialog(self) -> None:
        '''Создаёт диалог ввода расхода.'''
        self.expense_content = Factory.ExpenseDialogContent()
        self.expense_headline = MDDialogHeadlineText(
            text=self.translate('add_expense')
        )
        self.expense_cancel_label = MDButtonText(
            text=self.translate('cancel')
        )
        self.expense_save_label = MDButtonText(text=self.translate('save'))
        self.expense_dialog = MDDialog(
            self.expense_headline,
            MDDialogContentContainer(self.expense_content),
            MDDialogButtonContainer(
                MDButton(
                    self.expense_cancel_label,
                    style='text',
                    on_release=lambda button=None: self.close_expense_dialog(),
                ),
                MDButton(
                    self.expense_save_label,
                    style='filled',
                    on_release=lambda button=None: self.save_expense(),
                ),
            ),
        )

    def close_expense_dialog(self) -> None:
        '''Закрывает диалог расхода.'''
        self.expense_dialog.dismiss()

    def open_category_menu(self, caller) -> None:
        '''Показывает меню выбора категории.'''
        menu_items = []
        for category_key in CATEGORIES:
            menu_items.append(
                {
                    'text': self.category_label(category_key),
                    'on_release': lambda item=None, category=category_key: (
                        self.select_category(category)
                    ),
                }
            )
        self.create_menu('category', caller, menu_items)

    def select_category(self, category_key: str) -> None:
        '''Применяет выбранную категорию расхода.'''
        self.active_category = category_key
        self.toggle_custom_category(category_key == CUSTOM_CATEGORY)
        self.refresh_dialog_texts()
        self.dismiss_menu('category')

    def toggle_custom_category(self, is_visible: bool) -> None:
        '''Показывает или скрывает поле своей категории.'''
        custom_field = self.expense_content.ids.custom_category_field
        custom_field.height = dp(56) if is_visible else 0
        custom_field.opacity = 1 if is_visible else 0
        custom_field.disabled = not is_visible

    def save_expense(self) -> None:
        '''Сохраняет введённый расход.'''
        if not self.active_category:
            message = self.translate('invalid_category')
            self.show_message(message)
            return
        amount_text = self.expense_content.ids.amount_field.text
        custom_text = self.expense_content.ids.custom_category_field.text
        try:
            self.finance_service.save_expense(
                amount_text=amount_text,
                category_key=self.active_category,
                currency_code=self.current_settings.currency,
                custom_category_text=custom_text,
            )
        except ValueError:
            message = self.translate('invalid_amount')
            self.show_message(message)
            return
        self.close_expense_dialog()
        self.refresh_data()
        self.show_message(self.translate('expense_saved'))

    def show_message(self, message: str) -> None:
        '''Показывает краткое уведомление.'''
        self.dismiss_message(0)
        self.message_label = MessageLabel(
            text=message,
            color=(1, 1, 1, 1),
            size=(dp(320), dp(48)),
            size_hint=(None, None),
            halign='center',
            valign='middle',
        )
        self.position_message()
        Window.add_widget(self.message_label)
        Window.bind(on_resize=self.position_message)
        Clock.schedule_once(self.dismiss_message, 1.5)

    def position_message(self, window=None, width=None, height=None) -> None:
        '''Размещает уведомление над панелью навигации.'''
        if self.message_label is not None:
            self.message_label.pos = (
                Window.width / 2 - self.message_label.width / 2,
                dp(96),
            )

    def dismiss_message(self, interval: float) -> None:
        '''Удаляет уведомление.'''
        if self.message_label is not None:
            Window.unbind(on_resize=self.position_message)
            Window.remove_widget(self.message_label)
            self.message_label = None

    def create_menu(self, menu_name: str, caller, menu_items: list) -> None:
        '''Создаёт и открывает меню выбора.'''
        self.dismiss_menu(menu_name)
        self.menus[menu_name] = MDDropdownMenu(
            caller=caller,
            items=menu_items,
            width=dp(220),
            on_release=lambda item=None: self.dismiss_menu(menu_name),
        )
        self.menus[menu_name].open()

    def dismiss_menu(self, menu_name: str) -> None:
        '''Закрывает меню выбора.'''
        menu = self.menus.get(menu_name)
        if menu is not None:
            menu.dismiss()

    def open_language_menu(self, caller) -> None:
        '''Показывает меню выбора языка.'''
        menu_items = [
            {
                'text': self.translate(language_key),
                'on_release': lambda item=None, language=language_key: (
                    self.choose_language(language)
                ),
            }
            for language_key in LANGUAGES
        ]
        self.create_menu('language', caller, menu_items)

    def choose_language(self, language_key: str) -> None:
        '''Применяет выбранный язык.'''
        self.settings_service.save_language(language_key)
        self.current_settings.language = language_key
        self.language_service.set_preference(language_key)
        self.language_code = self.language_service.resolve_language()
        self.dismiss_menu('language')
        self.refresh_all()

    def open_theme_menu(self, caller) -> None:
        '''Показывает меню выбора темы.'''
        menu_items = [
            {
                'text': self.translate(theme_key.lower()),
                'on_release': lambda item=None, theme=theme_key: (
                    self.choose_theme(theme)
                ),
            }
            for theme_key in THEMES
        ]
        self.create_menu('theme', caller, menu_items)

    def choose_theme(self, theme_key: str) -> None:
        '''Применяет выбранную тему.'''
        self.settings_service.save_theme(theme_key)
        self.current_settings.theme = theme_key
        self.theme_cls.theme_style = theme_key
        self.refresh_theme_colors()
        self.dismiss_menu('theme')
        self.refresh_settings_texts()

    def open_currency_menu(self, caller) -> None:
        '''Показывает меню выбора валюты по умолчанию.'''
        menu_items = [
            {
                'text': currency_key,
                'on_release': lambda item=None, currency=currency_key: (
                    self.choose_currency(currency)
                ),
            }
            for currency_key in CURRENCIES
        ]
        self.create_menu('currency', caller, menu_items)

    def choose_currency(self, currency_key: str) -> None:
        '''Применяет выбранную валюту по умолчанию.'''
        self.settings_service.save_currency(currency_key)
        self.current_settings.currency = currency_key
        self.dismiss_menu('currency')
        self.refresh_settings_texts()
        self.refresh_data()

    def open_github(self) -> None:
        '''Открывает страницу проекта.'''
        webbrowser.open(GITHUB_URL)


if __name__ == '__main__':
    CoinsHushApp().run()
