import asyncio
import discord
from discord.ext import commands
from discord import app_commands
from api.deleteVouch import deleteVouchById
from api.deleteVouchConfirmation import DeleteVouchConfirmation
from api.mitelanius import dm_user
from config import VOUCH_CHANNEL
import datetime
# from cogs.groups import admin_group

class deleteVouch(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    
    @app_commands.command(
        name="delete-vouch",
        description="Delete a vouch by id",
    )

    @app_commands.checks.has_permissions(ban_members=True)
    async def deleteVouch(self, interaction: discord.Interaction, id: int, reason: str = ""):
        delete_reason = reason.strip() or "No delete reason specified"
        embed = discord.Embed(
            title="Confirm vouch deletion",
            description=f"Delete vouch ID **{id}**?\nReason: {delete_reason}",
            color=0xE74C3C,
        )
        view = DeleteVouchConfirmation(interaction.user.id)
        await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        view.message = await interaction.original_response()
        await view.wait()

        if not view.confirmed:
            return

        try:
            client = self.bot
            ok, response = await asyncio.to_thread(
                deleteVouchById,
                id,
                client.supabase,
            )

            if not ok:
                raise response

            if not response.data:
                await interaction.followup.send(f"Couldn't delete vouch with ID of {id}", ephemeral=True)
                return

            vouchData = response.data[0]

            message_id  = vouchData.get("messageID")
            voucheeID   = vouchData.get("vouchee")
            voucherID   = vouchData.get("voucher")
            staff       = interaction.user.mention

            if message_id:
                message_manager = self.bot.get_cog("ManageMessages")
                if message_manager is None:
                    raise RuntimeError("ManageMessages cog is not loaded")

                deleted, result = await message_manager.deleteMessageById(
                    VOUCH_CHANNEL,
                    int(message_id),
                )
                if not deleted:
                    raise result

            sent_vouchee, sent_voucher = await asyncio.gather(
                dm_user(
                    interaction, voucheeID,
                    f"A vouch you received from <@{voucherID}> has been deleted by {staff}. \n Reason: {delete_reason}",
                ),
                dm_user(
                    interaction, voucherID,
                    f"Your vouch for <@{voucheeID}> has been deleted by {staff}. \n Reason: {delete_reason}",
                ),
            )

            msg = f"Vouch ID {id} was deleted. Reason: {delete_reason}"
            if not (sent_vouchee and sent_voucher):
                msg += "\n(Couldn't DM one or both users.)"

            embed = discord.Embed(
                title=f"Vouch Deleted Succesfully",
                description=f"Goodnight pookie admin <3 \n {msg}",
                color=0x2ECC71,
                timestamp=datetime.datetime.now()
            )
            embed.set_footer(text='\u200b',icon_url=interaction.user.display_avatar.url)
            await interaction.followup.send(embed=embed, ephemeral=True)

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
    await bot.add_cog(deleteVouch(bot))
    