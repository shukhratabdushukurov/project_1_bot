from telebot import TeleBot
import telebot
import logging

from settings.loader import settings

logger = telebot.logger
logger.setLevel(logging.INFO)

bot = TeleBot(settings.bot.token, parse_mode='HTML')