from typing import Final
import os
from dotenv import load_dotenv
import discord
from discord.ext import commands
from riot_api import get_summoner_by_name, get_ranked_stats, get_recent_matches

load_dotenv()
TOKEN: Final[str] = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"{bot.user} is now running.")
    channel = await bot.fetch_channel(1405311020737761383)
    await channel.send(
        "League Stats Bot is online.\n"
        "Use: !rank RiotName#Tag\n"
        "Example: !rank RICKOWENS#6363"
    )


@bot.command()
async def rank(ctx, riot_id: str):
    try:
        if "#" not in riot_id:
            await ctx.send("Use format: !rank RiotName#Tag")
            return

        game_name, tag_line = riot_id.split("#")

        # 1️⃣ Get summoner info
        summoner_id, puuid, summoner_name = get_summoner_by_name(game_name, tag_line, region="na1")
        if not summoner_id:
            await ctx.send(f"Could not find summoner for {riot_id}.")
            return

        # 2️⃣ Ranked stats
        ranked_data = get_ranked_stats(summoner_id, region="na1")
        if not ranked_data:
            await ctx.send(f"No ranked data found for {riot_id}.")
            return

        solo_queue = next((queue for queue in ranked_data if queue["queueType"] == "RANKED_SOLO_5x5"), None)
        if not solo_queue:
            await ctx.send(f"{riot_id} is unranked in Solo Queue.")
            return

        tier = solo_queue["tier"]
        rank_div = solo_queue["rank"]
        lp = solo_queue["leaguePoints"]
        wins = solo_queue["wins"]
        losses = solo_queue["losses"]
        winrate = round((wins / (wins + losses)) * 100, 2)
        games_played = wins + losses

        # 3️⃣ Games last 24h
        games_24h = get_recent_matches(puuid, platform_region="na1")

        # 4️⃣ Send stats
        await ctx.send(
            f"{summoner_name} (NA1)\n"
            f"Rank: {tier} {rank_div} - {lp} LP\n"
            f"Wins: {wins} | Losses: {losses}\n"
            f"Winrate: {winrate}%\n"
            f"Games this season: {games_played}\n"
            f"Games last 24h: {games_24h}"
        )

    except Exception as e:
        print("Rank command error:", e)
        await ctx.send("Error fetching rank data.")


def main():
    bot.run(TOKEN)


if __name__ == "__main__":
    main()
