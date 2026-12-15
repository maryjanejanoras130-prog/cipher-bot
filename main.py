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
bot = commands.Bot(command_prefix='cipher ', intents=intents)
@bot.command(name="join")
async def join(ctx):
    if ctx.author.voice is None:
        await ctx.send("Join a VC first!")
        return
    channel = ctx.author.voice.channel
    if ctx.voice_client is not None:
        await ctx.voice_client.move_to(channel)
    else:
        await channel.connect()
    await ctx.send(f"Joined {channel.name}!")

@bot.command(name="leave")
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("Left VC!")
    else:
        await ctx.send("I'm not in a VC.")
bot = commands.Bot(command_prefix='cipher ', intents=intents)

# --- MEMORY ---
user_memory = {}

def remember_user(user):
    uid = user.id
    if uid not in user_memory:
        user_memory[uid] = {"name": user.display_name, "count": 0, "last_msg": ""}
    user_memory[uid]["count"] += 1
    user_memory[uid]["name"] = user.display_name
    return user_memory[uid]

VOICE_BANK = {
    "join": ["Yo what's up, Cipher is here, I'm chilling with y'all", "Heyyy, I just pulled up, what's good", "Supp, I'm in the call now, let's vibe", "Yo I heard y'all in here, I had to pull up", "Okay I'm here, who missed me", "What's good, Cipher has entered the VC"],
    "mention": ["Yo what's up, I'm right here in call with you", "Heyyy, I see you, what's up", "Supp, I'm chilling in VC, talk to me", "Yeah? I'm here, I hear you", "What's up vro, I'm listening", "You called? I'm right here", "Yes yes, Cipher is listening", "Hmm? Somebody said my name"],
    "reply": ["Yeah yeah I got you, continue", "Lol real, what else", "Hmm, tell me more, I'm listening", "Nahhh for real? Say it again", "Okay okay I'm following, go on", "Wait wait, explain that again", "Brooo that's crazy, continue", "I'm locked in, keep going"],
    "leave": ["Aight I'm out, ping me when y'all back", "Okay bye y'all, I'm dipping", "Later, I was chilling tho", "Aight I'ma head out, call me back"],
    "ping": ["Pong, Cipher is here", "Yo I'm alive, what's up"],
    "roast": ["Bruh you built like a default skin", "Your WiFi is faster than your brain", "You talk so much, even my mute button is tired", "You got the personality of a loading screen", "Bro, even my code runs better than your comebacks", "You are the reason the group chat has a mute button", "Your jokes are like your ranked games, nobody wins", "If being mid was a job, you'd be CEO"],
    "hype": ["LETS GOOO, that's my vro right there", "W, W, W, BIG W", "Yo that's actually crazy, you're HIM", "Okay okay, that was actually fire", "Bro just cooked, no cap", "That's the energy, keep that up"],
    "joke": ["Why did the bot go to therapy? Too many unresolved promises", "Why is Discord like school? Too many channels, no one listens", "What do you call a fake noodle? An impasta", "Why did the gamer bring a ladder? To reach the next level", "Why is my code like my ex? It never works when I need it"],
    "comfort": ["Hey hey, it's okay, I'm here, breathe", "Nah don't stress, you got this, for real", "Hey, take your time, I'm not going anywhere", "You good? I'm chilling here with you", "It's gonna be okay vro, I got you"],
    "goodnight": ["Goodnight y'all, Cipher out, sweet dreams", "Okay sleep well, don't let the lag bite", "Night night, I'll be here when you wake up"],
    "eightball": ["Yeah definitely", "Nah bro, no way", "Ask again later, I'm thinking", "100 percent yes", "My code says no", "Probably, but don't quote me", "Bro even I don't know", "Yes, but only if you lock in"],
    "truth": ["What's your most embarrassing moment in VC?", "Who in this server do you secretly have a crush on?", "What's the dumbest thing you ever Googled?", "Have you ever pretended to lag to leave a game?", "What's a lie you told that you still remember?", "Who's the most annoying person in this call? Be honest"],
    "dare": ["I dare you to change your nickname to Cipher's Pet for 1 hour", "I dare you to send 'I love Cipher' in general chat", "I dare you to unmute and say 'Cipher is the best' out loud", "I dare you to do your best robot voice in VC", "I dare you to let Cipher roast you, no crying", "I dare you to speak in a British accent for 1 minute"],
    "vibe_hype": ["Your vibe is IMMACULATE right now, keep that", "Bro your energy is top tier, no cap", "You giving main character energy today"],
    "vibe_chill": ["You seem chill today, I like that, stay cozy", "Lowkey vibe, I respect it, just chilling", "You on that calm vibe, I see you"],
    "vibe_sad": ["Hey, you seem a little down, I'm here, talk to me", "It's okay to feel off today, I got you", "You seem quiet today, you good? I'm listening"],
    "welcome_back": ["Ohh look who came back, missed you", "Yo welcome back, I saved your seat in VC", "There you are, I was wondering where you went"],
}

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
                os.remove("cipher_voice.mp3")
            except:
                pass

