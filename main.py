import discord
from discord.ext import commands
import random
import re
import json
import asyncio
import os
# Keep Render happy - fake web server so it sees an open port
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import os

def keep_alive():
    port = int(os.getenv("PORT", 10000))
    class H(BaseHTTPRequestHandler):
                def do_HEAD(self):
            self.send_response(200)
            self.send_header("Content-type", "text/plain")
            self.end_headers()

        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Cipher is alive nya!")
        def log_message(self, *a):
            pass
    try:
        HTTPServer(("0.0.0.0", port), H).serve_forever()
    except Exception as e:
        print(f"Keep-alive failed: {e}")

threading.Thread(target=keep_alive, daemon=True).start()


# ===== SETUP =====
intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.guilds = True
intents.messages = True

bot = commands.Bot(command_prefix="cipher ", intents=intents, help_command=None)

# ===== INFINITE BRAIN (with safety caps) =====
next_word = {}   # word -> [words that came after it]
all_words = []   # every word she ever learned
word_count = {}
MAX_WORDS = 5000  # Future fix #3: don't let memory grow forever
MAX_NEXT = 50     # Don't store 1000 copies of same pair

def load_brain():
    global next_word, all_words, word_count
    try:
        with open("cipher_brain.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            next_word = data.get("next_word", {}) or {}
            all_words = data.get("all_words", []) or []
            word_count = data.get("word_count", {}) or {}
            print(f"Cipher remembered {len(all_words)} words!")
    except FileNotFoundError:
        print("Fresh brain, no memory yet - will learn from scratch")
    except Exception as e:  # Future fix #1: corrupt file
        print(f"Brain file corrupt ({e}), starting fresh")
        next_word, all_words, word_count = {}, [], {}

def save_brain():
    try:
        # Trim if too big
        if len(all_words) > MAX_WORDS:
            keep = set(all_words[-MAX_WORDS:])
            # Remove old words from next_word too
            for k in list(next_word.keys()):
                if k not in keep:
                    del next_word[k]
            del all_words[:-MAX_WORDS]
        with open("cipher_brain.json", "w", encoding="utf-8") as f:
            json.dump({"next_word": next_word, "all_words": all_words, "word_count": word_count}, f)
    except Exception as e:
        print(f"Save failed (not fatal): {e}")

load_brain()

STOPWORDS = set(["cipher"])
NEKO_START = ["Nyaa~", "Nya!", "*purrs*", "*tail wags*", "*ears perk up*", "*tilts head*"]

def clean_words(text):
    if not text:
        return []
    # Future fix: ignore links, mentions, emojis - only letters
    text = re.sub(r"http\S+|<@!?\d+>|<#[^>]+>", " ", text.lower())
    text = text.replace("'", "")
    words = re.findall(r"[a-z]+", text)
    words = [w for w in words if w not in STOPWORDS and len(w) > 1]
    # Future fix: cap one message to 100 words so spam can't blow up brain
    return words[:100]

def learn(sentence):
    words = clean_words(sentence)
    if not words:
        return []
    for w in words:
        if w not in all_words:
            all_words.append(w)
        word_count[w] = word_count.get(w, 0) + 1
    for i in range(len(words) - 1):
        a, b = words[i], words[i+1]
        if a not in next_word:
            next_word[a] = []
        # Cap pairs so one word doesn't have 1000 options
        if len(next_word[a]) < MAX_NEXT:
            next_word[a].append(b)
    save_brain()
    return words

def generate_sentence(start_words):
    # Future fix #2: no words at all
    if not start_words and not all_words:
        return "Nyaa~? Teach me some words first, say something, nya! 🐱"
    if not start_words:
        start = random.choice(all_words)
    else:
        # Prefer a word she actually knows how to continue
        known = [w for w in start_words if w in next_word]
        start = random.choice(known) if known else random.choice(start_words)

    sentence = [start]
    current = start
    # Build 5-10 words following learned order
    for _ in range(random.randint(5, 9)):
        options = next_word.get(current, [])
        if not options:
            break
        nxt = random.choice(options)
        if nxt == current:
            continue
        sentence.append(nxt)
        current = nxt
        if len(sentence) >= 6 and random.random() < 0.3:
            break

    text = " ".join(sentence)
    text = text[0].upper() + text[1:]
    # Future fix: Discord limit is 2000 chars, we are way under, but trim anyway
    out = f"{random.choice(NEKO_START)} {text}... nya? 🐱 Tell me more, I wanna learn more words from you! 🐾"
    return out[:1900]

# ===== READY =====
@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} - knows {len(all_words)} words")
    await bot.change_presence(activity=discord.Game(name=f"knows {len(all_words)} words | cipher join"))

@bot.command(name="join")
async def join_cmd(ctx):
    try:
        if not ctx.author.voice or not ctx.author.voice.channel:
            await ctx.send("Nyaa~ join a VC first so I can pounce in, nya! 🐾")
            return
        channel = ctx.author.voice.channel
        if ctx.voice_client:
            if ctx.voice_client.channel == channel:
                await ctx.send("Nya? I'm already here, silly~ 🐱")
                return
            await ctx.voice_client.move_to(channel)
        else:
            await channel.connect()
        await ctx.send("Nyaa~ Cipher is here! 🐱✨ *purrs*")
    except Exception as e:  # Future fix #5: VC full, no perms, etc.
        print(f"Join error: {e}")
        await ctx.send("Nyaa~ I tried to join but couldn't... do I have permission to join that VC? 🥺")

