import pytest
from unittest.mock import MagicMock, patch
from utils.duplicates import create_simple_key, blocking, track_to_string, is_similar, find_duplicates_with_blocking
import pandas as pd
'''
Kleine und Große Sets, Güte feststellen; Handling? (Löschen oder angleichen etc)
Vorbereitung (Datensatz initialisieren), Durchführung (Vom Test), Überprüfung (Assertion)
Wichtig: Tests werden noch kondensiert, das sind aktuell eigentlich schon zu viele
'''
#TODO:track_to_string, is_similar, find_duplicates_with_blocking, was noch alles hinzugefügt wurde

def test_key_creation():
    # Test 1: Normale Eingabe
    result = create_simple_key("ArtistName", "TrackName", "AlbumName")
    assert result == "art_trackname_alb"

    # Test 2: Leere Strings
    result = create_simple_key("", "", "")
    assert result == "__"

    # Test 3: Nur einer der Parameter ist leer
    result = create_simple_key("ArtistName", "", "AlbumName")
    assert result == "art__alb"

    # Test 4: Ähnliche Strings (gleiche ersten 3 Buchstaben)
    result = create_simple_key("Artistic", "TrackName", "AlbumName")
    assert result == "art_trackname_alb"

    # Test 5: Alle Parameter sind gleich
    result = create_simple_key("track", "track", "track")
    assert result == "tra_track_tra"

    # Test 6: Sehr kurze Eingaben (nur ein oder zwei Buchstaben)
    result = create_simple_key("A", "T", "A")
    assert result == "a_t_a"

    # Test 7: Weirde characters
    result = create_simple_key("Artișt", "Träçk", "Álbum")
    assert result == "art_träçk_álb"

    # Test 8: Eingabe mit Leerzeichen
    result = create_simple_key("  Artist  ", "  Track  ", "  Album  ")
    assert result == "  a_  track  _  a"

    # Test 9: Eingabe mit \t
    result = create_simple_key("\tArtist\t", "\tTrack", "\tAlbum\t")
    assert result == "\tar_\ttrack_\tal"

    # Test 10: Non-printable characters (e.g., BEL)
    result = create_simple_key("Artist", "Track\x07Name", "Album")
    assert result == "art_track\x07name_alb"

@pytest.fixture
def sample_tracks():
    # Beispielhafte Daten für die Tests
    data = {
        'Artist Name': ['Artist1', 'Artist1', 'Artist2', 'Artist3', 'Test', 'Empty'],
        'Track Name': ['Track1', 'Track2', 'Track1', 'Track6', 'Test', ''],
        'Album Name': ['Album1', 'Album1', 'Album2', 'Album3', 'Test', 'String']
    }
    return pd.DataFrame(data)

def test_blocking(sample_tracks):

    #Überprüfe, ob die Blöcke richtig erstellt werden
    blocks = blocking(sample_tracks)

    #Überprüfe, dass die Anzahl der Schlüssel im defaultdict korrekt ist
    assert len(blocks) == 5

    #Überprüfe, ob ein bestimmter Block korrekt gebildet wurde
    key = create_simple_key('Artist1', 'Track2', 'Album1')
    assert len(blocks[key]) == 1  # Nur 1 Track für diese Kombination

    #Überprüfe, ob ein Block mehrere Tracks enthalten kann
    key = create_simple_key('Artist1', 'Track1', 'Album1')
    assert len(blocks[key]) == 2

    key = create_simple_key('Artist2', 'Track1', 'Album2')
    assert len(blocks[key]) == 2

    #Überprüfe, dass Tracks mit der gleichen Kombination korrekt gruppiert werden
    key = create_simple_key('Artist1', 'Track1', 'Album1')
    assert blocks[key][0]['Track Name'] == 'Track1'
    assert blocks[key][0]['Artist Name'] == 'Artist1'
    assert blocks[key][0]['Album Name'] == 'Album1'


    #Überprüfe, dass leere DataFrames korrekt verarbeitet werden
    empty_tracks = pd.DataFrame(columns=['Album Name', 'Track Name', 'Artist Name'])
    blocks_empty = blocking(empty_tracks)
    assert len(blocks_empty) == 0  # Sollte keine Blöcke geben


def test_similarity(sample_tracks):
    blocks = blocking(sample_tracks)
    threshold = 0.8
    key1 = create_simple_key('Artist1', 'Track1', 'Album1')
    key2 = create_simple_key('Artist1', 'Track1', 'Album1')

    # Die beiden Schlüssel sollten als identisch gelten (100% Ähnlichkeit)
    track1 = blocks[key1][0]
    track2 = blocks[key2][0]
    assert is_similar(track1['Album Name'], track2['Album Name'], threshold)
    assert is_similar(track1['Track Name'], track2['Track Name'], threshold)
    assert is_similar(track1['Artist Name'], track2['Artist Name'], threshold)

    #Unterschiedliche Tracks im selben Album, aber gleiche Künstler
    key3 = create_simple_key('Artist1', 'Track2', 'Album1')
    track3 = blocks[key3][0]
    assert is_similar(track1['Track Name'], track3['Track Name'], threshold)  # Track1 und Track2 sollten nicht zu 100% ähnlich sein

    #Unterschiedliche Künstler
    key4 = create_simple_key('Test', 'Test', 'Test')
    track4 = blocks[key4][0]
    assert not is_similar(track1['Artist Name'], track4['Artist Name'], threshold)  # Verschiedene Künstler sollten nicht ähnlich sein

    #Testen von leeren Werten
    #pytest.set_trace()
    key5 = create_simple_key('Empty', '', 'String')
    track5 = blocks[key5][0]
    assert is_similar(track5['Track Name'], '', threshold) == False


def test_find_duplicates():
    pass
