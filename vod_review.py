import re

import discord
from discord import app_commands

VOD_FORUM_CHANNEL_ID = 1524040309271429140 # TODO: edit this to be tale server's channel and not my own server's channel 
TALE_REVIEW_RULES_CHANNEL_ID = 1524063978664235168 # TODO: edit this to be tale server's channel and not my own server's channel

MAPS_BY_GAMEMODE = {
    "Control": [
        "Antarctic Peninsula",
        "Busan",
        "Ilios",
        "Lijiang Tower",
        "Nepal",
        "Oasis",
        "Samoa"
    ],
    "Escort": [
        "Circuit Royal",
        "Dorado",
        "Havana",
        "Junkertown",
        "Rialto",
        "Route 66",
        "Shambali Monastery",
        "Watchpoint: Gibraltar"
    ],
    "Flashpoint": [
        "Aatlis",
        "New Junk City",
        "Suravasa"
    ],
    "Hybrid": [
        "Blizzard World",
        "Eichenwalde",
        "Hollywood",
        "King's Row",
        "Midtown",
        "Neon Junction",
        "Numbani",
        "Paraiso"
    ],
    "Push": [
        "Colosseo",
        "Esperanca",
        "New Queen Street",
        "Runasapi"
    ]
}

OVERWATCH_MAPS = [ow_map for maps in MAPS_BY_GAMEMODE.values() for ow_map in maps] # flattened array of maps

HEROES_BY_ROLE = {
    "Tank": [
        "D.Va",
        "Domina",
        "Doomfist",
        "Hazard",
        "Junker Queen",
        "Mauga",
        "Orisa",
        "Ramattra",
        "Reinhardt",
        "Roadhog",
        "Sigma",
        "Winston",
        "Wrecking Ball",
        "Zarya"
    ],
    "Damage": [
        "Anran",
        "Ashe",
        "Bastion",
        "Cassidy",
        "Echo",
        "Emre",
        "Freja",
        "Genji",
        "Hanzo",
        "Junkrat",
        "Mei",
        "Pharah",
        "Reaper",
        "Shion",
        "Sierra",
        "Sojourn",
        "Soldier 76",
        "Sombra",
        "Symmetra",
        "Torbjorn",
        "Tracer",
        "Vendetta",
        "Venture",
        "Widowmaker"
    ],
    "Support": [
        "Ana",
        "Baptiste",
        "Brigitte",
        "Illari",
        "Jetpack Cat",
        "Juno",
        "Kiriko",
        "Lifeweaver",
        "Lucio",
        "Mercy",
        "Mizuki",
        "Moira",
        "Wuyang",
        "Zenyatta"
    ]
}

OVERWATCH_HEROES = [hero for heroes in HEROES_BY_ROLE.values() for hero in heroes] # flattened array of heroes

# Matches a rank name (or its shorthand) followed by a division 1-5, e.g.
# "Silver 3", "Silver3", or "S3". Longer/more specific names are listed
# before their prefixes (e.g. "Grandmaster"/"GM" before "Master"/"M") so
# they get priority when both could otherwise match.
RANK_PATTERN = re.compile(
    r"\b(?:Bronze|Silver|Gold|Platinum|Diamond|Grandmaster|GM|Master|Champion|B|S|G|P|D|M|C)\s?[1-5]\b",
    re.IGNORECASE
)

RANK_TIERS = ["Bronze", "Silver", "Gold", "Platinum", "Diamond", "Master", "Grandmaster", "Champion"]


class VODReviewModal(discord.ui.Modal, title="VOD Review Submission"):
    """
    Take in role and gamemode from Modal 1 to filter heroes and maps by them to meet the 25 option limit enforced by Discord modal
    """
    def __init__(self, role: str, gamemode: str, rank: str):
        super().__init__()
        self.rank = rank

        self.hero_select = discord.ui.Select(
            placeholder="Select your hero",
            options=[discord.SelectOption(label=hero) for hero in HEROES_BY_ROLE[role]],
            required=True
        )
        self.map_select = discord.ui.Select(
            placeholder="Select the map",
            options=[discord.SelectOption(label=ow_map) for ow_map in MAPS_BY_GAMEMODE[gamemode]],
            required=True
        )
        self.replay_code = discord.ui.TextInput(
            placeholder="e.g. AB12CD",
            max_length=6
        )
        self.username = discord.ui.TextInput(
            placeholder="Your in-game name",
            max_length=32
        )
        self.notes = discord.ui.TextInput(
            style=discord.TextStyle.paragraph,
            placeholder="4-5 sentences of notes from the game",
            min_length=400,
            max_length=4000
        )

        self.add_item(discord.ui.Label(text="Hero", component=self.hero_select))
        self.add_item(discord.ui.Label(text="Map", component=self.map_select))
        self.add_item(discord.ui.Label(text="Replay Code", component=self.replay_code))
        self.add_item(discord.ui.Label(text="In-Game Username", component=self.username))
        self.add_item(discord.ui.Label(text="Notes", component=self.notes))

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)

        title = f"{self.replay_code.value.upper()} | {self.map_select.values[0]} | {self.username.value} | {self.rank} | {self.hero_select.values[0]}"[:100] # format title and trim to 100 characters (discord max)
        body = f"{self.notes.value}\n\nSubmitted by {interaction.user.mention}" # add author

        try:
            client = interaction.client
            forum = client.get_channel(VOD_FORUM_CHANNEL_ID) or await client.fetch_channel(VOD_FORUM_CHANNEL_ID)
            thread, _ = await forum.create_thread(name=title, content=body)
            await interaction.followup.send(f"Your VOD review request has been posted: {thread.mention}", ephemeral=True)
        except Exception as e:
            await interaction.followup.send(f"Failed to create your forum post: {e}", ephemeral=True)



