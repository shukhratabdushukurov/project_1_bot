from settings.loader import settings
from tg_bot.loader import bot
from tg_bot.handlers import user, admin
from database.managers.base import TableManager, table_manager


def main():
    print('Приложение запущено. Начинается проверка компонентов и запуск бота.')
    print('Наличие таблицы users -', table_manager.is_table_exists('users').get('exists'))
    print('Наличие таблицы categories -', table_manager.is_table_exists('categories').get('exists'))
    print('Наличие таблицы products -', table_manager.is_table_exists('products').get('exists'))
    table_manager.create_tables()
    # print(table_manager.manage('SELECT * FROM categories;', fetchall=True))
    bot.infinity_polling()


main()
