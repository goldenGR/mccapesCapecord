"""
Discord bot: /purge start_date end_date [user]
Deletes messages in the current channel between two dates (inclusive, UTC).
- Any user can run it to delete their OWN messages.
- Admins can also pass `user` to delete another member's messages.

Setup:
    pip install -U discord.py
    export DISCORD_TOKEN="your-bot-token"
    python purge_bot.py

Bot permissions needed in the channel: View Channel, Read Message History,
Manage Messages (required to delete messages the bot didn't author).
Invite with scopes: bot + applications.commands
"""

import os
from datetime import datetime, timedelta, timezone
from typing import Optional

import discord
from discord import app_commands

TOKEN = os.environ["PURGE_TOKEN"]


class PurgeBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()


client = PurgeBot()


def parse_date(text: str) -> datetime:
    return datetime.strptime(text.strip(), "%Y-%m-%d").replace(tzinfo=timezone.utc)


class ConfirmView(discord.ui.View):
    def __init__(self, requester, target, channel, start, end):
        super().__init__(timeout=60)
        self.requester = requester
        self.target = target
        self.channel = channel
        self.start = start
        self.end = end

    @discord.ui.button(label="Delete", style=discord.ButtonStyle.danger)
    async def confirm(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.requester.id:
            return await interaction.response.send_message("This isn't your prompt.", ephemeral=True)

        await interaction.response.edit_message(content="Deleting… this can take a while.", view=None)
        try:
            deleted = await self.channel.purge(
                limit=None,
                check=lambda m: m.author.id == self.target.id,
                after=self.start,
                before=self.end,
            )
            await interaction.edit_original_response(content=f"Done. Deleted {len(deleted)} message(s).")
        except discord.Forbidden:
            await interaction.edit_original_response(
                content="I'm missing permissions (need Manage Messages + Read Message History)."
            )
        except discord.HTTPException as e:
            await interaction.edit_original_response(content=f"Discord error: {e}")

    @discord.ui.button(label="Cancel", style=discord.ButtonStyle.secondary)
    async def cancel(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user.id != self.requester.id:
            return await interaction.response.send_message("This isn't your prompt.", ephemeral=True)
        await interaction.response.edit_message(content="Cancelled.", view=None)


@client.tree.command(name="purge", description="Delete your messages in this channel between two dates")
@app_commands.describe(
    start_date="Start date, format YYYY-MM-DD",
    end_date="End date (inclusive), format YYYY-MM-DD",
    user="(Admins only) Member whose messages to delete. Defaults to you.",
)
@app_commands.guild_only()
async def purge(
    interaction: discord.Interaction,
    start_date: str,
    end_date: str,
    user: Optional[discord.Member] = None,
):
    target = user or interaction.user
    if target.id != interaction.user.id and not interaction.user.guild_permissions.administrator:
        return await interaction.response.send_message(
            "Only admins can delete other users' messages.", ephemeral=True
        )

    try:
        start = parse_date(start_date)
        end = parse_date(end_date) + timedelta(days=1)  # make end date inclusive
    except ValueError:
        return await interaction.response.send_message(
            "Invalid date. Use the format YYYY-MM-DD, e.g. 2026-01-31.", ephemeral=True
        )

    if start >= end:
        return await interaction.response.send_message(
            "Start date must be before the end date.", ephemeral=True
        )

    who = "all your messages" if target.id == interaction.user.id else f"all messages by {target.mention}"
    view = ConfirmView(interaction.user, target, interaction.channel, start, end)
    await interaction.response.send_message(
        f"Delete **{who}** in this channel from **{start_date}** to **{end_date}** (UTC)?\n"
        "This cannot be undone.",
        view=view,
        ephemeral=True,
    )


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")


client.run(TOKEN)