import logging
import discord
from discord.ext import commands
from discord import app_commands

from config import DISCORD_TOKEN
from database import Database
from utils.embeds import fail

logging.basicConfig(
    level=logging.INFO,
    format="[%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("logs/bot.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

class VanityBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.guilds = True
        intents.members = True
        intents.presences = True

        super().__init__(
            command_prefix=commands.when_mentioned,
            intents=intents,
            help_command=None
        )

        self.db = Database()

    async def setup_hook(self):
        await self.load_extension("cogs.vanity")
        await self.load_extension("cogs.profile")
        synced = await self.tree.sync()
        logging.info("synced %s slash commands", len(synced))

    async def on_ready(self):
        logging.info("logged in as %s", self.user)
        logging.info("serving %s guilds", len(self.guilds))
        await self.change_presence(activity=discord.CustomActivity(name="@plains"))

    async def on_guild_join(self, guild):
        self.db.ensure_guild(guild.id)

bot = VanityBot()

@bot.tree.error
async def on_tree_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    try:
        if interaction.response.is_done():
            await interaction.followup.send(embed=fail("something went wrong"), ephemeral=True)
        else:
            await interaction.response.send_message(embed=fail("something went wrong"), ephemeral=True)
    except Exception:
        pass
    logging.exception("command error", exc_info=error)

if not DISCORD_TOKEN:
    raise RuntimeError("DISCORD_TOKEN missing. Add it to .env")

bot.run(DISCORD_TOKEN)
