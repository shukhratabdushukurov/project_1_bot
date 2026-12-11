from telebot import types

def admin_kb():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)

    kb.add(
        types.KeyboardButton('Категории'),
        types.KeyboardButton('Продукты'),
        types.KeyboardButton('Пользователи'),
    )
    return kb

def admin_actions_kb():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)

    kb.add(
        types.KeyboardButton('Добавить'),
        types.KeyboardButton('Просмотреть'),
    )
    return kb

def categories_kb(categories):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for category in categories:
        kb.add(
            types.KeyboardButton(category.get('name'))
        )
    return kb