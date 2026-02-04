from datetime import datetime
import pytz

UTC = pytz.utc
IST = pytz.timezone("Asia/Kolkata")

def convert_to_ist(timestamp_str):
    # SQLite timestamp is UTC (naive) → convert to aware UTC
    dt_utc = UTC.localize(datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S"))

    # Convert UTC → IST
    dt_ist = dt_utc.astimezone(IST)
    return dt_ist


def format_date_header(timestamp_str):
    dt = convert_to_ist(timestamp_str)
    return dt.strftime("%A, %d %B")


def format_time(timestamp_str):
    dt = convert_to_ist(timestamp_str)
    return dt.strftime("%I:%M %p")   # ⭐ 12-hour format with AM/PM


def format_chat_history(messages, page, per_page=10):
    start = (page - 1) * per_page
    end = start + per_page

    total_pages = (len(messages) + per_page - 1) // per_page

    sliced = messages[start:end]

    text = f"<b>Chat History (Page {page}/{total_pages})</b>\n\n"

    for msg in sliced:
        sender = "👤 User" if msg["from"] == "user" else "🛡️ Admin"
        text += f"{sender}:\n{msg['text']}\n\n"

    return text, total_pages

    total = len(data)
    start = (page - 1) * per_page
    end = start + per_page
    sliced = data[start:end]

    if not sliced:
        return "No chat history found."

    output = ""
    last_date = ""

    for sender, msg, ts in sliced:

        # Date header (only once per day)
        date_header = format_date_header(ts)
        if date_header != last_date:
            output += f"\n📅 **{date_header}**\n\n"
            last_date = date_header

        # WhatsApp-style time
        time = format_time(ts)

        if sender == "user":
            output += f"👤 **User ({time}):**\n{msg}\n\n"
        else:
            output += f"🛡 **Admin ({time}):**\n{msg}\n\n"

    total_pages = (total + per_page - 1) // per_page

    return output, total_pages