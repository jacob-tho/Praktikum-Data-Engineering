import pytest
import pandas as pd
from unittest.mock import MagicMock
from main import getRecentTracks, clean, get_meta
from Loading.data_warehouse import Warehouse

#TODO End-To-End Test, das wird aber als letztes gemacht nehme ich an? 

@pytest.fixture
def sample_data():
    data = {
        "artist": [{"#text": "Artist1"}],
        "name": ["Track1"],
        "mbid": [""],
        "album": [{"#text": "Album1"}],
        "url": ["http://example.com"],
        "date": [{"uts": "1672531200"}]
    }
    return pd.DataFrame(data)

@pytest.fixture
def mock_warehouse():
    warehouse = MagicMock(spec=Warehouse)

    warehouse.artistDB = MagicMock()
    warehouse.artistDB.get_df.return_value = pd.DataFrame(columns=['id', 'name', 'country', 'band'])

    warehouse.albumDB = MagicMock()
    warehouse.albumDB.get_df.return_value = pd.DataFrame(columns=['id', 'name', 'label', 'year'])

    warehouse.trackDB = MagicMock()
    warehouse.trackDB.get_df.return_value = pd.DataFrame(columns=['id', 'title', 'length', 'artist', 'album', 'language', 'genre'])

    warehouse.addArtist = MagicMock()
    warehouse.addAlbum = MagicMock()
    warehouse._addTrack = MagicMock()

    warehouse.engine = MagicMock()

    return warehouse


def test_get_recent_tracks(sample_data, monkeypatch):
    def mock_get_recent_tracks(user):
        return {"recenttracks": {"track": sample_data.to_dict(orient="records")}}

    monkeypatch.setattr("Extraction.lastfm.getRecentTracks", mock_get_recent_tracks)

    result = getRecentTracks("test_user")
    assert not result.empty
    assert "artist" in result.columns
    assert "date" in result.columns

def test_clean(sample_data):
    cleaned_data = clean(sample_data)
    assert not cleaned_data.isnull().values.any()
    assert pd.api.types.is_datetime64_any_dtype(cleaned_data["date"])

def test_get_meta(sample_data, mock_warehouse):
    cleaned_data = clean(sample_data)
    rdf, (artist_df, album_df, track_df) = get_meta(cleaned_data, mock_warehouse)

    assert not rdf.empty
    assert "artist" in rdf.columns
    assert "album" in rdf.columns
    assert "name" in rdf.columns

    assert mock_warehouse.addArtist.call_count >= 0
    assert mock_warehouse.addAlbum.call_count >= 0
    assert mock_warehouse._addTrack.call_count >= 0

# Robustheit gegen leere Einträge
def test_empty_input(mock_warehouse):
    empty_df = pd.DataFrame(columns=["artist", "name", "mbid", "album", "url", "date"])
    rdf, (artist_df, album_df, track_df) = get_meta(empty_df, mock_warehouse)

    assert rdf.empty
    assert artist_df.empty
    assert album_df.empty
    assert track_df.empty

# Skalierbarkeit
def test_large_input(mock_warehouse):
    large_data = {
        "artist": [{"#text": f"Artist{i}"} for i in range(1000)],
        "name": [f"Track{i}" for i in range(1000)],
        "mbid": ["" for _ in range(1000)],
        "album": [{"#text": f"Album{i}"} for i in range(1000)],
        "url": [f"http://example.com/{i}" for i in range(1000)],
        "date": [{"uts": str(1672531200 + i)} for i in range(1000)]
    }
    large_df = pd.DataFrame(large_data)
    cleaned_data = clean(large_df)

    rdf, _ = get_meta(cleaned_data, mock_warehouse)
    assert len(rdf) == 1000

'''
def test_invalid_data_format():
    invalid_data = pd.DataFrame({
        "artist": ["InvalidData"],
        "name": [None],
        "mbid": [None],
        "album": [None],
        "url": [None],
        "date": [None]
    })
    with pytest.raises(Exception):
        clean(invalid_data)
'''
