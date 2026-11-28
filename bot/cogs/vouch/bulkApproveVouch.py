import asyncio
import discord
from discord.ext import commands
from discord import app_commands
from api.approveVouch import approveVouchesByIds
from config import VOUCH_CHANNEL
import datetime
# from cogs.groups import admin_group

class bulkApproveVouches(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    
    @app_commands.command(
        name="bulk-approve-vouch",
        description="Approve a list of vouches by id (id,id,..)",
    )

    @app_commands.checks.has_permissions(ban_members=True)
    async def deleteVouch(self, interaction: discord.Interaction, ids: str):
        await interaction.response.defer()
        try:
            idsList = [int(x.strip()) for x in ids.split(",")]

            client = self.bot
            ok, response = await asyncio.to_thread(
                approveVouchesByIds,
                idsList,
                client.supabase,
            )

            if not ok:
                raise response

            if not response.data:
                await interaction.followup.send(f"Couldn't approve vouches with ID of {idsList}", ephemeral=True)
                return
                
            embed = discord.Embed(
                title=f"Vouches Approved Succesfully",
                description=f"Goodnight pookie admin <3",
                color=0x2ECC71,
                timestamp=datetime.datetime.now()
            )
            embed.set_footer(text='\u200b',icon_url=interaction.user.display_avatar.url)
            await interaction.followup.send(embed=embed)

        except Exception as e:
            embed = discord.Embed(
                title="Error executing command!",
                description=f"An error occured while trying to execute this command! Please try again later\n Error: ```{e}```",
                color=0xF39C12,
                timestamp=datetime.datetime.now()
            )
            embed.set_footer(text='\u200b',icon_url=interaction.user.display_avatar.url)
            await interaction.followup.send(embed=embed, ephemeral=True)

    @deleteVouch.error
    async def deleteVouch_error(
        self,
        interaction: discord.Interaction,
        error: app_commands.AppCommandError
    ):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "You cant delete vouches pookie :< >.<",
                ephemeral=True
            )
        else:
            raise error  # Let discord.py handle unexpected errors
        

async def setup(bot):
    await bot.add_cog(bulkApproveVouches(bot))
    