import asyncio
from telegram.ext import Application, MessageHandler, filters

TOKEN = "8284572105:AAHW8yrEAlrEGUQIRhuOldiXocl2uxdoTcM"

# Silent handler
async def silent(update, context):
    user_id = update.message.chat_id
    msg = update.message.text

    print(f"Message from {user_id}: {msg}")
    # No reply to user

async def main():
    app = Application.builder().token(TOKEN).build()

    # Add silent handler
    app.add_handler(MessageHandler(filters.ALL, silent))

    print("Silent bot running...")
    await app.initialize()     # NEW FIX FOR PYTHON 3.13
    await app.start()          # start bot
    await app.updater.start_polling()
    await asyncio.Event().wait()  # keep bot running forever

if __name__ == "__main__":
    asyncio.run(main())
