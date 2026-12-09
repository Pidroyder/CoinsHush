import os
import traceback
import webbrowser

from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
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
