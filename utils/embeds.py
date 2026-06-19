import discord
from config import EMBED_COLOR

def make_embed(description: str):
    return discord.Embed(description=description, color=EMBED_COLOR)

def ok(text: str):
    return make_embed(f"> {text}")

def fail(text: str):
    return make_embed(f"> {text}")

def info(text: str):
    return make_embed(text if text.startswith(">") else f"> {text}")
