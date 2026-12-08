from telebot import TeleBot
import telebot
import logging

from settings.loader import settings
from .filters import IsAdmin

logger = telebot.logger
logger.setLevel(logging.DEBUG)

bot = TeleBot(settings.bot.token, parse_mode='HTML')
bot.add_custom_filter(IsAdmin())