import sqlite3

from data_base.init_db import Database
from models.finance import FinanceRecord


class FinanceRepository:
    '''Хранит и читает записи о расходах.'''
    def __init__(self, database: Database) -> None:
        self.database = database

    def add_record(self, record: FinanceRecord) -> None:
        '''Сохраняет запись о расходе.'''
        with self.database.connect() as connection:
            connection.execute(
                '''
                INSERT INTO records (amount, category, currency, created_at)
                VALUES (?, ?, ?, ?)
                ''',
                (
                    record.amount,
                    record.category,
                    record.currency,
                    record.created_at,
                ),
            )

    def list_recent(self, limit: int = 20) -> list[FinanceRecord]:
        '''Возвращает последние записи о расходах.'''
        with self.database.connect() as connection:
            cursor = connection.execute(
                '''
                SELECT id, amount, category, currency, created_at
                FROM records
                ORDER BY created_at DESC, id DESC
                LIMIT ?
                ''',
                (limit,),
            )
            rows = cursor.fetchall()
        return [self.create_record_from_row(row) for row in rows]

    def list_since(self, start_timestamp: str) -> list[FinanceRecord]:
        '''Возвращает записи, созданные после указанного времени.'''
        with self.database.connect() as connection:
            cursor = connection.execute(
                '''
                SELECT id, amount, category, currency, created_at
                FROM records
                WHERE created_at >= ?
                ORDER BY created_at DESC, id DESC
                ''',
                (start_timestamp,),
            )
            rows = cursor.fetchall()
        return [self.create_record_from_row(row) for row in rows]

    @staticmethod
    def create_record_from_row(row: sqlite3.Row) -> FinanceRecord:
        '''Создаёт запись из строки базы данных.'''
        return FinanceRecord(
            amount=row['amount'],
            category=row['category'],
            currency=row['currency'],
            created_at=row['created_at'],
            record_id=row['id'],
        )
