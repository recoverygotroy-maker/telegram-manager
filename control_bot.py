from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters
)
from telethon import TelegramClient
from dotenv import load_dotenv
from datetime import datetime, timedelta
import sqlite3
import os

load_dotenv()

API_ID = int(os.getenv("API_ID"))
API_HASH = os.getenv("API_HASH")
BOT_TOKEN = os.getenv("BOT_TOKEN")

ADMIN_ID = 8566956401
GROUP_ID = 5110170152

def is_admin(update):
    return update.effective_user.id == ADMIN_ID

telethon_client = TelegramClient(
    "sessions/account1",
    API_ID,
    API_HASH
)

async def forward_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        text = update.message.text

        await telethon_client.send_message(
            GROUP_ID,
            text
        )

        await update.message.reply_text(
            "Message sent"
        )

    except Exception as e:
        await update.message.reply_text(
            f"Error: {e}"
        )

async def helpcmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "/help\n"
        "/myid\n"
        "/listusers\n"
        "/checkuser USER_ID\n"
        "/adduser USER_ID DAYS\n"
        "/removeuser USER_ID"
    )

    await update.message.reply_text(text)

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        str(update.effective_user.id)
    )

async def listusers(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied")
        return

    conn = sqlite3.connect("bot.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()

    conn.close()

    if not rows:
        await update.message.reply_text("No users found")
        return

    text = "Users:\n\n"

    for row in rows:
        text += (
            f"ID: {row[0]}\n"
            f"Username: {row[1]}\n"
            f"Expiry: {row[2]}\n\n"
        )

    await update.message.reply_text(text)

async def adduser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied")
        return

    try:
        user_id = int(context.args[0])
        days = int(context.args[1])

        expiry = datetime.now() + timedelta(days=days)

        conn = sqlite3.connect("bot.db")
        cursor = conn.cursor()

        cursor.execute(
            "INSERT OR REPLACE INTO users VALUES (?, ?, ?)",
            (
                user_id,
                f"user_{user_id}",
                expiry.isoformat()
            )
        )

        conn.commit()
        conn.close()

        await update.message.reply_text(
            f"User {user_id} added for {days} day(s)"
        )

    except Exception as e:
        await update.message.reply_text(
            f"Error: {e}"
        )

async def removeuser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied")
        return

    try:
        user_id = int(context.args[0])

        conn = sqlite3.connect("bot.db")
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM users WHERE user_id=?",
            (user_id,)
        )

        conn.commit()
        conn.close()

        await update.message.reply_text(
            f"User {user_id} removed"
        )

    except Exception as e:
        await update.message.reply_text(
            f"Error: {e}"
        )

async def checkuser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied")
        return

    try:
        user_id = int(context.args[0])

        conn = sqlite3.connect("bot.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE user_id=?",
            (user_id,)
        )

        row = cursor.fetchone()

        conn.close()

        if not row:
            await update.message.reply_text(
                "User not found"
            )
            return

        text = (
            f"ID: {row[0]}\n"
            f"Username: {row[1]}\n"
            f"Expiry: {row[2]}"
        )

        await update.message.reply_text(text)

    except Exception as e:
        await update.message.reply_text(
            f"Error: {e}"
        )
async def extenduser(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("Access denied")
        return

    try:
        user_id = int(context.args[0])
        days = int(context.args[1])

        conn = sqlite3.connect("bot.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE user_id=?",
            (user_id,)
        )

        row = cursor.fetchone()

        if not row:
            conn.close()
            await update.message.reply_text(
                "User not found"
            )
            return

        current_expiry = datetime.fromisoformat(row[2])
        new_expiry = current_expiry + timedelta(days=days)

        cursor.execute(
            "UPDATE users SET expiry_date=? WHERE user_id=?",
            (
                new_expiry.isoformat(),
                user_id
            )
        )

        conn.commit()
        conn.close()

        await update.message.reply_text(
            f"Extended by {days} day(s)\nNew Expiry:\n{new_expiry}"
        )

    except Exception as e:
        await update.message.reply_text(
            f"Error: {e}"
        )
def main():
    telethon_client.start()

    app = Application.builder().token(
        BOT_TOKEN
    ).build()

    app.add_handler(
        CommandHandler("help", helpcmd)
    )

    app.add_handler(
        CommandHandler("myid", myid)
    )

    app.add_handler(
        CommandHandler("listusers", listusers)
    )

    app.add_handler(
        CommandHandler("adduser", adduser)
    )

    app.add_handler(
        CommandHandler("removeuser", removeuser)
    )

    app.add_handler(
        CommandHandler("checkuser", checkuser)
    )

    app.add_handler(
        CommandHandler("extend", extenduser)
    )

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            forward_message
        )
    )

    print("Control Bot Running")

    app.run_polling()

if __name__ == "__main__":
    main()