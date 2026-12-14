from tg_bot.loader import bot

from tg_bot.states import CategoryStates, CategoryUpdateStates
from tg_bot.states import ProductStates, ProductUpdateStates
from telebot.states.sync import StateContext

from telebot import types
from tg_bot.keyboards import reply, inline

from database.managers.base import BaseManager

db_manager = BaseManager()


# Приветсвие для администратора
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


# Категории -> Добавить
@bot.message_handler(is_admin=True,
                     func=lambda message: message.text == 'Добавить',
                     state=CategoryStates.start)
def add_category(message: types.Message, state: StateContext):
    chat_id = message.chat.id
    bot.send_message(chat_id, 'Введите название категории')
    state.set(CategoryStates.name)


# Категории -> Добавить -> Создать
@bot.message_handler(is_admin=True,
                     state=CategoryStates.name, )
def insert_category(message: types.Message, state: StateContext):
    chat_id = message.chat.id
    db_manager.manage('INSERT INTO categories(name) VALUES (%s)',
                      message.text, commit=True)
    bot.send_message(chat_id, f'Категория "{message.text}" создана')
    state.delete()


# Категории -> Просмотреть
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


# Категории -> Просмотреть -> Изменить
@bot.callback_query_handler(func=lambda call: call.data.startswith('category_update'))
def handle_category_update(call: types.CallbackQuery, state: StateContext):
    category_id = int(call.data.split(':')[-1])
    state.add_data(category_id=category_id)
    state.set(CategoryUpdateStates.name)
    bot.send_message(call.message.chat.id,
                     'Введите новое название категории')


# Категории -> Просмотреть -> Изменить -> Название категории изменено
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


# Категории -> Просмотреть -> Удалить -> Категория удалена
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


# Продукты -> Добавить -> Название
@bot.message_handler(is_admin=True,
                     func=lambda message: message.text == 'Добавить',
                     state=ProductStates.start)
def handle_add_product(message: types.Message, state: StateContext):
    state.set(ProductStates.name)
    chat_id = message.chat.id
    bot.send_message(chat_id, 'Введите название продукта')


# Продукты -> Добавить -> Количество
@bot.message_handler(is_admin=True, state=ProductStates.name)
def get_name_set_quantity(message: types.Message, state: StateContext):
    state.add_data(product_name=message.text)
    state.set(ProductStates.quantity)
    bot.send_message(message.chat.id,
                     'Введите количество добавляемого продукта')


# Продукты -> Добавить -> Цена
@bot.message_handler(is_admin=True, state=ProductStates.quantity)
def get_quantity_set_price(message: types.Message, state: StateContext):
    state.add_data(product_quantity=message.text)
    state.set(ProductStates.price)
    bot.send_message(message.chat.id,
                     'Введите цену добавляемого продукта')


# Продукты -> Добавить -> Категория
@bot.message_handler(is_admin=True, state=ProductStates.price)
def get_price_set_category_id(message: types.Message, state: StateContext):
    state.add_data(product_price=message.text)
    state.set(ProductStates.category_id)
    categories = db_manager.manage('SELECT name FROM categories;',
                                   fetchall=True)
    bot.send_message(message.chat.id,
                     'Укажите категорию для добавляемого продукта',
                     reply_markup=reply.categories_kb(categories))


# Продукты -> Добавить -> Название, Количество, Цена, Категория -> Продукт создан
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
        product_id = db_manager.manage('''
        INSERT INTO products (name, quantity, price, category_id) 
        VALUES (%s, %s, %s, %s) returning id;
        ''', p_name, p_quantity, p_price, category_id.get('id'),
                                       commit=True, fetchone=True)
        bot.send_message(chat_id, f'''
Название продукта: <i>{p_name}</i>
Количество продукта: <b>{p_quantity}</b>
Цена продукта: <b>{p_price}</b>
Категория: <i>{message.text}</i>
''', reply_markup=inline.product_actions_kb(product_id.get('id')))
        state.delete()


