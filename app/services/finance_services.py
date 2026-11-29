from datetime import datetime, timedelta

from models.finance import (
    CATEGORIES,
    CUSTOM_CATEGORY,
    FinanceRecord,
    SpendingSummary,
    create_timestamp,
    normalize_custom_category,
    parse_amount,
)
from repositories.finance_repository import FinanceRepository


class FinanceService:
    '''Управляет операциями с расходами.'''
    def __init__(self, repository: FinanceRepository) -> None:
        self.repository = repository

    def save_expense(
        self,
        amount_text: str,
        category_key: str,
        currency_code: str,
        custom_category_text: str = '',
    ) -> FinanceRecord:
        '''Проверяет и сохраняет новый расход.'''
        amount = parse_amount(amount_text)
        category_name = self.resolve_category(
            category_key, custom_category_text
        )
        record = FinanceRecord(
            amount=amount,
            category=category_name,
            currency=currency_code,
            created_at=create_timestamp(),
        )
        self.repository.add_record(record)
        return record

    def resolve_category(
        self, category_key: str, custom_category_text: str
    ) -> str:
        '''Возвращает итоговое название категории расхода.'''
        if category_key == CUSTOM_CATEGORY:
            return normalize_custom_category(custom_category_text)
        if category_key not in CATEGORIES:
            raise ValueError('Unknown category.')
        return category_key

    def calculate_period_start(self, period_key: str) -> str:
        '''Возвращает время начала выбранного периода.'''
        current_time = datetime.now()
        midnight = current_time.replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        if period_key == 'day':
            start_time = midnight
        elif period_key == 'week':
            start_time = midnight - timedelta(days=current_time.weekday())
        elif period_key == 'month':
            start_time = midnight.replace(day=1)
        elif period_key == 'all':
            return ''
        else:
            raise ValueError('Unknown period.')
        return start_time.isoformat(timespec='seconds')

    def get_summary(self, period_key: str) -> SpendingSummary:
        '''Считает суммы расходов за выбранный период.'''
        records = self.repository.list_since(
            self.calculate_period_start(period_key)
        )
        summary = SpendingSummary(record_count=len(records))
        for record in records:
            currency_total = summary.totals_by_currency.get(
                record.currency, 0.0
            )
            currency_total += record.amount
            summary.totals_by_currency[record.currency] = round(
                currency_total, 2
            )
            category_totals = summary.categories_by_currency.setdefault(
                record.currency, {}
            )
            category_total = category_totals.get(record.category, 0.0)
            category_totals[record.category] = round(
                category_total + record.amount, 2
            )
        return summary

    def get_recent_records(self) -> list[FinanceRecord]:
        '''Возвращает недавние расходы.'''
        return self.repository.list_recent()
