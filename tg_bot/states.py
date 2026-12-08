from telebot.states import State, StatesGroup

class CategoryStates(StatesGroup):
    start = State()

    name = State()

class CategoryUpdateStates(StatesGroup):
    name = State()