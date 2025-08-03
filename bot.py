import os
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
API_TOKEN = os.getenv('BOT_TOKEN')
BOT_NAME = os.getenv('BOT_NAME', 'MusicBot')
BOT_USERNAME = os.getenv('BOT_USERNAME', '@musicbot')

# Placeholder mini app URL (replace with your deployed mini app URL)
MINI_APP_URL = "https://your-music-room-app.vercel.app/"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text(f"Hello! I am {BOT_NAME}. Send /play <song name> to request a song.")

async def play(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        if update.message:
            await update.message.reply_text("Please provide a song name. Usage: /play <song name>")
        return
    song_query = ' '.join(context.args)
    # Search Deezer API for the song
    url = f"https://api.deezer.com/search?q={song_query}"
    res = requests.get(url)
    data = res.json()
    if data.get('data'):
        track = data['data'][0]
        song_title = track['title']
        artist = track['artist']['name']
        duration = f"{track['duration']//60}:{str(track['duration']%60).zfill(2)}"
        album_art_url = track['album']['cover_xl']
        requested_by = (
            update.effective_user.mention_html() if update.effective_user and hasattr(update.effective_user, 'mention_html') else "Unknown User"
        )
        keyboard = [
            [InlineKeyboardButton("Open Music Room", web_app=WebAppInfo(url=MINI_APP_URL))]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        caption = f"<b>{song_title}</b>\nArtist: {artist}\nDuration: {duration}\nRequested by: {requested_by}"
        if update.message:
            await update.message.reply_photo(photo=album_art_url, caption=caption, reply_markup=reply_markup, parse_mode='HTML')
    else:
        if update.message:
            await update.message.reply_text("No results found.")

def main():
    if not API_TOKEN:
        print("Error: BOT_TOKEN is not set in the environment.")
        return
    app = ApplicationBuilder().token(API_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("play", play))
    print("Bot is running...")
    app.run_polling()

if __name__ == "__main__":
    main()