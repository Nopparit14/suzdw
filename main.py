from flask import Flask, request, jsonify
import discord
from discord.ext import commands
import threading

# =============== CONFIG ===============
BOT_TOKEN  = "MTQxNjI3MjkxODM0MTc0Njg1MA.GdCs6i.oZ7L87XKI691HY7Y_eYxAyogmTNx3NhzhsdpiU"
GUILD_ID   = 1368173026704621659          # ID เซิร์ฟเวอร์ของคุณ (เอาไว้ใช้ต่อได้)
API_SECRET = "https://testshop.suzmdzdx.site/index.php"          # ต้องตรงกับใน panel.php
API_PORT   = 10000                       # port ที่จะให้ Flask เปิด
# ======================================

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)
app = Flask(__name__)

@bot.event
async def on_ready():
    print(f"[BOT] Logged in as {bot.user} (ID: {bot.user.id})")

@app.post("/api/send")
def api_send():
    data = request.get_json(force=True)

    if data.get("secret") != API_SECRET:
        return jsonify({"error": "unauthorized"}), 403

    channel_id = int(data.get("channel_id"))
    title      = data.get("title", "")
    message    = data.get("message", "")
    color_hex  = data.get("color", "#00aaff").lstrip("#")

    try:
        r = int(color_hex[0:2], 16)
        g = int(color_hex[2:4], 16)
        b = int(color_hex[4:6], 16)
    except Exception:
        r, g, b = 0, 170, 255

    bot.loop.create_task(send_embed(channel_id, title, message, r, g, b))

    return jsonify({"status": "ok"})

async def send_embed(channel_id: int, title: str, description: str, r: int, g: int, b: int):
    channel = bot.get_channel(channel_id)
    if channel is None:
        print(f"[API] ไม่พบ channel id {channel_id}")
        return

    embed = discord.Embed(
        title=title or "ประกาศ",
        description=description or "-",
        color=discord.Color.from_rgb(r, g, b),
    )
    embed.set_footer(text="ส่งจาก Web Admin Panel")

    await channel.send(embed=embed)

def run_flask():
    # host=\"0.0.0.0\" เพื่อให้ Railway/VPS รับจากภายนอกได้
    app.run(host="0.0.0.0", port=API_PORT)

if __name__ == "__main__":
    t = threading.Thread(target=run_flask, daemon=True)
    t.start()
    bot.run(BOT_TOKEN)
