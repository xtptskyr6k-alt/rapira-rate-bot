import os
import requests
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
RENDER_URL = os.getenv("RENDER_URL")  # например: rapira-rate-bot.onrender.com
PORT = int(os.getenv("PORT", 8443))

RAPIRA_RATES_URL = "https://api.rapira.net/open/market/rates"


def get_usdt_rate():
    response = requests.get(RAPIRA_RATES_URL, timeout=10)
    response.raise_for_status()
    pairs = response.json()["data"]

    for pair in pairs:
        if pair.get("symbol") == "USDT/RUB":
            return {
                "buy": pair["askPrice"],
                "sell": pair["bidPrice"],
                "change": round(pair["chg"] * 100, 2),
            }
    raise ValueError("Пара USDT/RUB не найдена")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! 👋\n\n"
        "Используй /rate чтобы узнать текущий курс USDT на Рапире."
    )


async def rate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        data = get_usdt_rate()
        change_emoji = "📈" if data["change"] >= 0 else "📉"
        sign = "+" if data["change"] >= 0 else ""

        text = (
            f"💵 <b>Курс USDT/RUB на Рапире</b>\n\n"
            f"Купить: <b>{data['buy']} ₽</b>\n"
            f"Продать: <b>{data['sell']} ₽</b>\n\n"
            f"{change_emoji} За 24ч: {sign}{data['change']}%"
        )
        await update.message.reply_text(text, parse_mode="HTML")

    except Exception as e:
        await update.message.reply_text("⚠️ Не удалось получить курс. Попробуй через минуту.")
        print(f"Ошибка: {e}")


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("rate", rate))

    if RENDER_URL:
        # На Render — webhook режим
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            webhook_url=f"https://{RENDER_URL}/{BOT_TOKEN}",
            url_path=BOT_TOKEN,
        )
    else:
        # Локально — обычный polling
        print("Бот запущен локально...")
        app.run_polling()


if __name__ == "__main__":
    main()
