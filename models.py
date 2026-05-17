from pydantic import BaseModel


GENRES: dict[str, int] = {
    "bollywood": 1263,
    "tamil": 1264,
    "telugu": 1265,
    "punjabi": 100045,
    "punjabi pop": 100033,
    "marathi": 100037,
    "indian pop": 1185,
    "devotional & spiritual": 1267,
    "indian classical": 1269,
    "carnatic classical": 100047,
    "hindustani classical": 100048,
    "sufi & ghazals": 1268,
}


class Genre(BaseModel):
    name: str
    genre_id: int


class Song(BaseModel):
    rank: int
    name: str
    artist: str
    album: str
    release_date: str
    artwork_url: str
    itunes_url: str
    price: str | None = None


class Album(BaseModel):
    rank: int
    name: str
    artist: str
    track_count: int
    release_date: str
    artwork_url: str
    itunes_url: str
    price: str | None = None
