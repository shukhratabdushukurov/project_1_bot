from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton


def category_actions_kb(category_id):
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton('Изменить', callback_data=f'category_update:{category_id}'),
        InlineKeyboardButton('Удалить', callback_data=f'category_delete:{category_id}'),
    )
    return kb