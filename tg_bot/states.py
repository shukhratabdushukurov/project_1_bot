from telebot.states import State, StatesGroup

class CategoryStates(StatesGroup):
    start = State()

    name = State()

class CategoryUpdateStates(StatesGroup):
    name = State()

class ProductStates(StatesGroup):
    start = State()
    name = State()
    quantity = State()
    price = State()
    category_id = State()

class ProductUpdateStates(StatesGroup):
    name = State()
    quantity = State()
    price = State()
    category_id = State()
