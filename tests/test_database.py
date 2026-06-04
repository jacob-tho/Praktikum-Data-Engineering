import pytest
from unittest.mock import MagicMock, patch
from utils.db_helpers import trackDB, albumDB, artistDB, factDB
from Loading.data_warehouse import Warehouse
from datetime import date


@pytest.fixture
def mock_db():
    # Mock-Connection
    mock_con = MagicMock()
    return trackDB(mock_con)

@pytest.fixture
def fact_db():
    #DB-Connection for factDB
    return factDB(MagicMock())

def test_check_existing_id(mock_db):
    # Return True if entry is already in DB
    mock_cursor = mock_db.con.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = (1,)
    assert mock_db.check("existing_id") is True

def test_check_non_existing_id(mock_db):
    # Return False if entry not in DB
    mock_cursor = mock_db.con.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = (0,)
    assert mock_db.check("non_existing_id") is False

def test_insert_track(mock_db):
    # If not in DB, load into it
    mock_cursor = mock_db.con.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = (0,)
    mock_db.insert("1", "Song Title", 200, "Artist", "Album", "English", "Pop")
    mock_db.con.commit.assert_called_once()

def test_get_track(mock_db):
    # if in DB, .get() should return a value
    mock_cursor = mock_db.con.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = ("track_id",)
    result = mock_db.get("Song Title", "Artist", "Album")
    assert result == "track_id"

def test_get_non_existing_track(mock_db):
    # if not in DB, .get() returns None
    mock_cursor = mock_db.con.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = None
    result = mock_db.get("Unknown Song", "Unknown Artist", "Unknown Album")
    assert result is None

def test_bulk_insert(mock_db):
    mock_db.check = MagicMock(return_value=False)
    mock_cursor = mock_db.con.cursor.return_value.__enter__.return_value
    # Simulate 10.000 entries
    num_inserts = 10000
    for i in range(num_inserts):
        mock_db.insert(str(i), f"Song {i}", 200 + i, f"Artist {i}", f"Album {i}", "English", "Pop")
    assert mock_db.con.commit.call_count == num_inserts

    mock_cursor.fetchall.return_value = [
        (str(i), f"Song {i}", 200 + i, f"Artist {i}", f"Album {i}", "English", "Pop") for i in range(num_inserts)
    ]

    with mock_db.con.cursor() as cursor:
        cursor.execute("SELECT * FROM SONG")
        rows = cursor.fetchall()

    assert len(rows) == num_inserts

### data_warehouse.py Test-Section

@pytest.fixture
def mock_warehouse():
    with patch('Loading.data_warehouse.DataBaseConnection') as MockConnection:
        mock_con = MockConnection.return_value
        mock_artist_db = artistDB(mock_con)
        mock_album_db = albumDB(mock_con)
        mock_track_db = trackDB(mock_con)
        warehouse = Warehouse()
        warehouse.artistDB = mock_artist_db
        warehouse.albumDB = mock_album_db
        warehouse.trackDB = mock_track_db
        return warehouse

# Correctnes
def test_add_artist_success(mock_warehouse):
    mock_warehouse.artistDB.insert = MagicMock(return_value=True)
    artist = {'mbid': '123', 'name': 'Test Artist', 'country': 'Germany', 'band': False}
    result = mock_warehouse.addArtist(artist)
    assert result == '123'


def test_add_album_success(mock_warehouse):
    mock_warehouse.albumDB.insert = MagicMock(return_value=True)
    album = {'mbid': '456', 'name': 'Test Album', 'label': 'Test Label', 'year': 2021}
    result = mock_warehouse.addAlbum(album)
    assert result == '456'


def test_add_track_success(mock_warehouse):
    mock_warehouse.albumDB.get = MagicMock(return_value=None)
    mock_warehouse.artistDB.get = MagicMock(return_value=None)
    mock_warehouse.albumDB.insert = MagicMock(return_value='456')
    mock_warehouse.artistDB.insert = MagicMock(return_value='123')
    mock_warehouse.trackDB.insert = MagicMock()

    track = {
        'id': '789', 'track_title': 'Test Track', 'length': '180',
        'artist': '123', 'album': '456', 'language': 'English', 'genre': 'Pop'
    }
    artist = {'mbid': '123', 'name': 'Test Artist', 'country': 'Germany', 'band': False}
    album = {'mbid': '456', 'name': 'Test Album', 'label': 'Test Label', 'year': 2021}

    mock_warehouse.addTrack(track, artist, album)
    mock_warehouse.trackDB.insert.assert_called_once_with(*track.values())


#Integrity
def test_add_artist_duplicate(mock_warehouse):
    # Duplicate-Handling
    mock_warehouse.artistDB.insert = MagicMock(return_value=False)
    artist = {'mbid': '123', 'name': 'Test Artist', 'country': 'Germany', 'band': False}
    result = mock_warehouse.addArtist(artist)
    assert result is None


def test_add_album_invalid_year(mock_warehouse):
    mock_warehouse.albumDB.insert = MagicMock(side_effect=ValueError("Invalid year"))
    album = {'mbid': '456', 'name': 'Test Album', 'label': 'Test Label', 'year': 1800}
    with pytest.raises(ValueError, match="Invalid year"):
        mock_warehouse.addAlbum(album)

# Robustness
def test_add_track_missing_artist_or_album(mock_warehouse):
    # Try Inserting track, even when album and / or artist value is missing
    mock_warehouse.albumDB.get = MagicMock(return_value=None)
    mock_warehouse.artistDB.get = MagicMock(return_value=None)
    mock_warehouse.albumDB.insert = MagicMock(return_value=None)  # Album konnte nicht hinzugefügt werden
    mock_warehouse.artistDB.insert = MagicMock(return_value=None)  # Artist konnte nicht hinzugefügt werden

    track = {
        'id': '789', 'track_title': 'Test Track', 'length': '180',
        'artist': '123', 'album': '456', 'language': 'English', 'genre': 'Pop'
    }
    artist = {'mbid': '123', 'name': 'Test Artist', 'country': 'Germany', 'band': False}
    album = {'mbid': '456', 'name': 'Test Album', 'label': 'Test Label', 'year': 2021}

    with pytest.raises(Exception):
        mock_warehouse.trackDB.con.connect().cursor().__enter__().fetchone.return_value = [0]
        mock_warehouse.addTrack(track, artist, album)

        assert mock_warehouse.albumDB.get('456') != None
        assert mock_warehouse.artistDB.get('123') != None


# Scaling

def test_bulk_add_tracks(mock_warehouse):
    mock_warehouse.albumDB.get = MagicMock(return_value=None)
    mock_warehouse.artistDB.get = MagicMock(return_value=None)
    mock_warehouse.albumDB.insert = MagicMock(return_value='456')
    mock_warehouse.artistDB.insert = MagicMock(return_value='123')
    mock_warehouse.trackDB.insert = MagicMock()
    #Simulate 10.000 entries
    num_tracks = 10000
    tracks = [
        {
            'id': str(i), 'track_title': f'Track {i}', 'length': str(180 + i),
            'artist': '123', 'album': '456', 'language': 'English', 'genre': 'Pop'
        }
        for i in range(num_tracks)
    ]
    artist = {'mbid': '123', 'name': 'Test Artist', 'country': 'Germany', 'band': False}
    album = {'mbid': '456', 'name': 'Test Album', 'label': 'Test Label', 'year': 2021}

    for track in tracks:
        mock_warehouse.addTrack(track, artist, album)

    assert mock_warehouse.trackDB.insert.call_count == num_tracks
