import os
import tempfile
import unittest

from data_base.init_db import Database, initialize_database
from models.finance import CURRENCIES, CURRENCY_SYMBOLS
from repositories.finance_repository import FinanceRepository
from repositories.settings_repository import SettingsRepository
from services.finance_services import FinanceService
from services.settings_service import SettingsService


class FinanceServiceTest(unittest.TestCase):
    '''Тесты операций с расходами.'''
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = os.path.join(
            self.temporary_directory.name, 'coinshush.sqlite3'
        )
        self.database = Database(database_path)
        initialize_database(self.database)
        self.finance_service = FinanceService(
            FinanceRepository(self.database)
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_save_expense(self) -> None:
        record = self.finance_service.save_expense('12,50', 'food', 'RUB')
        self.assertEqual(record.amount, 12.5)
        self.assertEqual(record.category, 'food')

    def test_save_custom_category(self) -> None:
        record = self.finance_service.save_expense(
            '10', 'other', 'USD', '  Книги  '
        )
        self.assertEqual(record.category, 'Книги')

    def test_summary_groups_by_currency(self) -> None:
        self.finance_service.save_expense('10', 'food', 'RUB')
        self.finance_service.save_expense('5', 'transport', 'RUB')
        self.finance_service.save_expense('7', 'food', 'USD')
        summary = self.finance_service.get_summary('all')
        self.assertEqual(summary.record_count, 3)
        self.assertAlmostEqual(summary.totals_by_currency['RUB'], 15.0)
        self.assertAlmostEqual(summary.totals_by_currency['USD'], 7.0)

    def test_invalid_amount(self) -> None:
        with self.assertRaises(ValueError):
            self.finance_service.save_expense('-1', 'food', 'RUB')


class CurrencyCatalogTest(unittest.TestCase):
    '''Тесты каталога валют.'''
    def test_currency_symbols_match_codes(self) -> None:
        self.assertEqual(set(CURRENCIES), set(CURRENCY_SYMBOLS))


class SettingsServiceTest(unittest.TestCase):
    '''Тесты сохранённых настроек.'''
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        database_path = os.path.join(
            self.temporary_directory.name, 'settings.sqlite3'
        )
        self.database = Database(database_path)
        initialize_database(self.database)
        self.settings_service = SettingsService(
            SettingsRepository(self.database)
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_default_settings(self) -> None:
        settings = self.settings_service.load_settings()
        self.assertEqual(settings.language, 'system')
        self.assertEqual(settings.theme, 'Dark')
        self.assertEqual(settings.currency, 'RUB')

    def test_saved_settings(self) -> None:
        self.settings_service.save_language('ru')
        self.settings_service.save_theme('Dark')
        self.settings_service.save_currency('EUR')
        settings = self.settings_service.load_settings()
        self.assertEqual(settings.language, 'ru')
        self.assertEqual(settings.theme, 'Dark')
        self.assertEqual(settings.currency, 'EUR')


if __name__ == '__main__':
    unittest.main()
