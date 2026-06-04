import pytest
from unittest.mock import MagicMock, patch
from Extraction.musicbrainz import searchArtist, getArtistMeta, getTrackMeta, getAlbumMeta, main, getMBID

'''
Korrektheit der Daten, fehlerhafte Daten -> Robustheit, Scaling,
'''
#TODO: getMBID, searchArtist, getArtistMeta, getAlbumMeta, getTrackMeta, main

@patch("Extraction.musicbrainz.mb.search_recordings")
def test_getMBID_track_and_artist(mock_search):
    mock_search.return_value = {
        "recording-list": [{"id": "1234"}]
    }
    result = getMBID(track_name="Chop Suey", artist_name="System of a Down")
    assert result == "1234"

@patch("Extraction.musicbrainz.mb.search_artists")
def test_searchArtist_valid(mock_search):
    mock_search.return_value = {
        "artist-list": [{"id": "abcd"}]
    }
    assert searchArtist("Muse") == "abcd"

@patch("Extraction.musicbrainz.mb.search_artists")
def test_searchArtist_invalid(mock_search):
    mock_search.return_value = {
        "artist-list": []
    }
    assert searchArtist("SomeWeirdUnknownArtistXYZ") is None

@patch("Extraction.musicbrainz.mb.search_artists")
def test_getArtistMeta_valid(mock_search):
    mock_search.return_value = {
        "artist-list": [{
            "id": "abcd",
            "name": "Muse",
            "country": "GB",
            "type": "Group"
        }]
    }
    meta = getArtistMeta("Muse")
    assert meta == {
        "mbid": "abcd",
        "artist_name": "Muse",
        "country": "GB",
        "band": True
    }

mock_track_response = {'recording-list': [{'id': '91011', 'title': 'Test Track', 'length': 300000, 'artist-credit': [{'name': 'Test Artist'}]}]}
mock_work_response = {'work-list': [{'language': 'eng'}]}

@patch('Extraction.musicbrainz.mb.search_recordings', return_value=mock_track_response)
@patch('Extraction.musicbrainz.mb.search_works', return_value=mock_work_response)
def test_get_track_meta(mock_search_recordings, mock_search_works):
    result = getTrackMeta('Test Track', 'Test Artist', 'Test Album')
    assert result == {
        'mbid': '91011',
        'title': 'Test Track',
        'length': 300000,
        'artist': 'Test Artist',
        'album': 'Test Album',
        'language': 'eng',
        'genre': 'foobar'
    }

# Edge Cases
@patch('Extraction.musicbrainz.mb.search_artists', return_value={'artist-list': []})
def test_search_artist_invalid(mock_search):
    assert searchArtist('') is None

@patch('Extraction.musicbrainz.mb.search_releases', return_value={'release-list': []})
def test_get_album_meta_invalid(mock_search):
    assert getAlbumMeta(None) is None

@patch('Extraction.musicbrainz.mb.search_recordings', return_value={'recording-list': []})
@patch('Extraction.musicbrainz.mb.search_works', return_value={'work-list': []})
def test_get_track_meta_invalid(mock_search_recordings, mock_search_works):
    assert getTrackMeta('', '', '') is None


@pytest.mark.integration
def test_integration_real_musicbrainz():
    import time
    artist = "Daft Punk"
    album = "Discovery"
    track = "Harder, Better, Faster, Stronger"

    start = time.time()
    artist_mbid = searchArtist(artist)
    assert artist_mbid is not None

    artist_meta = getArtistMeta(artist)
    assert artist_meta is not None
    assert "artist_name" in artist_meta

    album_meta = getAlbumMeta(album)
    assert album_meta is not None
    assert "album_name" in album_meta

    track_meta = getTrackMeta(track, artist, album)
    assert track_meta is not None
    assert track_meta["title"].lower().startswith("harder")
    end = time.time()
    print("\n")
    print(f"Integration Test with real API-Calls was {end-start} seconds long")
    print("\n")
