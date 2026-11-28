import asyncio
import discord
from discord.ext import commands
from discord import app_commands
from api.deleteVouch import deleteVouchesByIds
from api.deleteVouchConfirmation import DeleteVouchConfirmation
from api.mitelanius import dm_user
from config import VOUCH_CHANNEL
import datetime
# from cogs.groups import admin_group

class bulkDeleteVouches(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    
    @app_commands.command(
        name="bulk-delete-vouch",
        description="Delete a list of vouches by id (id,id,..)",
    )

    @app_commands.checks.has_permissions(ban_members=True)
    async def deleteVouch(self, interaction: discord.Interaction, ids: str):
        try:
            parts = [part.strip() for part in ids.split(",")]
            if not parts or any(not part for part in parts):
                raise ValueError("Enter one or more comma-separated vouch IDs.")

            idsList = list(dict.fromkeys(int(part) for part in parts))
            if any(vouch_id <= 0 for vouch_id in idsList):
                raise ValueError("Vouch IDs must be positive integers.")
        except ValueError as e:
            await interaction.response.send_message(
                f"Invalid vouch IDs: {e}",
                ephemeral=True,
            )
            return

        ids_display = ", ".join(str(vouch_id) for vouch_id in idsList)
        description = f"Delete vouches with these IDs?\n{ids_display}"
        if len(description) > 4096:
            await interaction.response.send_message(
                "Too many IDs to show in one confirmation. Split the deletion into smaller batches.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title="Confirm bulk vouch deletion",
            description=description,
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
                deleteVouchesByIds,
                idsList,
                client.supabase,
            )

            if not ok:
                raise response

            if not response.data:
                await interaction.followup.send(
                    f"No vouches matched these IDs: {ids_display}",
                    ephemeral=True,
                )
                return

            message_manager = self.bot.get_cog("ManageMessages")
            if message_manager is None:
                raise RuntimeError("ManageMessages cog is not loaded")

            staff = interaction.user
            dm_failures = 0
            message_failures = 0

            for vouch in response.data:
                message_id  = vouch.get("messageID")
                voucheeID   = vouch.get("vouchee")
                voucherID   = vouch.get("voucher")

                dm_results = await asyncio.gather(
                    dm_user(
                        interaction, voucheeID,
                        f"A vouch you received from <@{voucherID}> has been deleted by {staff}. "
                        "-# This was part of a bulk vouch deletion; no reason was specified.",
                    ),
                    dm_user(
                        interaction, voucherID,
                        f"Your vouch for <@{voucheeID}> has been deleted by {staff}. "
                        "-# This was part of a bulk vouch deletion; no reason was specified.",
                    ),
                )
                dm_failures += sum(not sent for sent in dm_results)

                if message_id:
                    deleted, _ = await message_manager.deleteMessageById(
                        VOUCH_CHANNEL,
                        int(message_id),
                    )

                    if not deleted:
                        message_failures += 1

            embed = discord.Embed(
                title="Vouches Deleted Successfully",
                description=f"Deleted {len(response.data)} vouch(es).",
                color=0x2ECC71,
                timestamp=datetime.datetime.now()
            )
            if dm_failures:
                embed.description += f"\nCouldn't send {dm_failures} DM(s)."
            if message_failures:
                embed.description += f"\nCouldn't delete {message_failures} Discord message(s)."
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
    await bot.add_cog(bulkDeleteVouches(bot))
    