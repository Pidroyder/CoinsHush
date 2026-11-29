from dataclasses import dataclass

from models.finance import CURRENCIES

DEFAULT_LANGUAGE = 'system'
DEFAULT_THEME = 'Dark'
DEFAULT_CURRENCY = 'RUB'
LANGUAGES = ('system', 'ru', 'en')
THEMES = ('Light', 'Dark')


@dataclass
class Settings:
    '''Настройки приложения.'''
    language: str = DEFAULT_LANGUAGE
    theme: str = DEFAULT_THEME
    currency: str = DEFAULT_CURRENCY


def validate_language(language: str) -> str:
    '''Возвращает поддерживаемый код языка.'''
    return language if language in LANGUAGES else DEFAULT_LANGUAGE


def validate_theme(theme: str) -> str:
    '''Возвращает поддерживаемое название темы.'''
    return theme if theme in THEMES else DEFAULT_THEME


def validate_currency(currency: str) -> str:
    '''Возвращает поддерживаемый код валюты.'''
    return currency if currency in CURRENCIES else DEFAULT_CURRENCY
