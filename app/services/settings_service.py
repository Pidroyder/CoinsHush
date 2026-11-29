from models.finance import CURRENCIES
from models.settings import (
    DEFAULT_CURRENCY,
    DEFAULT_LANGUAGE,
    DEFAULT_THEME,
    Settings,
    validate_currency,
    validate_language,
    validate_theme,
)
from repositories.settings_repository import SettingsRepository


class SettingsService:
    '''Управляет сохранёнными настройками.'''
    def __init__(self, repository: SettingsRepository) -> None:
        self.repository = repository

    def load_settings(self) -> Settings:
        '''Возвращает сохранённые настройки со значениями по умолчанию.'''
        language = self.repository.get_value('language', DEFAULT_LANGUAGE)
        theme = self.repository.get_value('theme', DEFAULT_THEME)
        currency = self.repository.get_value('currency', DEFAULT_CURRENCY)
        return Settings(
            language=validate_language(language),
            theme=validate_theme(theme),
            currency=validate_currency(currency),
        )

    def save_language(self, language: str) -> None:
        '''Сохраняет выбранный язык.'''
        if language not in ('system', 'ru', 'en'):
            raise ValueError('Unknown language.')
        self.repository.save_value('language', language)

    def save_theme(self, theme: str) -> None:
        '''Сохраняет выбранную тему.'''
        if theme not in ('Light', 'Dark'):
            raise ValueError('Unknown theme.')
        self.repository.save_value('theme', theme)

    def save_currency(self, currency: str) -> None:
        '''Сохраняет валюту по умолчанию.'''
        if currency not in CURRENCIES:
            raise ValueError('Unknown currency.')
        self.repository.save_value('currency', currency)