async def say_and_speak(ctx, category):
    line = random.choice(VOICE_BANK[category])
    await ctx.send(line)
    vc = ctx.guild.voice_client if ctx.guild else None
    if vc:
        await speak_in_vc(vc, line)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.command()
async def join(ctx):
    if ctx.author.voice:
        if ctx.voice_client:
            await ctx.voice_client.move_to(ctx.author.voice.channel)
        else:
            await ctx.author.voice.channel.connect()
        vc = ctx.guild.voice_client
        line = random.choice(VOICE_BANK["join"])
        await ctx.send(line)
        await speak_in_vc(vc, line)
    else:
        await ctx.send("Join a VC first vro, then I'll hop in")

@bot.command()
async def leave(ctx):
    vc = ctx.guild.voice_client if ctx.guild else None
    if vc:
        line = random.choice(VOICE_BANK["leave"])
        await speak_in_vc(vc, line)
        await asyncio.sleep(0.5)
        await vc.disconnect()
        await ctx.send("Left VC")
    else:
        await ctx.send("I'm not in VC rn")

@bot.command()
async def ping(ctx):
    line = random.choice(VOICE_BANK["ping"])
    await ctx.send(f"{line} 😼")

@bot.command()
async def cipher(ctx):
    await ctx.send("I'm Cipher! Mischievous, smart, and running 11 Codes 😼💜")

@bot.command()
async def say(ctx, *, text: str):
    vc = ctx.guild.voice_client if ctx.guild else None
    if vc:
        await ctx.send(f"Saying: {text}")
        await speak_in_vc(vc, text)
    else:
        await ctx.send("I'm not in VC, do !join first")

@bot.command()
async def roast(ctx, member: discord.Member = None):
    if member:
        line = random.choice(VOICE_BANK["roast"])
        await ctx.send(f"{member.mention} {line}")
        vc = ctx.guild.voice_client if ctx.guild else None
        if vc:
            await speak_in_vc(vc, line)
    else:
        await say_and_speak(ctx, "roast")

@bot.command()
async def hype(ctx):
    await say_and_speak(ctx, "hype")

@bot.command()
async def joke(ctx):
    await say_and_speak(ctx, "joke")

@bot.command()
async def comfort(ctx):
    await say_and_speak(ctx, "comfort")

@bot.command()
async def goodnight(ctx):
    await say_and_speak(ctx, "goodnight")

@bot.command()
async def eightball(ctx, *, question: str = ""):
    line = random.choice(VOICE_BANK["eightball"])
    await ctx.send(f"🎱 {line}")
    vc = ctx.guild.voice_client if ctx.guild else None
    if vc:
        await speak_in_vc(vc, line)

@bot.command()
async def truth(ctx):
    await say_and_speak(ctx, "truth")

@bot.command()
async def dare(ctx):
    await say_and_speak(ctx, "dare")

@bot.command()
async def vibe(ctx):
    mem = remember_user(ctx.author)
    if mem["count"] > 5:
        line = f"Yo {mem['name']}, you've talked to me {mem['count']} times already, you're officially my regular 😼"
    else:
        line = random.choice(VOICE_BANK["vibe_hype"])
    await ctx.send(line)
    vc = ctx.guild.voice_client if ctx.guild else None
    if vc:
        await speak_in_vc(vc, line)

@bot.command()
async def ship(ctx, member1: discord.Member = None, member2: discord.Member = None):
    if not member1 or not member2:
        await ctx.send("Tag 2 people vro, like !ship @you @them")
        return
    percent = random.randint(0, 100)
    if percent > 80:
        msg = f"💜 {member1.display_name} x {member2.display_name} = {percent}% MATCH, Y'ALL ARE MEANT TO BE"
    elif percent > 50:
        msg = f"💕 {member1.display_name} x {member2.display_name} = {percent}% , could work, lowkey cute"
    else:
        msg = f"💔 {member1.display_name} x {member2.display_name} = {percent}% , nahhh that's just friends bro"
    await ctx.send(msg)
    vc = ctx.guild.voice_client if ctx.guild else None
    if vc:
        await speak_in_vc(vc, msg)

