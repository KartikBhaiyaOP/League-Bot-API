import discord
from discord.ext import commands
import asyncio
import os
from threading import Thread
import database as db
from web_app import app

TOKEN = os.getenv("DISCORD_BOT_TOKEN")
GUILD_ID = 1420685552390504520
ADMIN_ROLE_ID = 1422527576659722251
OWNER_ID = 229508905582067712

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='+', intents=intents)

@bot.event
async def on_ready():
    print(f"Bot logged in as {bot.user}")
    print(f"Web interface available at http://0.0.0.0:5000")

@bot.command(name="registerteam")
@commands.has_role(OWNER_ID)
async def register_team(ctx, shortcode: str, fullname: str, group: str):
    db.add_team(shortcode, fullname, group)
    await ctx.send(f"✅ Team **{fullname}** registered under group **{group}**")

@bot.command(name="registerwin")
@commands.has_role(ADMIN_ROLE_ID)
async def reg_win(ctx, shortcode: str):
    db.register_win(shortcode)
    await ctx.send(f"🏆 Win registered for team `{shortcode}`")

@bot.command(name="registerloss")
@commands.has_role(ADMIN_ROLE_ID)
async def reg_loss(ctx, shortcode: str):
    db.register_loss(shortcode)
    await ctx.send(f"💀 Loss registered for team `{shortcode}`")

@bot.command(name="standings")
async def show_standings(ctx, group: str = None):
    teams = db.get_standings(group)
    
    if not teams:
        await ctx.send("📊 No teams registered yet!")
        return
    
    embed = discord.Embed(title=f"🏆 Tournament Standings{' - Group ' + group if group else ''}", color=discord.Color.gold())
    
    standings_text = "```\n"
    standings_text += f"{'Rank':<5} {'Team':<20} {'GP':<4} {'W':<4} {'L':<4} {'Pts':<5}\n"
    standings_text += "-" * 50 + "\n"
    
    for idx, team in enumerate(teams, 1):
        standings_text += f"{idx:<5} {team['fullname'][:18]:<20} {team['matches_played']:<4} {team['wins']:<4} {team['losses']:<4} {team['points']:<5}\n"
    
    standings_text += "```"
    embed.description = standings_text
    
    await ctx.send(embed=embed)

@bot.command(name="resetdb")
async def reset_db(ctx):
    if ctx.author.id != OWNER_ID:
        await ctx.send("❌ You don't have permission for this command. Get better 💀")
        return
    db.reset_database()
    await ctx.send("⚠️ Database has been reset by the owner.")

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRole):
        await ctx.send("🚫 You're not allowed to use this command. Get better 💀")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("⚠️ Missing argument! Please check your command usage.")
    elif isinstance(error, commands.CommandNotFound):
        pass
    else:
        await ctx.send("⚠️ Unexpected error occurred.")
        print(f"Error: {error}")

def run_flask():
    app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)

if __name__ == "__main__":
    db.init_db()
    
    flask_thread = Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    bot.run(TOKEN)
