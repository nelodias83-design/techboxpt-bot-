import os
import json
import logging
from urllib.parse import unquote_plus

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Config
TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TOKEN:
    raise RuntimeError("Set TELEGRAM_TOKEN environment variable")

PRODUCTS_FILE = os.getenv("PRODUCTS_FILE", "products.json")

# Load products mapping (product_id -> dict with 'title' and 'message')
def load_products(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            # expected shape: { "p123": { "title": "Produto A", "message": "..." }, ... }
            return data
    except FileNotFoundError:
        logger.warning("Products file not found, using empty mapping.")
        return {}
    except Exception:
        logger.exception("Failed to load products file.")
        return {}

PRODUCTS = load_products(PRODUCTS_FILE)

# Helpers
def get_product_message(product_id: str):
    """Return message text and optional keyboard for a product_id, or None if missing."""
    p = PRODUCTS.get(product_id)
    if not p:
        return None
    text = p.get("message") or f"Informações sobre o produto {p.get('title', product_id)}."
    # Exemplo: botão para 'entrar em contato' que simplesmente abre o chat com o vendedor
    keyboard = None
    seller_username = p.get("seller_username")
    if seller_username:
        kb = [
            [InlineKeyboardButton("Contactar vendedor", url=f"https://t.me/{seller_username}")]
        ]
        keyboard = InlineKeyboardMarkup(kb)
    return text, keyboard

# Handlers
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handler para /start [payload].
    Quando usuário abre o bot via https://t.me/YourBot?start=payload
    o Telegram envia /start payload automaticamente.
    """
    # context.args contém os argumentos após /start
    payload = None
    if context.args:
        # Pega apenas o primeiro argumento; geralmente vem como uma string contínua
        payload = context.args[0]
        # Caso tenha sido codificado em URL, decodifica
        payload = unquote_plus(payload)

    user = update.effective_user
    chat_id = update.effective_chat.id

    logger.info("User %s started bot with payload: %s", user and user.username, payload)

    if payload:
        # sanitize: evite payloads muito longos
        if len(payload) > 128:
            await context.bot.send_message(chat_id=chat_id, text="Payload inválido.")
            return

        result = get_product_message(payload)
        if result:
            text, keyboard = result
            # Envia a mensagem personalizada
            await context.bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)
            # Aqui termina a automação — o usuário agora tem o controle do chat
            return
        else:
            # payload desconhecido
            await context.bot.send_message(
                chat_id=chat_id,
                text="Desculpe, não encontrei informações sobre esse produto. Como posso ajudar?"
            )
            return

    # Caso sem payload, envia mensagem padrão
    await context.bot.send_message(
        chat_id=chat_id,
        text="Olá! Envie o código do produto ou clique no botão do anúncio para começar."
    )

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Exemplo: ecoa mensagem do usuário (ou coloque a lógica que quiser)."""
    if update.message and update.message.text:
        await update.message.reply_text(f"Você disse: {update.message.text}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    # Exemplo de handler para conversas subsequentes
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    # Use polling para desenvolvimento; para produção prefira webhook
    app.run_polling()

if __name__ == "__main__":
    main()