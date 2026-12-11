from tg_bot.loader import bot

from tg_bot.states import CategoryStates, CategoryUpdateStates
from tg_bot.states import ProductStates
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
    bot.send_message(call.message.chat.id,
                     'Введите новое название категории')


@bot.message_handler(is_admin=True,
                     state=CategoryUpdateStates.name)
def update_category(message: types.Message, state: StateContext):
    with bot.retrieve_data(message.chat.id) as data:
        category_id = data.get('category_id')
    db_manager.manage('UPDATE categories SET name = %s WHERE id = %s',
                      message.text, category_id, commit=True)
    bot.send_message(message.chat.id,
                     'Название категории изменено',
                     reply_markup=reply.admin_kb())
    state.delete()


@bot.callback_query_handler(func=lambda call: call.data.startswith('category_delete'))
def handle_category_delete(call: types.CallbackQuery, ):
    category_id = int(call.data.split(':')[-1])
    db_manager.manage('DELETE FROM categories WHERE id = %s',
                      category_id, commit=True)
    bot.send_message(call.message.chat.id,
                     'Категория удалена',
                     reply_markup=reply.admin_kb())


# Продукты
@bot.message_handler(is_admin=True, func=lambda message: message.text == 'Продукты')
def handle_products(message: types.Message, state: StateContext):
    state.set(ProductStates.start)
    bot.send_message(message.chat.id,
                     'Выберите действие над продуктами',
                     reply_markup=reply.admin_actions_kb())


@bot.message_handler(is_admin=True,
                     func=lambda message: message.text == 'Добавить',
                     state=ProductStates.start)
def handle_add_product(message: types.Message, state: StateContext):
    state.set(ProductStates.name)
    chat_id = message.chat.id
    bot.send_message(chat_id, 'Введите название продукта')


@bot.message_handler(is_admin=True, state=ProductStates.name)
def get_name_set_quantity(message: types.Message, state: StateContext):
    state.add_data(product_name=message.text)
    state.set(ProductStates.quantity)
    bot.send_message(message.chat.id,
                     'Введите количество добавляемого продукта')


@bot.message_handler(is_admin=True, state=ProductStates.quantity)
def get_quantity_set_price(message: types.Message, state: StateContext):
    state.add_data(product_quantity=message.text)
    state.set(ProductStates.price)
    bot.send_message(message.chat.id,
                     'Введите цену добавляемого продукта')


@bot.message_handler(is_admin=True, state=ProductStates.price)
def get_price_set_category_id(message: types.Message, state: StateContext):
    state.add_data(product_price=message.text)
    state.set(ProductStates.category_id)
    categories = db_manager.manage('SELECT name FROM categories;',
                                   fetchall=True)
    bot.send_message(message.chat.id,
                     'Укажите категорию для добавляемого продукта',
                     reply_markup=reply.categories_kb(categories))


@bot.message_handler(is_admin=True,
                     func=lambda message: message.text in [
                         c.get('name') for c in db_manager.manage(
                             'SELECT name FROM categories;', fetchall=True)])
def create_product(message: types.Message, state: StateContext):
    chat_id = message.chat.id
    with bot.retrieve_data(chat_id) as data:
        p_name = data.get('product_name')
        p_quantity = data.get('product_quantity')
        p_price = data.get('product_price')
        category_id = db_manager.manage('SELECT id FROM categories WHERE name = %s;',
                                        message.text,
                                        fetchone=True)
        db_manager.manage('''
        INSERT INTO products (name, quantity, price, category_id) 
        VALUES (%s, %s, %s, %s);
        ''', p_name, p_quantity, p_price, category_id.get('id'),
                          commit=True)
        bot.send_message(chat_id, f'''
Название продукта: <i>{p_name}</i>
Количество продукта: <b>{p_quantity}</b>
Цена продукта: <b>{p_price}</b>
Категория: <i>{message.text}</i>
''',)
        state.delete()

@bot.message_handler(is_admin=True,
                     func=lambda message: message.text == 'Просмотреть',
                     state=ProductStates.start)
def show_product(message: types.Message):
    chat_id = message.chat.id
    products = db_manager.manage('''
                                SELECT products.id,
                                    products.name,
                                    products.quantity,
                                    products.price,
                                    categories.name AS category_name
                                FROM products
                                JOIN categories ON products.category_id = categories.id;
                                 ''', fetchall=True)
    for product in products:
        bot.send_message(chat_id, f'''
    Название продукта: <i>{product.get('name')}</i>
    Количество продукта: <i>{product.get('quantity')}</i>
    Цена продукта: <i>{product.get('price')}</i>
    Категория: <i>{product.get('category_name')}</i>
    ''', reply_markup=inline.product_actions_kb(product.get('id')))

# Пользователи
@bot.message_handler(is_admin=True, func=lambda message: message.text == 'Пользователи')
def handle_users(message: types.Message):
    bot.send_message(message.chat.id, 'Выберите действие над пользователями',
                     reply_markup=reply.admin_actions_kb())
