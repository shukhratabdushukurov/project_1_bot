from tg_bot.loader import bot

from tg_bot.states import CategoryStates, CategoryUpdateStates
from telebot.states.sync import StateContext

from telebot import types
from tg_bot.keyboards import reply, inline

from database.managers.base import BaseManager

db_manager = BaseManager()


@bot.message_handler(is_admin=True, commands=['start'])
def admin_start(message: types.Message):
    bot.send_message(message.chat.id, 'Здравствуйте Администратор',
                     reply_markup=reply.admin_kb())


# Категории
@bot.message_handler(is_admin=True, func=lambda message: message.text == 'Категории')
def handle_categories(message: types.Message, state: StateContext):
    state.set(CategoryStates.start)
    bot.send_message(message.chat.id, 'Выберите действие над категориями',
                     reply_markup=reply.admin_actions_kb())


@bot.message_handler(is_admin=True,
                     func=lambda message: message.text == 'Добавить',
                     state=CategoryStates.start)
def add_category(message: types.Message, state: StateContext):
    chat_id = message.chat.id
    bot.send_message(chat_id, 'Введите название категории')
    state.set(CategoryStates.name)


@bot.message_handler(is_admin=True,
                     state=CategoryStates.name, )
def insert_category(message: types.Message, state: StateContext):
    chat_id = message.chat.id
    db_manager.manage('INSERT INTO categories(name) VALUES (%s)',
                      message.text, commit=True)
    bot.send_message(chat_id, f'Категория "{message.text}" создана')
    state.delete()


@bot.message_handler(is_admin=True,
                     func=lambda message: message.text == 'Просмотреть',
                     state=CategoryStates.start)
def show_category(message: types.Message):
    chat_id = message.chat.id
    categories = db_manager.manage('SELECT * FROM categories;',
                                   fetchall=True)
    for category in categories:
        bot.send_message(chat_id,
                         f'ID: {category.get('id')}\nНаименование категории: {category.get('name')}',
                         reply_markup=inline.category_actions_kb(category.get('id')))


@bot.callback_query_handler(func=lambda call: call.data.startswith('category_update'))
def handle_category_update(call: types.CallbackQuery, state: StateContext):
    category_id = int(call.data.split(':')[-1])
    state.add_data(category_id=category_id)
    state.set(CategoryUpdateStates.name)
    bot.send_message(call.message.chat.id, 'Введите новое название категории')


@bot.message_handler(is_admin=True,
                     state=CategoryUpdateStates.name)
def update_category(message: types.Message, state: StateContext):
    with bot.retrieve_data(message.chat.id) as data:
        category_id = data.get('category_id')
    db_manager.manage('UPDATE categories SET name = %s WHERE id = %s',
                      message.text, category_id, commit=True)
    bot.send_message(message.chat.id, 'Название категории изменено',
                     reply_markup=reply.admin_kb())
    state.delete()


@bot.callback_query_handler(func=lambda call: call.data.startswith('category_delete'))
def handle_category_delete(call: types.CallbackQuery, ):
    category_id = int(call.data.split(':')[-1])
    db_manager.manage('DELETE FROM categories WHERE id = %s',
                      category_id, commit=True)
    bot.send_message(call.message.chat.id, 'Категория удалена', reply_markup=reply.admin_kb())


# Продукты
@bot.message_handler(is_admin=True, func=lambda message: message.text == 'Продукты')
def handle_products(message: types.Message):
    bot.send_message(message.chat.id, 'Выберите действие над продуктами',
                     reply_markup=reply.admin_actions_kb())


# Пользователи
@bot.message_handler(is_admin=True, func=lambda message: message.text == 'Пользователи')
def handle_users(message: types.Message):
    bot.send_message(message.chat.id, 'Выберите действие над пользователями',
                     reply_markup=reply.admin_actions_kb())
