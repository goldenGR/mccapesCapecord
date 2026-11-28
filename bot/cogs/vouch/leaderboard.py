import discord
from discord.ext import commands
from discord import app_commands
import datetime

from api.getVouch import getVouchLeaderboard


class LeaderBoard(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def build_embed(self, user: discord.abc.User) -> discord.Embed:
        success, leaderboard_data = getVouchLeaderboard(self.bot.supabase)

        if not success:
            raise Exception(leaderboard_data)

        embed = discord.Embed(
            title="MinecraftCapes | CapeCord Vouch Leaderboard",
            color=0x2ECC71,
            timestamp=datetime.datetime.now()
        )

        if not leaderboard_data:
            embed.description = "No vouches found yet!"
        else:
            medals = ["🥇", "🥈", "🥉"]
            lines = []
            for index, entry in enumerate(leaderboard_data):
                rank = medals[index] if index < 3 else f"`#{index + 1}`"
                lines.append(
                    f"{rank} <@{entry['vouchee']}> — **{entry['vouches']:,}** vouches"
                )
            embed.description = "**Top 10 most vouched members**\n\u200b\n" + "\n".join(lines)

        embed.set_footer(
            text="CapeCord • Vouch Statistics",
            icon_url=user.display_avatar.url
        )
        return embed

    def error_embed(self, user: discord.abc.User, error: Exception) -> discord.Embed:
        embed = discord.Embed(
            title="Error executing command!",
            description=f"An error occurred while trying to execute this command! Please try again later.\nError: ```{error}```",
            color=0xF39C12,
            timestamp=datetime.datetime.now()
        )
        embed.set_footer(text="\u200b", icon_url=user.display_avatar.url)
        return embed

    # Prefix command: !leaderboard / !lb
    @commands.command(name="leaderboard", aliases=["lb"])
    async def leaderboard_prefix(self, ctx: commands.Context):
        try:
            embed = await self.build_embed(ctx.author)
            await ctx.send(embed=embed)
        except Exception as e:
            print("LEADERBOARD ERROR:", e)
            await ctx.send(embed=self.error_embed(ctx.author, e))

    # Slash command: /leaderboard
    @app_commands.command(name="leaderboard", description="Show the top 10 most vouched members")
    async def leaderboard_slash(self, interaction: discord.Interaction):
        await interaction.response.defer()
        try:
            embed = await self.build_embed(interaction.user)
            await interaction.followup.send(embed=embed)
        except Exception as e:
            print("LEADERBOARD ERROR:", e)
            await interaction.followup.send(
                embed=self.error_embed(interaction.user, e),
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(LeaderBoard(bot))