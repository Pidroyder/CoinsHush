from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation

CATEGORIES = (
    'food',
    'transport',
    'home_category',
    'entertainment',
    'health',
    'shopping',
    'other',
)
CUSTOM_CATEGORY = 'other'
CURRENCIES = (
    'RUB',
    'USD',
    'EUR',
    'GBP',
    'CNY',
    'JPY',
    'TRY',
    'INR',
    'BRL',
    'KZT',
    'UAH',
    'PLN',
    'CHF',
    'CAD',
    'AUD',
    'AED',
    'SAR',
    'KRW',
    'SGD',
    'MXN',
    'AMD',
    'ARS',
    'AZN',
    'BDT',
    'BGN',
    'BHD',
    'BOB',
    'BYN',
    'CLP',
    'COP',
    'CRC',
    'CZK',
    'DKK',
    'DOP',
    'EGP',
    'FJD',
    'GEL',
    'GHS',
    'GTQ',
    'HKD',
    'HUF',
    'IDR',
    'ILS',
    'ISK',
    'JOD',
    'KES',
    'KGS',
    'KWD',
    'LKR',
    'MAD',
    'MDL',
    'MKD',
    'MYR',
    'NGN',
    'NOK',
    'NPR',
    'NZD',
    'OMR',
    'PEN',
    'PHP',
    'QAR',
    'RON',
    'RSD',
    'SBD',
    'SEK',
    'THB',
    'TJS',
    'TND',
    'TWD',
    'UYU',
    'UZS',
    'VND',
    'VUV',
    'ZAR',
)
CURRENCY_SYMBOLS = {
    'AED': 'د.إ',
    'AMD': '֏',
    'ARS': 'AR$',
    'AUD': 'A$',
    'AZN': '₼',
    'BDT': '৳',
    'BGN': 'лв',
    'BHD': 'BD',
    'BOB': 'Bs',
    'BRL': 'R$',
    'BYN': 'Br',
    'CAD': 'C$',
    'CHF': 'CHF',
    'CLP': 'CLP$',
    'CNY': '¥',
    'COP': 'COL$',
    'CRC': '₡',
    'CZK': 'Kč',
    'DOP': 'RD$',
    'DKK': 'kr',
    'EGP': 'E£',
    'EUR': '€',
    'FJD': 'FJ$',
    'GBP': '£',
    'GEL': '₾',
    'GHS': 'GH₵',
    'GTQ': 'Q',
    'HKD': 'HK$',
    'HUF': 'Ft',
    'IDR': 'Rp',
    'ILS': '₪',
    'INR': '₹',
    'ISK': 'kr',
    'JOD': 'JD',
    'JPY': '¥',
    'KES': 'KSh',
    'KGS': 'сом',
    'KRW': '₩',
    'KWD': 'KD',
    'KZT': '₸',
    'LKR': 'Rs',
    'MAD': 'DH',
    'MDL': 'L',
    'MKD': 'ден',
    'MXN': 'MX$',
    'MYR': 'RM',
    'NGN': '₦',
    'NOK': 'kr',
    'NPR': 'Rs',
    'NZD': 'NZ$',
    'OMR': 'ر.ع.',
    'PEN': 'S/',
    'PHP': '₱',
    'PLN': 'zł',
    'QAR': 'QR',
    'RON': 'lei',
    'RSD': 'дин',
    'RUB': '₽',
    'SAR': '﷼',
    'SBD': 'SI$',
    'SEK': 'kr',
    'SGD': 'S$',
    'THB': '฿',
    'TJS': 'сом',
    'TND': 'د.ت',
    'TRY': '₺',
    'TWD': 'NT$',
    'UAH': '₴',
    'USD': '$',
    'UYU': '$U',
    'UZS': 'so\'m',
    'VND': '₫',
    'VUV': 'VT',
    'ZAR': 'R',
}
MAX_CUSTOM_CATEGORY_LENGTH = 40


@dataclass
class FinanceRecord:
    '''Запись о расходе.'''
    amount: float
    category: str
    currency: str
    created_at: str
    record_id: int | None = None


@dataclass
class SpendingSummary:
    '''Сводка расходов за период.'''
    record_count: int = 0
    totals_by_currency: dict[str, float] = field(default_factory=dict)
    categories_by_currency: dict[str, dict[str, float]] = field(
        default_factory=dict
    )


def create_timestamp() -> str:
    '''Возвращает текущее локальное время.'''
    return datetime.now().isoformat(timespec='seconds')


def normalize_custom_category(category_text: str) -> str:
    '''Очищает и ограничивает название своей категории.'''
    category_name = ' '.join(category_text.split())
    if not category_name:
        raise ValueError('Category name is empty.')
    return category_name[:MAX_CUSTOM_CATEGORY_LENGTH]


def parse_amount(amount_text: str) -> float:
    '''Преобразует введённую сумму в положительное число.'''
    normalized_text = amount_text.strip().replace(',', '.')
    try:
        amount = Decimal(normalized_text)
    except InvalidOperation:
        raise ValueError('Amount is not a number.') from None
    if not amount.is_finite() or amount <= 0:
        raise ValueError('Amount must be positive.')
    return float(amount.quantize(Decimal('0.01')))


def format_amount(amount: float, currency: str) -> str:
    '''Форматирует сумму с символом валюты.'''
    symbol = CURRENCY_SYMBOLS.get(currency, currency)
    formatted_number = f'{amount:,.2f}'
    formatted_number = formatted_number.replace(',', ' ').replace('.', ',')
    return f'{formatted_number} {symbol}'
