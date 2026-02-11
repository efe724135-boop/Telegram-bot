import telebot
from telebot import types
import yt_dlp
import os
import json
import threading
import time

BOT_TOKEN = "BURAYA_TOKENİNİ_YAZ"
bot = telebot.TeleBot(BOT_TOKEN)

waiting_for_song = {}
user_settings = {}
stats_file = "stats.json"

DEFAULT_LANG = "tr"

languages = {
    "tr": {"flag": "🇹🇷", "lang_name": "Türkçe",
           "welcome": "🎧 Merhaba {name}!\nBest Bot'a hoş geldin."}
}

texts = {
    "tr": {
        "ask_song": "Şarkı adı yaz:",
        "downloading": "'{song}' indiriliyor...",
        "done": "✅ İndirildi!",
        "help": "Şarkı adını yaz indiriyim."
    }
}

def get_set(chat_id):
    if chat_id not in user_settings:
        user_settings[chat_id] = {"lang": DEFAULT_LANG}
    return user_settings[chat_id]

# ✅ GRUPTA ADMİN KONTROL
def check_admin(message):
    if message.chat.type in ["group", "supergroup"]:
        bot_member = bot.get_chat_member(message.chat.id, bot.get_me().id)

        if bot_member.status != "administrator":
            bot.reply_to(message, "❌ Bot admin yapılmadan çalışmaz.")
            return False

        if not bot_member.can_send_messages:
            bot.reply_to(message, "❌ Botun mesaj atma yetkisi yok.")
            return False

    return True


@bot.message_handler(commands=["start"])
def start_cmd(m):
    if not check_admin(m):
        return

    chat = m.chat.id
    name = m.from_user.first_name or ""
    bot.send_message(chat, f"🎧 Merhaba {name}!\nBest Bot hazır.")


@bot.message_handler(func=lambda m: True)
def any_msg(m):
    if not check_admin(m):
        return

    chat = m.chat.id
    lang = "tr"
    txt = m.text

    if not txt:
        return

    bot.send_message(chat, texts[lang]["downloading"].format(song=txt))

    opt = {
        'format': 'bestaudio/best',
        'quiet': True,
        'noplaylist': True,
        'outtmpl': f"{chat}.%(ext)s"
    }

    try:
        with yt_dlp.YoutubeDL(opt) as ydl:
            info = ydl.extract_info(f"ytsearch:{txt}", download=True)
            if 'entries' in info:
                info = info['entries'][0]
            fname = ydl.prepare_filename(info)

        with open(fname, 'rb') as f_audio:
            bot.send_audio(chat, f_audio, caption=texts[lang]["done"])

        os.remove(fname)

    except Exception as e:
        bot.send_message(chat, "❌ İndirme hatası.")

bot.infinity_polling()
