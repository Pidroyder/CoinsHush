from data_base.init_db import Database


class SettingsRepository:
    '''Хранит и читает настройки в виде пар ключ-значение.'''
    def __init__(self, database: Database) -> None:
        self.database = database

    def get_value(self, key: str, default: str) -> str:
        '''Возвращает значение настройки или значение по умолчанию.'''
        with self.database.connect() as connection:
            cursor = connection.execute(
                'SELECT value FROM settings WHERE key = ?', (key,)
            )
            row = cursor.fetchone()
        return row['value'] if row else default

    def save_value(self, key: str, value: str) -> None:
        '''Сохраняет значение настройки.'''
        with self.database.connect() as connection:
            connection.execute(
                '''
                INSERT INTO settings (key, value) VALUES (?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value
                ''',
                (key, value),
            )
