import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from model import predict_match

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "WELCOME TO PUNTORA X ⚽\nUse /predict HOME_XG AWAY_XG"
    )

async def predict(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        home_xg = float(context.args[0])
        away_xg = float(context.args[1])

        result = predict_match(home_xg, away_xg)

        await update.message.reply_text(str(result))
    except (IndexError, ValueError):
        await update.message.reply_text(
            "FORMAT: /predict 1.5 1.0"
        )
    except Exception as error:
        await update.message.reply_text(
            f"Prediction error: {error}"
        )

def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN is missing")

    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("predict", predict))
    app.run_polling()

if __name__ == "__main__":
    main()