from discord.ext import commands


class ManageMessages(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def deleteMessageById(self, channelId, messageId):
        try:
            channel = self.bot.get_channel(channelId)

            if channel is None:
                channel = await self.bot.fetch_channel(channelId)

            message = await channel.fetch_message(messageId)
            await message.delete()
            return True, message

        except Exception as e:
            return False, e


async def setup(bot):
    await bot.add_cog(ManageMessages(bot))