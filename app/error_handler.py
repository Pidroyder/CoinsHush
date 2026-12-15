import sys
import traceback

from kivy.app import App
from kivy.base import ExceptionHandler, ExceptionManager, runTouchApp
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.logger import Logger
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView


class ErrorScreen(BoxLayout):
    '''Экран с текстом ошибки и кнопкой копирования.'''

    def __init__(self, error_text, **kwargs) -> None:
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(16)
        self.spacing = dp(12)
        self.error_text = error_text
        with self.canvas.before:
            Color(0.08, 0.08, 0.08, 1)
            self.background_rectangle = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self.update_background, size=self.update_background)
        self.add_widget(self.create_title())
        self.add_widget(self.create_scroll())
        self.add_widget(self.create_copy_button())

    def create_title(self) -> Label:
        '''Создаёт заголовок экрана.'''
        title = Label(
            text='Произошла ошибка',
            size_hint_y=None,
            height=dp(40),
            bold=True,
            font_size='20sp',
        )
        return title

    def create_scroll(self) -> ScrollView:
        '''Создаёт прокручиваемый текст ошибки.'''
        scroll = ScrollView()
        self.message_label = Label(
            text=self.error_text,
            size_hint_y=None,
            halign='left',
            valign='top',
            font_size='13sp',
        )
        self.message_label.bind(
            width=self.update_message_width,
            texture_size=self.update_message_height,
        )
        scroll.add_widget(self.message_label)
        return scroll

    def create_copy_button(self) -> Button:
        '''Создаёт кнопку копирования ошибки.'''
        button = Button(
            text='Скопировать ошибку',
            size_hint_y=None,
            height=dp(56),
        )
        button.bind(on_release=self.copy_error)
        return button

    def copy_error(self, button) -> None:
        '''Копирует текст ошибки в буфер обмена.'''
        Clipboard.copy(self.error_text)
        button.text = 'Ошибка скопирована'

    def update_error_text(self, error_text) -> None:
        '''Обновляет текст ошибки.'''
        self.error_text = error_text
        self.message_label.text = error_text

    def update_message_width(self, widget, value) -> None:
        '''Переносит строки по ширине экрана.'''
        widget.text_size = (value, None)

    def update_message_height(self, widget, value) -> None:
        '''Подстраивает высоту под текст ошибки.'''
        widget.height = value[1]

    def update_background(self, widget, value) -> None:
        '''Обновляет фон экрана.'''
        self.background_rectangle.pos = self.pos
        self.background_rectangle.size = self.size


class ErrorApp(App):
    '''Приложение, которое показывает ошибку.'''

    def __init__(self, error_text, **kwargs) -> None:
        super().__init__(**kwargs)
        self.error_text = error_text

    def build(self):
        '''Создаёт экран ошибки.'''
        self.title = 'CoinsHush'
        return ErrorScreen(self.error_text)


class ErrorHandler(ExceptionHandler):
    '''Показывает ошибку вместо падения приложения.'''

    def handle_exception(self, error):
        '''Перехватывает ошибку и показывает её на экране.'''
        Logger.exception('Unhandled exception')
        Clock.schedule_once(lambda *_: show_error(error), 0)
        return ExceptionManager.PASS


def format_error(error) -> str:
    '''Превращает ошибку в текст с трассировкой.'''
    if isinstance(error, BaseException):
        return ''.join(
            traceback.format_exception(
                type(error), error, error.__traceback__,
            )
        )
    return str(error)


def show_error(error) -> ErrorScreen | None:
    '''Показывает экран ошибки поверх приложения.'''
    try:
        error_text = format_error(error)
        for child in Window.children:
            if isinstance(child, ErrorScreen):
                child.update_error_text(error_text)
                return child
        screen = ErrorScreen(error_text)
        Window.add_widget(screen)
        return screen
    except Exception:
        Logger.exception('Error screen failed')
        return None


def report_exception(error_type, error, error_traceback) -> None:
    '''Показывает необработанную ошибку.'''
    Logger.error(
        ''.join(traceback.format_exception(error_type, error, error_traceback))
    )
    show_error(error)


def install_error_handler() -> None:
    '''Включает обработку ошибок.'''
    ExceptionManager.add_handler(ErrorHandler())
    sys.excepthook = report_exception


def show_crash(error, app) -> None:
    '''Показывает ошибку вместо упавшего приложения.'''
    error_text = format_error(error)
    if app is not None and App.get_running_app() is app:
        runTouchApp(ErrorScreen(error_text))
    else:
        ErrorApp(error_text).run()


def run_with_error_handling(app_class) -> None:
    '''Запускает приложение и показывает ошибку при сбое.'''
    install_error_handler()
    app = None
    try:
        app = app_class()
        app.run()
    except BaseException as error:
        Logger.exception('Application crashed')
        show_crash(error, app)