@bot.command(name="leave")
async def leave_cmd(ctx):
    try:
        if ctx.voice_client:
            await ctx.voice_client.disconnect()
            await ctx.send("Nyaa~ leaving... *ears droop* call me back, nya? 🐾💔")
        else:
            await ctx.send("Nya? I'm not even in a VC~")
    except Exception as e:
        print(f"Leave error: {e}")
        await ctx.send("Nyaa~ something went wrong leaving...")

# ===== MAIN CHAT + REPLY FIX =====
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    content = message.content or ""
    lower = content.lower()
    said = content.strip()

    # Commands
    if lower.startswith("cipher join") or lower.startswith("cipher leave"):
        await bot.process_commands(message)
        return

    # Is this a REPLY to Cipher? (Fix for Vermillion / PAIMON problem)
    is_reply_to_cipher = False
    replied_text = ""
    if message.reference and message.reference.message_id:
        try:  # Future fix #4: replied message deleted
            replied_msg = await message.channel.fetch_message(message.reference.message_id)
            if replied_msg and replied_msg.author == bot.user:
                is_reply_to_cipher = True
                replied_text = replied_msg.content or ""
        except Exception:
            pass

    is_mention = bot.user in message.mentions
    is_cipher = lower.startswith("cipher")
    if is_cipher:
        said = content[6:].strip()

    # Clean @ mention out of words
    if is_mention:
        said = said.replace(f"<@{bot.user.id}>", "").replace(f"<@!{bot.user.id}>", "").strip()

    talking_to_her = is_cipher or is_reply_to_cipher or is_mention

    if talking_to_her:
        if not said or not clean_words(said):
            await message.channel.send(f"Nyaa~? You called me but gave me no words? I know {len(all_words)} words so far, teach me more, nya! 🐱")
            return

        # If reply, learn context: what SHE said + what YOU said
        if is_reply_to_cipher and replied_text:
            learn(replied_text + " " + said)
        else:
            learn(said)

        new_words = clean_words(said)
        try:
            async with message.channel.typing():
                await asyncio.sleep(0.5)  # Feels human, avoids spam
                reply = generate_sentence(new_words)
                await message.channel.send(reply)
        except discord.HTTPException as e:  # Future fix: rate limit / too long
            print(f"Send failed: {e}")
            await asyncio.sleep(2)
            try:
                await message.channel.send("Nyaa~ my message got stuck... say it again, nya? 🥺")
            except:
                pass
        except Exception as e:
            print(f"Chat error: {e}")
            await message.channel.send("Nyaa~ my brain lagged... say it again, nya? 🥺")

        try:
            await bot.change_presence(activity=discord.Game(name=f"knows {len(all_words)} words | cipher join"))
        except:
            pass
        return

    # Normal chat - learn silently, don't reply
    if len(content) > 2:
        try:
            learn(content)
        except Exception as e:
            print(f"Learn error (not fatal): {e}")

    await bot.process_commands(message)
@bot.command(name="math")
async def math_cmd(ctx, *, expr: str = ""):
    # supports: !math 1+1, !math 1+1=2, !math 5 plus 5
    text = expr.lower().strip()
    text = text.replace("what is", "").replace("calculate", "").replace("solve", "").strip()
    text = text.replace("plus", "+").replace("minus", "-").replace("times", "*").replace("x", "*")
    text = text.replace("divided by", "/").replace("divide", "/").replace("over", "/")
    m = re.search(r"(\d+)\s*([\+\-\*/])\s*(\d+)\s*(?:=\s*(\d+))?", text)
    if not m:
        await ctx.send("Nya? Give me like `!math 1+1` or `!math 1+1=2` nya~ 🐱")
        return
    a = int(m.group(1))
    op = m.group(2)
    b = int(m.group(3))
    user_ans = m.group(4)
    try:
        if op == "+":
            ans = a + b
        elif op == "-":
            ans = a - b
        elif op == "*":
            ans = a * b
        elif op == "/":
            if b == 0:
                await ctx.send("Nya?! Can't divide by zero nya! 😿")
                return
            ans = a / b
            if ans == int(ans):
                ans = int(ans)
        if user_ans is not None:
            user_ans = int(user_ans)
            if user_ans == ans:
                await ctx.send(f"Nya! Yes! {a} {op} {b} = {ans} nya! You're smart! 🐱")
            else:
                await ctx.send(f"Nya? Nope... {a} {op} {b} = {ans}, not {user_ans} nya~ 😿")
        else:
            await ctx.send(f"Nya! {a} {op} {b} = {ans} nya! 🐱")
    except Exception:
        await ctx.send("Nya? That math broke my brain nya~ 😿")
# ===== START =====
TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    print("ERROR: No DISCORD_TOKEN in Render Env Vars! Add it or bot can't log in.")
else:
    bot.run(TOKEN)
