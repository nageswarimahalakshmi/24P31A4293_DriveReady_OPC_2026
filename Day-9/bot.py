import asyncio
import logging
import os
import uuid
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from langgraph.types import Command
from langgraph.errors import GraphRecursionError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()],
)
logging.getLogger("httpx").setLevel(logging.WARNING)

from team import graph  # tools.py loads .env

log = logging.getLogger("team")
OWNER_CHAT_ID = int(os.environ["OWNER_CHAT_ID"])
pending = {}  # thread_id -> customer chat_id


def run_team(payload, tid):
    config = {"configurable": {"thread_id": tid}, "recursion_limit": 15}
    return graph.invoke(payload, config)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Namaste! I'm the Varadaivam Botanical & Ayurvedic Hair Wellness assistant. "
        "Ask about our 24-herb formulation, scalp care routines, NABL lab purity, or order/book a free consultation."
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"Your chat id is {update.effective_chat.id}")


async def tiers(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Varadaivam Botanical Hair Oil Packs:\n"
        "• 100ml Trial Pack: Rs 399\n"
        "• 200ml Therapy Pack: Rs 699\n"
        "• 500ml Family Pack: Rs 1499\n"
        "• 1-on-1 Scalp Consultation: Free"
    )


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    text = update.message.text.strip()

    # Strip any customer-supplied "owner:" prefix so nobody can spoof owner status via text
    if text.lower().startswith("owner:"):
        text = text[6:].strip()

    # Only a verified Telegram chat ID matching OWNER_CHAT_ID is treated as the owner
    if chat_id == OWNER_CHAT_ID:
        text = "Owner: " + text

    tid = str(uuid.uuid4())
    log.info("telegram: new request from %s", "owner" if chat_id == OWNER_CHAT_ID else "customer")

    try:
        result = await asyncio.to_thread(run_team, {"message": text, "done": []}, tid)
    except GraphRecursionError:
        await update.message.reply_text(
            "Sorry, that took longer than expected. Our Ayurvedic wellness team will reply personally."
        )
        return
    except Exception:
        log.exception("team error")
        await update.message.reply_text(
            "Sorry, something went wrong. Please try again in a minute."
        )
        return

    if "__interrupt__" in result:
        inq = result["__interrupt__"][0].value["inquiry"]
        pending[tid] = chat_id
        buttons = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("Approve", callback_data=f"yes|{tid}"),
                InlineKeyboardButton("Decline", callback_data=f"no|{tid}"),
            ]
        ])
        await context.bot.send_message(
            OWNER_CHAT_ID,
            f"New Varadaivam Order/Inquiry: {inq['name']} · {inq['packs']} x {inq['tier']}"
            f"{' (+ Scalp Consultation)' if inq['consultation'] else ''} · {inq['date']} · Rs {inq['total']}",
            reply_markup=buttons,
        )

    await update.message.reply_text(result.get("reply", "Thank you! We will get back to you."))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.from_user.id != OWNER_CHAT_ID:
        return

    answer, tid = query.data.split("|")
    customer = pending.pop(tid, None)
    if customer is None:
        await query.edit_message_text("Already handled.")
        return

    result = await asyncio.to_thread(run_team, Command(resume=answer), tid)
    await query.edit_message_text(
        query.message.text + ("\nApproved" if answer == "yes" else "\nDeclined")
    )
    await context.bot.send_message(customer, result["reply"])


def main() -> None:
    app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("tiers", tiers))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