# Продукты -> Просмотреть -> Изменить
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
Количество продукта: <b>{product.get('quantity')}</b>
Цена продукта: <b>{product.get('price')}</b>
Категория: <i>{product.get('category_name')}</i>
    ''', reply_markup=inline.product_actions_kb(product.get('id')))


# Продукты -> Просмотреть -> Удалить -> Продукт удален
@bot.callback_query_handler(func=lambda call: call.data.startswith('product_delete'))
def delete_product(call: types.CallbackQuery, state: StateContext):
    chat_id = call.message.chat.id
    product_id = int(call.data.split(':')[-1])
    db_manager.manage('DELETE FROM products WHERE id = %s',
                      product_id, commit=True)
    bot.send_message(chat_id,
                     'Продукт удален',
                     reply_markup=reply.admin_kb())


# Продукты -> Просмотреть -> Изменить
@bot.callback_query_handler(func=lambda call: call.data.startswith('product_update'))
def update_product(call: types.CallbackQuery, state: StateContext):
    chat_id = call.message.chat.id
    product_id = int(call.data.split(':')[-1])
    message_id = call.message.message_id
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text='Выберите поле для редактирования',
        reply_markup=inline.product_update_kb(product_id)
    )


# Продукты -> Просмотреть -> Изменить -> Название
@bot.callback_query_handler(func=lambda call: call.data.startswith('product_name_update'))
def get_new_name(call: types.CallbackQuery, state: StateContext):
    chat_id = call.message.chat.id
    product_id = int(call.data.split(':')[-1])
    state.add_data(product_id=product_id)
    state.set(ProductUpdateStates.name)
    message_id = call.message.message_id
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text='Введите новое название продукта',
        reply_markup=None
    )


# Продукты -> Просмотреть -> Изменить -> Название -> Название изменено
@bot.message_handler(is_admin=True, state=ProductUpdateStates.name)
def save_new_name(message: types.Message, state: StateContext):
    chat_id = message.chat.id
    with bot.retrieve_data(chat_id) as data:
        product_id = data.get('product_id')
    product = db_manager.manage('''
    UPDATE products SET name = %s 
    WHERE id = %s returning name, quantity, price, category_id
    ''', message.text, product_id, commit=True, fetchone=True)
    category_name = db_manager.manage(
        'SELECT name FROM categories WHERE id = %s;',
        product.get('category_id'), fetchone=True, )
    bot.send_message(chat_id, f'''
Название продукта: <i>{product.get('name')}</i>
Количество продукта: <b>{product.get('quantity')}</b>
Цена продукта: <b>{product.get('price')}</b>
Категория: <i>{category_name.get('name')}</i>
''', reply_markup=inline.product_actions_kb(product_id))
    state.delete()


# Продукты -> Просмотреть -> Изменить -> Количетсво
@bot.callback_query_handler(func=lambda call: call.data.startswith('product_quantity_update'))
def get_new_quantity(call: types.CallbackQuery, state: StateContext):
    chat_id = call.message.chat.id
    product_id = int(call.data.split(':')[-1])
    state.add_data(product_id=product_id)
    state.set(ProductUpdateStates.quantity)
    message_id = call.message.message_id
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text='Введите новое количество продукта',
        reply_markup=None
    )


# Продукты -> Просмотреть -> Изменить -> Количество -> Количество изменено
@bot.message_handler(is_admin=True, state=ProductUpdateStates.quantity)
def save_new_quantity(message: types.Message, state: StateContext):
    chat_id = message.chat.id
    with bot.retrieve_data(chat_id) as data:
        product_id = data.get('product_id')
    product = db_manager.manage('''
    UPDATE products SET quantity = %s 
    WHERE id = %s returning name, quantity, price, category_id
    ''', message.text, product_id, commit=True, fetchone=True)
    category_name = db_manager.manage(
        'SELECT name FROM categories WHERE id = %s;',
        product.get('category_id'), fetchone=True, )
    bot.send_message(chat_id, f'''
Название продукта: <i>{product.get('name')}</i>
Количество продукта: <b>{product.get('quantity')}</b>
Цена продукта: <b>{product.get('price')}</b>
Категория: <i>{category_name.get('name')}</i>
''', reply_markup=inline.product_actions_kb(product_id))
    state.delete()


# Продукты -> Просмотреть -> Изменить -> Цена
@bot.callback_query_handler(func=lambda call: call.data.startswith('product_price_update'))
def get_new_price(call: types.CallbackQuery, state: StateContext):
    chat_id = call.message.chat.id
    product_id = int(call.data.split(':')[-1])
    state.add_data(product_id=product_id)
    state.set(ProductUpdateStates.price)
    message_id = call.message.message_id
    bot.edit_message_text(
        chat_id=chat_id,
        message_id=message_id,
        text='Введите новую цену продукта',
        reply_markup=None
    )


# Продукты -> Просмотреть -> Изменить -> Цена -> Цена изменена
@bot.message_handler(is_admin=True, state=ProductUpdateStates.price)
def save_new_price(message: types.Message, state: StateContext):
    chat_id = message.chat.id
    with bot.retrieve_data(chat_id) as data:
        product_id = data.get('product_id')
    product = db_manager.manage('''
    UPDATE products SET price = %s 
    WHERE id = %s returning name, quantity, price, category_id
    ''', message.text, product_id, commit=True, fetchone=True)
    category_name = db_manager.manage(
        'SELECT name FROM categories WHERE id = %s;',
        product.get('category_id'), fetchone=True, )
    bot.send_message(chat_id, f'''
Название продукта: <i>{product.get('name')}</i>
Количество продукта: <b>{product.get('quantity')}</b>
Цена продукта: <b>{product.get('price')}</b>
Категория: <i>{category_name.get('name')}</i>
''', reply_markup=inline.product_actions_kb(product_id))
    state.delete()


# Пользователи
@bot.message_handler(is_admin=True, func=lambda message: message.text == 'Пользователи')
def handle_users(message: types.Message):
    bot.send_message(message.chat.id, 'Выберите действие над пользователями',
                     reply_markup=reply.admin_actions_kb())
