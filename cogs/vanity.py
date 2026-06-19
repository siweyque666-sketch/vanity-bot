import asyncio
import discord
from discord import app_commands
from discord.ext import commands, tasks

from config import CHECK_INTERVAL
from utils.embeds import ok, fail, info

class Vanity(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.scanner.start()

    def cog_unload(self):
        self.scanner.cancel()

    vanity = app_commands.Group(name="vanity", description="vanity role commands")

    def status_text(self, member: discord.Member) -> str:
        for activity in member.activities:
            if isinstance(activity, discord.CustomActivity):
                return activity.name or ""
        return ""

    async def log(self, guild: discord.Guild, text: str):
        channel_id = self.bot.db.get_log_channel(guild.id)
        if not channel_id:
            return
        channel = guild.get_channel(channel_id)
        if channel:
            try:
                await channel.send(embed=info(text))
            except discord.HTTPException:
                pass

    async def update_member(self, member: discord.Member):
        if member.bot:
            return
        guild = member.guild
        if not self.bot.db.is_enabled(guild.id):
            return

        status = self.status_text(member).lower()
        rows = self.bot.db.list_vanity(guild.id)

        for row in rows:
            text = row["vanity_text"].lower()
            role = guild.get_role(row["role_id"])
            if not role:
                continue
            if guild.me and role >= guild.me.top_role:
                continue

            matched = text in status
            has_role = role in member.roles

            try:
                if matched and not has_role:
                    await member.add_roles(role, reason=f"vanity matched: {text}")
                    await self.log(guild, f"> added {role.mention} to {member.mention}\n> vanity `{text}`")
                elif not matched and has_role:
                    await member.remove_roles(role, reason=f"vanity removed: {text}")
                    await self.log(guild, f"> removed {role.mention} from {member.mention}\n> vanity `{text}`")
            except discord.Forbidden:
                await self.log(guild, f"> failed to update {member.mention}\n> check permissions")
            except discord.HTTPException:
                await asyncio.sleep(2)

    @commands.Cog.listener()
    async def on_presence_update(self, before, after):
        await self.update_member(after)

    @tasks.loop(seconds=CHECK_INTERVAL)
    async def scanner(self):
        await self.bot.wait_until_ready()
        for guild in self.bot.guilds:
            if not self.bot.db.is_enabled(guild.id):
                continue
            for member in guild.members:
                await self.update_member(member)
                await asyncio.sleep(0.15)

    @vanity.command(name="set", description="set vanity text and role")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def vanity_set(self, interaction: discord.Interaction, text: str, role: discord.Role):
        if role >= interaction.guild.me.top_role:
            await interaction.response.send_message(embed=fail("move my role above that role first"), ephemeral=True)
            return

        self.bot.db.set_vanity(interaction.guild.id, text, role.id)
        await interaction.response.send_message(embed=ok(f"vanity `{text.lower()}` will give {role.mention}"))

    @vanity.command(name="remove", description="remove vanity text")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def vanity_remove(self, interaction: discord.Interaction, text: str):
        removed = self.bot.db.remove_vanity(interaction.guild.id, text)
        if removed:
            await interaction.response.send_message(embed=ok(f"removed vanity `{text.lower()}`"))
        else:
            await interaction.response.send_message(embed=fail("that vanity does not exist"), ephemeral=True)

    @vanity.command(name="list", description="list vanity roles")
    async def vanity_list(self, interaction: discord.Interaction):
        rows = self.bot.db.list_vanity(interaction.guild.id)
        if not rows:
            await interaction.response.send_message(embed=info("> no vanity roles configured"))
            return

        lines = []
        for row in rows:
            role = interaction.guild.get_role(row["role_id"])
            lines.append(f"> `{row['vanity_text']}` — {role.mention if role else '`deleted role`'}")
        await interaction.response.send_message(embed=info("\n".join(lines)))

    @vanity.command(name="check", description="check user vanity")
    async def vanity_check(self, interaction: discord.Interaction, user: discord.Member):
        if user.bot:
            await interaction.response.send_message(embed=fail("bots are ignored"), ephemeral=True)
            return

        status = self.status_text(user)
        rows = self.bot.db.list_vanity(interaction.guild.id)
        matches = [f"`{r['vanity_text']}`" for r in rows if r["vanity_text"].lower() in status.lower()]

        if matches:
            msg = f"> {user.mention} has a vanity match\n> status `{status}`\n> matched {', '.join(matches)}"
        else:
            msg = f"> {user.mention} has no vanity match\n> status `{status or 'none'}`"
        await interaction.response.send_message(embed=info(msg))

    @vanity.command(name="logs", description="set vanity log channel")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def vanity_logs(self, interaction: discord.Interaction, channel: discord.TextChannel):
        self.bot.db.set_log_channel(interaction.guild.id, channel.id)
        await interaction.response.send_message(embed=ok(f"vanity logs set to {channel.mention}"))

    @vanity.command(name="enable", description="enable vanity system")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def vanity_enable(self, interaction: discord.Interaction):
        self.bot.db.set_enabled(interaction.guild.id, True)
        await interaction.response.send_message(embed=ok("vanity system enabled"))

    @vanity.command(name="disable", description="disable vanity system")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def vanity_disable(self, interaction: discord.Interaction):
        self.bot.db.set_enabled(interaction.guild.id, False)
        await interaction.response.send_message(embed=ok("vanity system disabled"))

async def setup(bot):
    await bot.add_cog(Vanity(bot))
