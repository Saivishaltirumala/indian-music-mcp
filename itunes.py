import httpx

from models import Song, Album


ITUNES_RSS_BASE = "https://itunes.apple.com/in/rss"


async def fetch_top_songs(client: httpx.AsyncClient, genre_id: int, limit: int) -> list[Song]:
    url = f"{ITUNES_RSS_BASE}/topsongs/genre={genre_id}/limit={limit}/json"
    response = await client.get(url, timeout=15.0)
    response.raise_for_status()
    data = response.json()

    entries = data.get("feed", {}).get("entry", [])
    if not entries:
        return []

    songs = []
    for rank, entry in enumerate(entries, start=1):
        songs.append(Song(
            rank=rank,
            name=entry["im:name"]["label"],
            artist=entry["im:artist"]["label"],
            album=entry.get("im:collection", {}).get("im:name", {}).get("label", "Unknown"),
            release_date=entry.get("im:releaseDate", {}).get("attributes", {}).get("label", "Unknown"),
            artwork_url=entry["im:image"][-1]["label"] if entry.get("im:image") else "",
            itunes_url=entry["id"]["label"],
            price=entry.get("im:price", {}).get("label"),
        ))
    return songs


async def fetch_top_albums(client: httpx.AsyncClient, genre_id: int, limit: int) -> list[Album]:
    url = f"{ITUNES_RSS_BASE}/topalbums/genre={genre_id}/limit={limit}/json"
    response = await client.get(url, timeout=15.0)
    response.raise_for_status()
    data = response.json()

    entries = data.get("feed", {}).get("entry", [])
    if not entries:
        return []

    albums = []
    for rank, entry in enumerate(entries, start=1):
        track_count_str = entry.get("im:itemCount", {}).get("label", "0")
        albums.append(Album(
            rank=rank,
            name=entry["im:name"]["label"],
            artist=entry["im:artist"]["label"],
            track_count=int(track_count_str),
            release_date=entry.get("im:releaseDate", {}).get("attributes", {}).get("label", "Unknown"),
            artwork_url=entry["im:image"][-1]["label"] if entry.get("im:image") else "",
            itunes_url=entry["id"]["label"],
            price=entry.get("im:price", {}).get("label"),
        ))
    return albums
