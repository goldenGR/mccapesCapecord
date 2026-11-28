import discord
from discord.ext import commands
from discord import app_commands
import datetime

from api.createVouchEmbed import createVouchEmbed
from api.vouch import submitVouch
from api.getVouch import getVouchLeaderboard

class leaderBooard(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def leaderBoard(self, interaction: discord.Interaction):
        await interaction.response.defer()

        try:
            supabase = self.bot.supabase

            success, leaderBoardData = getVouchLeaderboard(supabase)

            if not success:
                raise Exception(leaderBoardData)

            embed = discord.Embed(
                title="MinecraftCapes | CapeCord Vouch Leaderboard",
                description="**Top 10 most vouched members**\n\u200b",
                color=0x2ECC71,
                timestamp=datetime.datetime.now()
            )

            medals = ["🥇", "🥈", "🥉"]

            if not leaderBoardData:
                embed.description = "No vouches found yet!"
            else:
                leaderboard = ""

                for index, entry in enumerate(leaderBoardData):
                    vouchee = entry["vouchee"]
                    count = entry["vouches"]

                    rank = medals[index] if index < 3 else f"`#{index + 1}`"

                    leaderboard += (
                        f"{rank} <@{vouchee}> — **{count:,}** vouches\n"
                    )

                embed.description += leaderboard

            embed.set_footer(
                text="CapeCord • Vouch Statistics",
                icon_url=interaction.user.display_avatar.url
            )

            await interaction.followup.send(embed=embed)

        except Exception as e:
            print("LEADERBOARD ERROR:", e)
            await interaction.followup.send(
                "An error occurred while fetching the leaderboard.",
                ephemeral=True
            )

        except Exception as e:
            embed = discord.Embed(
                title="Error executing command!",
                description=f"An error occured while trying to execute this command! Please try again later\n Error: ```{e}```",
                color=0xF39C12,
                timestamp=datetime.datetime.now()
            )
            embed.set_footer(text='\u200b',icon_url=interaction.user.display_avatar.url)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @leaderBoard.error
    async def addVouch_error(
        self,
        interaction: discord.Interaction,
        error: app_commands.AppCommandError
    ):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "You cant add vouches pookie >.< Why u triyng",
                ephemeral=True
            )
        else:
            raise error

    
    @commands.command(name="leaderboard", aliases=["lb"])
    async def leaderboard_prefix(self, ctx):
        await self.showLeaderboard(ctx)

    @app_commands.command(name="leaderboard")
    async def leaderboard_slash(self, interaction: discord.Interaction):
        await interaction.response.defer()
        await self.showLeaderboard(interaction.followup)
        

async def setup(bot):
    await bot.add_cog(leaderBooard(bot))
    