import musicbrainzngs as mb
import logging
from dotenv import load_dotenv
import os

log = logging.getLogger(__name__)
#TODO add Docstrings
user_agent = mb.set_useragent("thorwaja", "1.0", os.getenv("USER_AGENT"))
user_agent

def getMBID(track_name = None, artist_name = None, album_name = None) -> str: #kwargs verwenden?
    '''
    '''
    if track_name and artist_name:
        song_result = mb.search_recordings(recording=track_name, artist=artist_name, limit=5)
        if song_result['recording-list']:
            return song_result['recording-list'][0]['id']
    if artist_name:
        artist_result = mb.search_artists(artist= artist_name, limit=1)
        if artist_result['artist-list']:
            return artist_result['artist-list'][0]['id']
    if album_name and artist_name:
        album_results = mb.search_releases(release=album_name, artist=artist_name, limit=1)
        if album_results["release-list"]:
           return album_results["release-list"][0]["id"]

def searchArtist(artist:str):
    '''
    search musicbrainz for artist using an artist_name and return mbid if any is found
    '''
    r = mb.search_artists(query=f"{artist}", limit=3)
    if len(r['artist-list']) != 0:
        return r['artist-list'][0]['id']
    else:
        return None

def getArtistMeta(artist:str,debug=False) -> dict:
    if debug: print(f'searching for artist string: {artist}')
    r = mb.search_artists(query=f"{artist}", limit=3)['artist-list']
    if r is not None and len(r) > 0:
        r = r[0]
        if debug: print('results:')
        if debug: print(r)
    else:
        return None

    return {
            'mbid': r['id'],
            'artist_name':r['name'].replace("\u2010","-"),
            'country': r.get('country','NaN'),
            'band': r.get('type','alone') == 'Group'
            }

def getAlbumMeta(album:str,debug = False) -> dict:
    if not album:
        return None
    if debug: print(f'searching for album: {album}')
    r = mb.search_releases(query=f"{album}", limit=3)['release-list']
    if r is not None and len(r) > 0:
        r = r[0]
        if debug: print('results:')
        if debug: print(r)
    else:
        return None
    return {
        'mbid': r['id'],
        'album_name': r['title'],
        'label': r.get('label-info-list',[{}])[0].get('label',{}).get('name','NaN'),
        'year': r.get('date','2020-01').split('-')[0] #TODO sometimes it returns year NULL
    }

def getTrackMeta(title:str,artist:str,album:str,debug = False) -> dict:
    try:
        r = mb.search_recordings(query=f"\"{title}\" and artist:{artist}")['recording-list']
        r_ = mb.search_works(query=f"{title} and artist:{artist}", limit=3)['work-list']
        if debug: print(f'searching for track combination: {title}, album:{album}, artist: {artist}')
        log.debug(f'searching for track combination: {title}, album:{album}, artist: {artist}')
        if r is not None and len(r) > 0:
            for i in range(len(r)):
                if r[i].get('length',0) == 0:
                    continue
                else:
                    r = r[i]
                    break
            if debug: print('results:')
            if debug: print(r)
            log.debug(f'results: {r}')
        else:
            return None
    except Exception as e:
        log.error(f"{e}", exc_info=True)

    if r_ is not None and len(r_) > 0:
        r_ = r_[0]
        if debug: print('results:')
        if debug: print(r_)
        log.debug(f'results: {r_}')
    else:
        return None

    return {
        'mbid': r['id'],
        'title': r['title'],
        'length': r.get('length',0),
        'artist': r['artist-credit'][0]['name'],
        'album': album,
        'language': r_.get('language','NaN'),
        'genre': 'foobar' #TODO
    }

def main():
    import json
    artist = "System of a Down"
    print("searching:")
    print(f"mbid of {artist}:\n{searchArtist(artist)}")

    print("get Meta")
    print(f"artist meta: \n{json.dumps(getArtistMeta('Miki Matsubara',debug=True),indent=4)}")

    # print("get Album Meta")
    # print(f"album meta: \n{json.dumps(getAlbumMeta('Mezmerize',artist),indent=4)}")

    # {'artist_name': 'System of a Down', 'country': 'US', 'band': True}
    # {'title': 'Fuck the System', 'length': '132733', 'artist': 'System of a Down', 'album': 'Steal This Album!', 'language': 'eng', 'genre': 'foobar'}

if __name__ == "__main__":
    main()
