import telebot
from telebot import types
import os
import time
from config import BOT_TOKEN

bot = telebot.TeleBot(BOT_TOKEN)

# ---------------------------
# TYPING EFFECT FUNCTION
# ---------------------------

def type_and_send(chat_id, text, reply_markup=None, parse_mode="Markdown"):
    bot.send_chat_action(chat_id, "typing")
    time.sleep(1)  # typing delay
    bot.send_message(chat_id, text, reply_markup=reply_markup, parse_mode=parse_mode)

# ---------------------------
# Helper Functions
# ---------------------------

def list_pdfs(folder_path):
    return [f for f in os.listdir(folder_path) if f.lower().endswith(".pdf")]

def clean_title(filename):
    name = os.path.splitext(filename)[0]
    return name.replace("_", " ")

def send_category_menu(chat_id, category_name):
    folder = f"pdfs/{category_name}"
    pdfs = list_pdfs(folder)

    markup = types.InlineKeyboardMarkup()

    for pdf in pdfs:
        title = clean_title(pdf)
        callback = f"{category_name}|{pdf}"
        markup.add(types.InlineKeyboardButton(title, callback_data=callback))

    markup.add(types.InlineKeyboardButton("⬅ Back", callback_data="back_main"))

    type_and_send(
        chat_id,
        f"📁 *{category_name}*\nChoose a case:",
        reply_markup=markup
    )

def search_pdfs(keyword):
    base = "pdfs"
    results = []

    for category in os.listdir(base):
        folder = os.path.join(base, category)
        if not os.path.isdir(folder):
            continue

        for pdf in list_pdfs(folder):
            cleaned = clean_title(pdf).lower()
            if keyword.lower() in cleaned:
                results.append((category, pdf))

    return results

# ---------------------------
# Start Command
# ---------------------------

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()

    markup.add(types.InlineKeyboardButton("🕵️ Mysterious Disappearances", callback_data="cat_Mysterious Disappearances"))
    markup.add(types.InlineKeyboardButton("🔪 Serial Killers", callback_data="cat_Serial Killers"))
    markup.add(types.InlineKeyboardButton("🩸 Unsolved Murders", callback_data="cat_Unsolved Murders"))

    intro_text = (
        "🌑 *Welcome to SceneOfSecrets Bot*\n\n"
        "Step into the shadows where mysteries live...\n"
        "This bot lets you explore:\n\n"
        "🕵️ *Mysterious Disappearances*\n"
        "🔪 *Serial Killers*\n"
        "🩸 *Unsolved Murders*\n\n"
        "You can also *search any case* using keywords.\n"
        "Type a word… if you dare."
    )

    type_and_send(
        message.chat.id,
        intro_text,
        reply_markup=markup
    )

# ---------------------------
# Handle Buttons
# ---------------------------

@bot.callback_query_handler(func=lambda call: True)
def callback(call):

    if call.data == "back_main":
        start(call.message)
        return

    if call.data.startswith("cat_"):
        category = call.data.replace("cat_", "")
        send_category_menu(call.message.chat.id, category)
        return

    if "|" in call.data:
        category, filename = call.data.split("|")
        file_path = os.path.join("pdfs", category, filename)

        if os.path.exists(file_path):
            bot.send_chat_action(call.message.chat.id, "upload_document")
            time.sleep(1)
            with open(file_path, "rb") as pdf:
                bot.send_document(call.message.chat.id, pdf)
        else:
            type_and_send(call.message.chat.id, "❌ File not found!")
        return

# ---------------------------
# SEARCH handler
# ---------------------------

@bot.message_handler(func=lambda m: True)
def handle_search(message):
    keyword = message.text.strip()

    results = search_pdfs(keyword)

    if not results:
        type_and_send(message.chat.id, "❌ No matching cases found. Try again.")
        return

    markup = types.InlineKeyboardMarkup()

    for category, filename in results:
        title = clean_title(filename)
        callback = f"{category}|{filename}"
        markup.add(types.InlineKeyboardButton(title, callback_data=callback))

    markup.add(types.InlineKeyboardButton("⬅ Back", callback_data="back_main"))

    type_and_send(
        message.chat.id,
        f"🔎 *Search results for:* `{keyword}`",
        reply_markup=markup
    )

# ---------------------------
# Run Bot
# ---------------------------

bot.infinity_polling()
