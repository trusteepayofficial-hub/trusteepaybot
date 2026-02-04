import asyncio
from html import escape

from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    Application, MessageHandler, CommandHandler,
    CallbackQueryHandler, filters
)

from utils.db import save_user_info, save_message, get_chat_history
from utils.user_info import extract_user_info
from utils.formatter import format_chat_history
from utils.conversation import get_conversation, lock_conversation, unlock_conversation

TOKEN = "8284572105:AAHW8yrEAlrEGUQIRhuOldiXocl2uxdoTcM"
ADMIN_IDS = [8043463869, 7730156317, 8453704217]

# ---------------------- START ----------------------
async def start(update, context):
    user = update.message.from_user

    save_user_info(**extract_user_info(user))

    await update.message.reply_text(
        "Hello! 👋\nYour message will be answered soon."
    )

# ---------------------- USER → BOT → ADMIN ----------------------
async def user_message(update, context):
    user = update.message.from_user
    text = update.message.text

    save_user_info(**extract_user_info(user))
    save_message(user.id, "user", text)

    # Check conversation lock
    convo = get_conversation(user.id)

    if convo["locked"]:
        assigned_admin = convo["admin"]

        try:
            await context.bot.send_message(
                chat_id=assigned_admin,
                text=f"📩 New message from <b>{escape(user.first_name)}</b>:\n\n{escape(text)}",
                parse_mode="HTML"
            )
        except Exception as e:
            print(f"Error sending to assigned admin: {e}")
        return

    # Not locked → send to all admins
    msg = (
        "<b>📩 New Message Received</b>\n\n"
        f"👤 <b>Name:</b> {escape(user.first_name)}\n"
        f"🔗 <b>Username:</b> @{escape(user.username or 'N/A')}\n"
        f"🆔 <b>User ID:</b> {user.id}\n\n"
        f"💬 <b>Message:</b>\n{escape(text)}"
    )

    for admin in ADMIN_IDS:
        try:
            await context.bot.send_message(chat_id=admin, text=msg, parse_mode="HTML")
        except:
            pass

async def broadcast_to_all_users(context, text):
    from utils.db import load_json, USER_FILE

    users = load_json(USER_FILE)

    for user_id in users.keys():
        try:
            await context.bot.send_message(chat_id=int(user_id), text=text)
        except Exception as e:
            print(f"Error sending to {user_id}: {e}")

# ---------------------- ADMIN → USER (REPLY ONLY) ----------------------
async def admin_reply(update, context):
    admin_id = update.message.from_user.id

    if admin_id not in ADMIN_IDS:
        return

    # CASE 1: reply-only (normal user reply handling)
    if update.message.reply_to_message:

        orig = update.message.reply_to_message.text

        if "User ID:" not in orig:
            return

        try:
            user_id = int(orig.split("User ID:")[1].split("\n")[0].strip())
        except:
            return

        convo = get_conversation(user_id)

        # Assign admin if not locked
        if not convo["locked"]:
            lock_conversation(user_id, admin_id)

        # If locked → only assigned admin can reply
        else:
            if convo["admin"] != admin_id:
                return

        reply_text = update.message.text
        save_message(user_id, "admin", reply_text)

        try:
            await context.bot.send_message(chat_id=user_id, text=reply_text)
        except:
            pass

        return  # End here because this was a reply message


    # CASE 2: ADMIN NORMAL MESSAGE (BROADCAST)
    text = update.message.text
    await broadcast_to_all_users(context, text)
    await update.message.reply_text("📢 Broadcast sent to all active users!")


# ---------------------- UNLOCK ----------------------
async def unlock_cmd(update, context):
    if update.message.from_user.id not in ADMIN_IDS:
        return

    try:
        user_id = int(context.args[0])
    except:
        await update.message.reply_text("Usage: /unlock user_id")
        return

    unlock_conversation(user_id)
    await update.message.reply_text(f"Conversation unlocked for {user_id}")


# ---------------------- HISTORY ----------------------
async def history(update, context):
    if update.message.from_user.id not in ADMIN_IDS:
        return

    try:
        user_id = int(context.args[0])
    except:
        await update.message.reply_text("Usage: /history user_id")
        return

    data = get_chat_history(user_id)
    formatted, total_pages = format_chat_history(data, 1)

    keyboard = [
        [InlineKeyboardButton("➡ Next", callback_data=f"next|{user_id}|1|{total_pages}")]
    ]

    await update.message.reply_text(
        formatted, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard)
    )


# ---------------------- PAGINATION ----------------------
async def page_handler(update, context):
    query = update.callback_query
    await query.answer()

    action, user_id, page, total = query.data.split("|")
    user_id = int(user_id)
    page = int(page)
    total = int(total)

    if action == "next":
        page += 1
    if action == "prev":
        page -= 1

    data = get_chat_history(user_id)
    formatted, total_pages = format_chat_history(data, page)

    keyboard = []
    if page > 1:
        keyboard.append([InlineKeyboardButton("⬅ Previous", callback_data=f"prev|{user_id}|{page}|{total_pages}")])
    if page < total_pages:
        keyboard.append([InlineKeyboardButton("➡ Next", callback_data=f"next|{user_id}|{page}|{total_pages}")])

    await query.edit_message_text(
        formatted, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard)
    )


# ---------------------- MAIN ----------------------
async def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("unlock", unlock_cmd))
    app.add_handler(CommandHandler("history", history))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.User(ADMIN_IDS), user_message))
    app.add_handler(MessageHandler(filters.User(ADMIN_IDS), admin_reply))

    app.add_handler(CallbackQueryHandler(page_handler))

    print("🔥 Bot Running Successfully with Lock System...")

    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())