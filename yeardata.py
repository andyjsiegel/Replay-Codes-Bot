import io
from datetime import datetime, timezone

import cv2
import discord
import numpy as np
from discord import app_commands

BAR_WIDTH = 400
BAR_HEIGHT = 40
BAR_PADDING = 5
TRACK_COLOR_BGR = (141, 127, 116)  # #747f8d
FILL_COLOR_BGR = (129, 181, 67)    # #43b581


def get_progress(dt: datetime) -> float:
    """Percentage of dt's calendar year that has elapsed, as of dt (UTC)."""
    year = dt.year
    start = datetime(year, 1, 1, tzinfo=timezone.utc)
    end = datetime(year + 1, 1, 1, tzinfo=timezone.utc)
    return (dt - start) / (end - start) * 100


def render_progress_bar(progress: float) -> bytes:
    """Draws a black/gray/green progress bar (like the JS canvas version) and returns PNG bytes."""
    img = np.zeros((BAR_HEIGHT, BAR_WIDTH, 3), dtype=np.uint8)

    track_w = BAR_WIDTH - 2 * BAR_PADDING
    track_h = BAR_HEIGHT - 2 * BAR_PADDING
    cv2.rectangle(
        img,
        (BAR_PADDING, BAR_PADDING),
        (BAR_PADDING + track_w - 1, BAR_PADDING + track_h - 1),
        TRACK_COLOR_BGR,
        thickness=-1,
    )

    fill_w = int((track_w / 100) * progress)
    if fill_w > 0:
        cv2.rectangle(
            img,
            (BAR_PADDING, BAR_PADDING),
            (BAR_PADDING + fill_w - 1, BAR_PADDING + track_h - 1),
            FILL_COLOR_BGR,
            thickness=-1,
        )

    success, buffer = cv2.imencode(".png", img)
    return buffer.tobytes()


def setup(tree: app_commands.CommandTree):
    @tree.command(name="yeardata", description="Sends the percentage of the year")
    async def yeardata(interaction: discord.Interaction):
        now = interaction.created_at
        progress = get_progress(now)
        image_bytes = render_progress_bar(progress)
        file = discord.File(io.BytesIO(image_bytes), filename="yearprogress.png")
        await interaction.response.send_message(
            content=f"**{now.year}** is **{progress:.2f}%** complete.",
            file=file,
        )
