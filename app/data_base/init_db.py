import os
import sqlite3
from contextlib import contextmanager
from typing import Iterator

from kivy.app import App

DATABASE_NAME = 'coinshush.sqlite3'


class Database:
    '''Обёртка базы данных SQLite.'''
    def __init__(self, database_path: str) -> None:
        self.database_path = database_path

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        '''Открывает соединение и сохраняет изменения.'''
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()


def get_database_path() -> str:
    '''Возвращает путь к доступной для записи базе данных.'''
    app = App.get_running_app()
    directory = getattr(app, 'user_data_dir', '') or os.path.dirname(__file__)
    os.makedirs(directory, exist_ok=True)
    return os.path.join(directory, DATABASE_NAME)


def initialize_database(database: Database) -> None:
    '''Создаёт таблицы, если они не существуют.'''
    with database.connect() as connection:
        connection.execute(
            '''
            CREATE TABLE IF NOT EXISTS records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                currency TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            '''
        )
        connection.execute(
            '''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            '''
        )
