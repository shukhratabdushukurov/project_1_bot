from telebot.states import State, StatesGroup

class CategoryStates(StatesGroup):
    start = State()

    name = State()

