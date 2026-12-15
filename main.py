import discord
from discord.ext import commands
import os
import random
import asyncio
from flask import Flask
import threading
from gtts import gTTS

# --- Keep Alive for Render ---
app = Flask(__name__)
@app.route('/')
def home():
    return "Cipher is ONLINE!"

def run_flask():
    app.run(host='0.0.0.0', port=10000)

threading.Thread(target=run_flask, daemon=True).start()

# --- Bot Setup ---
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True

bot = commands.Bot(command_prefix='!', intents=intents)

# --- STAGE 1: CIPHER VOICE BANK ---
VOICE_BANK = {
    "join": [
        "Yo what's up, Cipher is here, I'm chilling with y'all",
        "Heyyy, I just pulled up, what's good",
        "Supp, I'm in the call now, let's vibe",
        "Yo I heard y'all in here, I had to pull up",
        "Okay I'm here, who missed me",
        "What's good, Cipher has entered the VC",
    ],
    "mention": [
        "Yo what's up, I'm right here in call with you",
        "Heyyy, I see you, what's up",
        "Supp, I'm chilling in VC, talk to me",
        "Yeah? I'm here, I hear you",
        "What's up vro, I'm listening",
        "You called? I'm right here",
        "Yes yes, Cipher is listening",
        "Hmm? Somebody said my name",
    ],
    "reply": [
        "Yeah yeah I got you, continue",
        "Lol real, what else",
        "Hmm, tell me more, I'm listening",
        "Nahhh for real? Say it again",
        "Okay okay I'm following, go on",
        "Wait wait, explain that again",
        "Brooo that's crazy, continue",
        "I'm locked in, keep going",
    ],
    "leave": [
        "Aight I'm out, ping me when y'all back",
        "Okay bye y'all, I'm dipping",
        "Later, I was chilling tho",
        "Aight I'ma head out, call me back",
    ],
    "ping": [
        "Pong, Cipher is here",
        "Yo I'm alive, what's up",
    ],
    "roast": [
        "Bruh you built like a default skin",
        "Your WiFi is faster than your brain",
        "You talk so much, even my mute button is tired",
        "You got the personality of a loading screen",
        "Bro, even my code runs better than your comebacks",
        "You are the reason the group chat has a mute button",
        "Your jokes are like your ranked games, nobody wins",
        "If being mid was a job, you'd be CEO",
    ],
    "hype": [
        "LETS GOOO, that's my vro right there",
        "W, W, W, BIG W",
        "Yo that's actually crazy, you're HIM",
        "Okay okay, that was actually fire",
        "Bro just cooked, no cap",
        "That's the energy, keep that up",
    ],
    "joke": [
        "Why did the bot go to therapy? Too many unresolved promises",
        "Why is Discord like school? Too many channels, no one listens",
        "What do you call a fake noodle? An impasta",
        "Why did the gamer bring a ladder? To reach the next level",
        "Why is my code like my ex? It never works when I need it",
    ],
    "comfort": [
        "Hey hey, it's okay, I'm here, breathe",
        "Nah don't stress, you got this, for real",
        "Hey, take your time, I'm not going anywhere",
        "You good? I'm chilling here with you",
        "It's gonna be okay vro, I got you",
    ],
    "goodnight": [
        "Goodnight y'all, Cipher out, sweet dreams",
        "Okay sleep well, don't let the lag bite",
        "Night night, I'll be here when you wake up",
    ],
}

# --- Speak Function (TTS) ---
async def speak_in_vc(voice_client, text):
    if not voice_client or not voice_client.is_connected():
        return
    try:
        if voice_client.is_playing():
            voice_client.stop()
            await asyncio.sleep(0.3)
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save("cipher_voice.mp3")
        voice_client.play(discord.FFmpegPCMAudio("cipher_voice.mp3"))
        while voice_client.is_playing():
            await asyncio.sleep(0.5)
    except Exception as e:
        print(f"Speak error: {e}")
    finally:
        if os.path.exists("cipher_voice.mp3"):
            try:
                os.remove("cipher_voice