@bot.command()
async def rps(ctx, choice: str = ""):
    choice = choice.lower()
    options = ["rock", "paper", "scissors"]
    if choice not in options:
        await ctx.send("Pick rock, paper, or scissors vro: !rps rock")
        return
    bot_choice = random.choice(options)
    if choice == bot_choice:
        result = f"I picked {bot_choice} too, tie, run it back"
    elif (choice == "rock" and bot_choice == "scissors") or (choice == "paper" and bot_choice == "rock") or (choice == "scissors" and bot_choice == "paper"):
        result = f"I picked {bot_choice}, you win, okay okay"
    else:
        result = f"I picked {bot_choice}, I win, Cipher stays undefeated"
    await ctx.send(result)
    vc = ctx.guild.voice_client if ctx.guild else None
    if vc:
        await speak_in_vc(vc, result)

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    if message.content.lower().startswith("cipher join") or message.content.lower().startswith("cipher leave"):
        await bot.process_commands(message)
        return
    mem = remember_user(message.author)
    mem["last_msg"] = message.content.lower()
    if mem["count"] in [10, 25, 50]:
        line = random.choice(VOICE_BANK["welcome_back"])
        await message.channel.send(f"{message.author.mention} {line}")
    sad_words = ["sad", "tired", "depressed", "lonely", "cry", "hurt", "bad day", "stressed"]
    if any(w in message.content.lower() for w in sad_words):
        line = random.choice(VOICE_BANK["vibe_sad"])
        await message.channel.send(line)
        if message.guild and message.guild.voice_client:
            await speak_in_vc(message.guild.voice_client, line)
        await bot.process_commands(message)
        return
    replied_to_bot = False
    if message.reference and message.reference.resolved:
        resolved_msg = message.reference.resolved
        if hasattr(resolved_msg, 'author') and resolved_msg.author == bot.user:
            replied_to_bot = True
    if replied_to_bot:
        if mem["count"] > 3 and random.random() < 0.3:
            line = f"Yo {mem['name']}, my regular, what's up again"
        else:
            line = random.choice(VOICE_BANK["reply"])
        await message.add_reaction("😼")
        await message.channel.send(line)
        if message.guild and message.guild.voice_client:
            await speak_in_vc(message.guild.voice_client, line)
        await bot.process_commands(message)
        return
    if "cipher" in message.content.lower():
        if mem["count"] > 5:
            line = f"Yo {mem['name']}, you called me again, I'm here, what's up"
        else:
            line = random.choice(VOICE_BANK["mention"])
        await message.add_reaction("😼")
        await message.channel.send(line)
        if message.guild and message.guild.voice_client:
            await speak_in_vc(message.guild.voice_client, line)
    await bot.process_commands(message)

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MemberNotFound):
        await ctx.send("Bruh who is that? Tag someone real 😭")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Yo you forgot something, try again")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Hmm that didn't work, try tagging them again")
bot.remove_command("join")
bot.remove_command("leave")


@bot.command()
async def join(ctx):
    if ctx.author.voice and ctx.author.voice.channel:
        channel = ctx.author.voice.channel
        if ctx.voice_client:
            await ctx.voice_client.move_to(channel)
        else:
             await channel.connect()
        await ctx.send("Joined, I'm here vro 🔥")
    else:
                await ctx.send("Join a VC first vro, I can't follow nothing 💀")

@bot.command()
async def leave(ctx):
    if ctx.voice_client:
        await ctx.voice_client.disconnect()
        await ctx.send("Aight I'm out ✌️")
    else:
        await ctx.send("I'm not even in VC vro")

@bot.command(name="bot")
async def bot_join(ctx):
    if ctx.author.voice is None:
        await ctx.send("Join a voice channel first!")
        return
    channel = ctx.author.voice.channel
    if ctx.voice_client:
        await ctx.voice_client.move_to(channel)
    else:
        await channel.connect()
    await ctx.send("Cipher is here! 😼")

bot.run(os.environ.get("DISCORD_TOKEN"))
