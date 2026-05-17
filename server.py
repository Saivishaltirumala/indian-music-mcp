from contextlib import asynccontextmanager

import httpx
from mcp.server.fastmcp import FastMCP, Context

from models import GENRES, Genre, Song, Album
from itunes import fetch_top_songs, fetch_top_albums


@asynccontextmanager
async def lifespan(server: FastMCP):
    async with httpx.AsyncClient() as client:
        yield {"http_client": client}


mcp = FastMCP(
    "Indian Music Charts",
    instructions=(
        "Provides real-time Indian music chart data (top songs and albums) "
        "from iTunes India, filtered by regional language genre. "
        "Supports Bollywood, Telugu, Tamil, Punjabi, Marathi, and more. "
        "Charts are ranked by paid downloads, updated multiple times daily."
    ),
    lifespan=lifespan,
    host="0.0.0.0",
    port=7860,
)


@mcp.tool()
async def list_genres() -> list[Genre]:
    """List all supported Indian music genres with their iTunes genre IDs."""
    return [Genre(name=name.title(), genre_id=gid) for name, gid in GENRES.items()]


@mcp.tool()
async def get_top_songs(genre: str, limit: int = 10, ctx: Context = None) -> list[Song] | str:
    """Get the current top songs chart for an Indian music genre.

    Args:
        genre: Genre name (e.g. "Bollywood", "Telugu", "Tamil", "Punjabi", "Marathi")
        limit: Number of songs to return (1-100, default 10)
    """
    genre_id = GENRES.get(genre.lower().strip())
    if genre_id is None:
        available = ", ".join(g.title() for g in GENRES)
        return f"Unknown genre '{genre}'. Available genres: {available}"

    limit = max(1, min(100, limit))
    client = ctx.request_context.lifespan_context["http_client"]

    try:
        return await fetch_top_songs(client, genre_id, limit)
    except (httpx.HTTPStatusError, httpx.RequestError) as e:
        return f"Failed to fetch top songs for {genre}: {e}"


@mcp.tool()
async def get_top_albums(genre: str, limit: int = 10, ctx: Context = None) -> list[Album] | str:
    """Get the current top albums chart for an Indian music genre.

    Args:
        genre: Genre name (e.g. "Bollywood", "Telugu", "Tamil", "Punjabi", "Marathi")
        limit: Number of albums to return (1-100, default 10)
    """
    genre_id = GENRES.get(genre.lower().strip())
    if genre_id is None:
        available = ", ".join(g.title() for g in GENRES)
        return f"Unknown genre '{genre}'. Available genres: {available}"

    limit = max(1, min(100, limit))
    client = ctx.request_context.lifespan_context["http_client"]

    try:
        return await fetch_top_albums(client, genre_id, limit)
    except (httpx.HTTPStatusError, httpx.RequestError) as e:
        return f"Failed to fetch top albums for {genre}: {e}"


@mcp.tool()
async def get_top_songs_all_genres(ctx: Context = None) -> dict[str, list[Song] | str]:
    """Get top 5 songs from every supported Indian music genre in one call.
    Provides a cross-language snapshot of what's trending across all Indian languages.
    """
    client = ctx.request_context.lifespan_context["http_client"]
    results: dict[str, list[Song] | str] = {}

    for genre_name, genre_id in GENRES.items():
        try:
            songs = await fetch_top_songs(client, genre_id, 5)
            results[genre_name.title()] = songs
        except (httpx.HTTPStatusError, httpx.RequestError) as e:
            results[genre_name.title()] = f"Error: {e}"

    return results


if __name__ == "__main__":
    mcp.run(transport="streamable-http")
