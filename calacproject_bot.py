import logging
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler
)

# Включаем логирование
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Состояния для ConversationHandler
CALCULATE = range(1)

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[KeyboardButton("🧮 Открыть калькулятор")]]
    reply_markup = ReplyKeyboardMarkup(keyboard, resize_keyboard=True, one_time_keyboard=False)
    await update.message.reply_text(
        "Привет! 👋 Я — ваш персональный помощник.\n"
        "Нажмите кнопку ниже, чтобы воспользоваться калькулятором.",
        reply_markup=reply_markup
    )

# Обработка запроса на калькулятор
async def open_calculator(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Введите математическое выражение (например: `2 + 3`, `10 * 5`, `15 / 3`):\n"
        "Поддерживаются операции: `+`, `-`, `*`, `/`.\n"
        "Чтобы выйти, отправьте /cancel."
    )
    return CALCULATE

# Вычисление выражения
async def calculate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    expr = update.message.text.strip()

    # Ограничиваем символы для безопасности
    allowed_chars = set("0123456789+-*/(). ")
    if not all(c in allowed_chars for c in expr):
        await update.message.reply_text("⚠️ Недопустимые символы. Используйте только цифры и операторы: + - * /")
        return CALCULATE

    try:
        # Безопасное вычисление (в реальном проекте лучше использовать ast или парсер!)
        result = eval(expr, {"__builtins__": {}}, {})
        await update.message.reply_text(f"Результат: `{expr} = {result}`", parse_mode="Markdown")
    except ZeroDivisionError:
        await update.message.reply_text("❌ Ошибка: деление на ноль!")
    except Exception as e:
        await update.message.reply_text("❌ Некорректное выражение. Попробуйте ещё раз (например: `5 + 7`).")

    return CALCULATE

# Отмена калькулятора
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Калькулятор закрыт. Чтобы вернуться, нажмите /start.")
    return ConversationHandler.END

# Главная функция
def main():
   
    TOKEN = "NN"

    application = Application.builder().token(TOKEN).build()

    # ConversationHandler для калькулятора
    conv_handler = ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex("^🧮 Открыть калькулятор$"), open_calculator),
            CommandHandler("calc", open_calculator)
        ],
        states={
            CALCULATE: [MessageHandler(filters.TEXT & ~filters.COMMAND, calculate)]
        },
        fallbacks=[CommandHandler("cancel", cancel)]
    )

    application.add_handler(CommandHandler("start", start))
    application.add_handler(conv_handler)

    # Запуск бота
    print("Бот запущен...")
    application.run_polling()

if __name__ == "__main__":
    main()