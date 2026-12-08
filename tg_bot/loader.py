from telebot import TeleBot
import telebot
import logging

from telebot.storage import StateMemoryStorage
from telebot.states.sync import StateMiddleware
from telebot.custom_filters import StateFilter

from settings.loader import settings
from .filters import IsAdmin

logger = telebot.logger
logger.setLevel(logging.DEBUG)

bot = TeleBot(settings.bot.token, parse_mode='HTML',
              state_storage = StateMemoryStorage(),
              use_class_middlewares=True,)

bot.add_custom_filter(IsAdmin())
bot.add_custom_filter(StateFilter(bot))
bot.setup_middleware(StateMiddleware(bot))