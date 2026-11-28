import discord


class DeleteVouchConfirmation(discord.ui.View):
    def __init__(self, user_id, timeout=60):
        super().__init__(timeout=timeout)
        self.user_id = user_id
        self.confirmed = False
        self.message = None

    async def interaction_check(self, interaction):
        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                "Only the person who ran the command can confirm this deletion.",
                ephemeral=True,
            )
            return False
        return True

    @discord.ui.button(label="Confirm deletion", style=discord.ButtonStyle.danger)
    async def confirm(self, interaction, button):
        button.disabled = True
        await interaction.response.edit_message(
            content="Deletion confirmed. Processing...",
            embed=None,
            view=None,
        )
        self.confirmed = True
        self.stop()

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction, button):
        button.disabled = True
        await interaction.response.edit_message(
            content="Deletion cancelled. Nothing was deleted.",
            embed=None,
            view=None,
        )
        self.stop()

    async def on_timeout(self):
        if self.message is not None:
            await self.message.edit(
                content="Confirmation expired. Nothing was deleted.",
                embed=None,
                view=None,
            )