class VODReviewSetupView(discord.ui.View):
    """
    Vod Review Setup View
    Shows 4 option selects of Role, Gamemode, Rank, and Division
    """
    def __init__(self):
        super().__init__(timeout=600)

    @discord.ui.select(placeholder="What role?", row=0,
                       options=[discord.SelectOption(label=role) for role in HEROES_BY_ROLE])
    async def role_select(self, interaction: discord.Interaction, select: discord.ui.Select):
        await interaction.response.defer()

    @discord.ui.select(placeholder="What gamemode?", row=1,
                       options=[discord.SelectOption(label=gamemode) for gamemode in MAPS_BY_GAMEMODE])
    async def gamemode_select(self, interaction: discord.Interaction, select: discord.ui.Select):
        await interaction.response.defer()

    @discord.ui.select(placeholder="What rank?", row=2,
                       options=[discord.SelectOption(label=tier) for tier in RANK_TIERS])
    async def rank_select(self, interaction: discord.Interaction, select: discord.ui.Select):
        await interaction.response.defer()

    @discord.ui.select(placeholder="What division?", row=3,
                       options=[discord.SelectOption(label=str(division)) for division in range(1, 6)])
    async def division_select(self, interaction: discord.Interaction, select: discord.ui.Select):
        await interaction.response.defer()

    @discord.ui.button(label="Continue", style=discord.ButtonStyle.primary, row=4)
    async def continue_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        missing = [name for name, select in (("role", self.role_select),
                                             ("gamemode", self.gamemode_select),
                                             ("rank", self.rank_select),
                                             ("division", self.division_select)) if not select.values]
        if missing:
            await interaction.response.send_message(f"Please select a {', '.join(missing)} first.", ephemeral=True)
            return
        rank = f"{self.rank_select.values[0]} {self.division_select.values[0]}"
        await interaction.response.send_modal(
            VODReviewModal(self.role_select.values[0], self.gamemode_select.values[0], rank)
        )


def setup(tree: app_commands.CommandTree):
    @tree.command(name="vodreview", description="Submit a VOD review request")
    async def vodreview(interaction: discord.Interaction):
        await interaction.response.send_message(
            "Set up your VOD review, then hit **Continue**:",
            view=VODReviewSetupView(),
            ephemeral=True
        )

# ====== VALIDATION OF STUDENT POSTED VODS ======
async def handle_forum_post(message: discord.Message) -> bool:
    """Validate a new VOD review forum post; returns True if the message was one."""
    # The starter message of a forum post shares its ID with the thread
    if not (isinstance(message.channel, discord.Thread)
            and message.channel.parent_id == VOD_FORUM_CHANNEL_ID
            and message.id == message.channel.id):
        return False

    vod_title = message.channel.name
    applied_tags = message.channel.applied_tags
    tag_names = [tag.name for tag in applied_tags]
    print(tag_names)
    issues = ""

    # if '|' not in vod_title:
    #     custom_response = "Use '|' as separators in your post's title."
    #     await message.reply(INCORRECT_TITLE_MSG[0] + " " + custom_response + " " + INCORRECT_TITLE_MSG[1])
    #     return True

    if not any(map.lower() in vod_title.lower() for map in OVERWATCH_MAPS):
        issues += "- I could not find a map in your post's title. Your post should say what map this game was played on. If there is a map and I missed it, ignore this message.\n\n"

    if 'Cassidy Request' not in tag_names and not any(hero.lower() in vod_title.lower() for hero in OVERWATCH_HEROES):
        issues += "- I could not find a hero in your post's title. Your post should say what hero you played for the majority of the game. If your hero is there and I missed it, ignore this message.\n\n"

    if not RANK_PATTERN.search(vod_title):
        issues += "- I could not find a rank and division in your post's title (e.g. 'Diamond 3' or 'D3'). If there is one and I missed it, ignore this message.\n"

    notes = message.content
    if len(notes) < 400:
        if len(issues) > 0: issues += "\n"
        issues += f"**Your post needs to have 4-5 sentences of notes from the game. If you do not have these notes, Tale will reroll should you win the raffle. Check <#{TALE_REVIEW_RULES_CHANNEL_ID}> for more details.**"

    if len(issues) > 0:
        await message.reply(issues)
    else:
        await message.reply("Your VOD review request follows all the rules and looks good!")
    return True
