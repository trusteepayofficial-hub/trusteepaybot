import asyncio
from telegram.ext import Application, MessageHandler, CommandHandler, filters

TOKEN = "8284572105:AAHW8yrEAlrEGUQIRhuOldiXocl2uxdoTcM"
ADMIN_ID = 7878531856  # your Telegram ID

# -------------------------
# 1. START Command (Optional Greeting)
# -------------------------
async def start(update, context):
    user_id = update.message.chat_id
    await context.bot.send_message(
        chat_id=user_id,
        text="Hello 👋\nYour message is received. You will get a reply soon."
    )

# -------------------------
# 2. WHEN USER SENDS MESSAGE
# -------------------------
async def user_message(update, context):
    user_id = update.message.chat_id
    text = update.message.text

    # Save user ID for broadcast (optional)
    with open("users.txt", "a") as file:
        file.write(str(user_id) + "\n")

    # Forward message TO ADMIN
    forward_text = (
        "📩 NEW MESSAGE\n"
        f"👤 User ID: {user_id}\n"
        f"💬 Message:\n{text}"
    )

    await context.bot.send_message(chat_id=ADMIN_ID, text=forward_text)

# -------------------------
# 3. WHEN ADMIN REPLIES
# -------------------------
async def admin_reply(update, context):
    # Only reply if admin is replying to a forwarded message
    if not update.message.reply_to_message:
        return

    original = update.message.reply_to_message.text

    if "User ID:" in original:
        try:
            user_id = int(original.split("User ID:")[1].split("\n")[0].strip())
        except:
            return

        # Send admin reply to that user
        await context.bot.send_message(
            chat_id=user_id,
            text=update.message.text
        )

# -------------------------
# 4. BROADCAST COMMAND
# Usage: /broadcast Hello everyone!
# -------------------------
async def broadcast(update, context):
    if update.message.from_user.id != ADMIN_ID:
        return

    message = " ".join(context.args)

    sent_to = 0
    for user_id in set(open("users.txt").read().split()):
        try:
            await context.bot.send_message(chat_id=int(user_id), text=message)
            sent_to += 1
        except:
            pass

    await update.message.reply_text(f"Broadcast sent to {sent_to} users.")


# -------------------------
# 5. MAIN BOT LOOP
# -------------------------
async def main():
    app = Application.builder().token(TOKEN).build()

    # Commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("broadcast", broadcast))

    # User messages (everyone except admin)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.User(ADMIN_ID), user_message))

    # Admin replies
    app.add_handler(MessageHandler(filters.User(ADMIN_ID), admin_reply))

    print("Bot running...")

    # Python 3.13-compatible startup
    await app.initialize()
    await app.start()
    await app.updater.start_polling()
    await asyncio.Event().wait()


if __name__ == "__main__":
    asyncio.run(main())
