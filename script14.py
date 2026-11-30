import sqlite3
from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

DB = "quiz.db"


def create_table():
    conn = sqlite3.connect(DB)
    conn.execute("""CREATE TABLE IF NOT EXISTS scores (
        user_id INTEGER PRIMARY KEY,
        score INTEGER DEFAULT 0
    )""")
    conn.commit()
    conn.close()

    conn.close()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["Обрусевший", "Татарин"],
        ["Казах"],
        ["/score"]
    ]
    markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    await update.message.reply_text(
        "Викторина!\n\nКакая нация у Сискандера?",
        reply_markup=markup
    )


async def show_score(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    conn = sqlite3.connect(DB)
    row = conn.execute("SELECT score FROM scores WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()

    points = row[0] if row else 0ДДДДДДДДДДДДЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮЮ
    await update.message.reply_text(f"Твоих правильных ответов: {points}")


async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    conn = sqlite3.connect(DB)

    if text == "Обрусевший":
        conn.execute("""
            INSERT INTO scores (user_id, score) VALUES (?, 1)
            ON CONFLICT(user_id) DO UPDATE SET score = score + 1
        """, (user_id,))
        conn.commit()
        await update.message.reply_text("Верно! Ты Тигр")
    elif text == "Татарин":
        await update.message.reply_text("Ты уже близок к разгатке")
    else:
        await update.message.reply_text("Неверно. Но было бы славно.")

    conn.close()


def main():
    create_table()

    app = ApplicationBuilder().token("9142739994:AAFwx9O3H2r2EQWTvd3IHhd-y20pwRz-2K0").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("score", show_score))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_answer))

    print("Бот-викторина запущен...")
    app.run_polling()


if __name__ == "__main__":
    main()