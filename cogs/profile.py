import discord
from discord import app_commands
from discord.ext import commands
from utils.embeds import fail, ok
from config import OWNER_ID

class Profile(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    profile_group = app_commands.Group(name="bot", description="bot profile commands")

    async def owner_only(self, interaction):
        if interaction.user.id != OWNER_ID:
            await interaction.response.send_message(embed=fail("owner only"), ephemeral=True)
            return False
        return True

    @profile_group.command(name="avatar", description="change bot avatar")
    async def avatar(self, interaction: discord.Interaction, image: discord.Attachment):
        if not await self.owner_only(interaction):
            return
        await interaction.response.defer(ephemeral=True)
        data = await image.read()
        await self.bot.user.edit(avatar=data)
        await interaction.followup.send(embed=ok("bot avatar updated"), ephemeral=True)

    @profile_group.command(name="banner", description="change bot banner")
    async def banner(self, interaction: discord.Interaction, image: discord.Attachment):
        if not await self.owner_only(interaction):
            return
        await interaction.response.send_message(embed=fail("discord may block bot banner edits"), ephemeral=True)

    @profile_group.command(name="bio", description="change bot bio")
    async def bio(self, interaction: discord.Interaction, text: str):
        if not await self.owner_only(interaction):
            return
        await interaction.response.send_message(embed=fail("discord may block bot bio edits"), ephemeral=True)

async def setup(bot):
    await bot.add_cog(Profile(bot))
