from settings.loader import settings
from tg_bot.loader import bot
from tg_bot.handlers import user


def main():
    bot.infinity_polling()


main()
