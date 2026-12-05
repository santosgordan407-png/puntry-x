import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from model import calculate_markets, top_scorelines

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("WELCOME TO PUNTORA X ⚽")

async def predict(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        home = float(context.args[0])
        away = float(context.args[1])

        if home < 0 or away < 0:
            raise ValueError

        markets = calculate_markets(home, away)
        scores = top_scorelines(home, away)

        message = "PUNTORA X ⚽\n\nMARKETS:\n"

        for name, probability in markets.items():
            message += f"{name}: {probability * 100:.1f}%\n"

        message += "\n80%+ PICKS:\n"
        picks = [
            f"{name}: {probability * 100:.1f}%"
            for name, probability in markets.items()
            if probability >= 0.80
        ]
        message += "\n".join(picks) if picks else "NONE"

        message += "\n\nTOP SCORELINES:\n"
        for item in scores:
            message += f"{item['score']}: {item['probability'] * 100:.1f}%\n"

        await update.message.reply_text(message)

    except (IndexError, ValueError):
        await update.message.reply_text("USE: /predict 1.5 1.0")

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN IS MISSING")

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("predict", predict))
    app.run_polling()

if __name__ == "__main__":
    main()