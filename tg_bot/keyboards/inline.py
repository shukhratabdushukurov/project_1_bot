from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


def category_actions_kb(category_id):
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton('Изменить', callback_data=f'category_update:{category_id}'),
        InlineKeyboardButton('Удалить', callback_data=f'category_delete:{category_id}'),
    )
    return kb

def product_actions_kb(product_id):
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton('Изменить', callback_data=f'product_update:{product_id}'),
        InlineKeyboardButton('Удалить', callback_data=f'product_delete:{product_id}'),
    )
    return kb

def product_update_kb(product_id):
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton('Название', callback_data=f'product_name_update:{product_id}'),
        InlineKeyboardButton('Количество', callback_data=f'product_quantity_update:{product_id}'),
        InlineKeyboardButton('Цена', callback_data=f'product_price_update:{product_id}'),
        InlineKeyboardButton('Категория', callback_data=f'product_category_update:{product_id}'),
    )
    return kb