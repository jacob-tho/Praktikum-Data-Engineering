import pandas as pd
from Extraction import musicbrainz as mb
from Loading.data_warehouse import Warehouse
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
from utils.duplicates import compute_similarity
import pdb
import re
import time

import logging
log = logging.getLogger(__name__)

THRESHHOLD = .95

#from concurrent.futures import ThreadPoolExecutor

def get_meta(df:pd.DataFrame,wh:Warehouse) -> pd.DataFrame: #todo: move into transofrmation/whatever moudle/file
    '''
    Fills up DB and returns DataFrame with standardized IDs for artist, album, track

    Returns:
    pd.DataFrame: DataFrame with standardized IDs for artist, album, track
    Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]: Tuple of DataFrames with artist, album, track information in DB schema format
    '''
    import numpy as np
    logging.info(f"Getting metadata for tracks")

    artistDF = wh.artistDB.get_df(wh.engine).rename(columns = {'id':'mbid', 'name':'artist_name'})
    albumDF = wh.albumDB.get_df(wh.engine).rename(columns = {'id':'mbid', 'name':'album_name'})
    trackDF = wh.trackDB.get_df(wh.engine).rename(columns = {'id':'mbid'})

    #artistDF.to_csv('artist.csv',index= False)
    #albumDF.to_csv('album.csv',index= False)
    #trackDF.to_csv('tracks.csv',index= False)
    logging.info("DBS Inputs loaded")

    hits = {'artist':0, 'album':0, 'track':0, 'total': 0}

    mb.user_agent


    def getTrack(x) -> pd.DataFrame:
        title = x['name'].iloc[0]
        artist = x['artist'].iloc[0]
        album = x['album'].iloc[0]

        logging.debug(f"Looking up track {title} by {artist}")
        _trackDF = trackDF.loc[trackDF['artist'] == artist]
        if _trackDF.empty:
            # logging.error(f"Looking up track '{title}' by '{artist}'")
            logging.warning(f"No tracks found for artist '{artist}'")
            _track = pd.DataFrame()
        else:
            _track = _trackDF.loc[_trackDF['title'].apply(lambda x: compute_similarity(x, title)) > .95]
        if _track.empty:
            logging.info(f"Track '{title}' not found in DB. Looking up using MusicBrainz")
            _artist = artistDF.loc[artistDF['mbid'] == artist].iloc[0].get('artist_name')
            track = mb.getTrackMeta(title, _artist, album)
            if track is None or compute_similarity(track['title'],title) < .8:
                logging.warning(f"'{title}' by '{_artist}'({artist}) not found in MusicBrainz")
                if track is not None: logging.debug(track)
                track = {}
            else:
                wh._addTrack(track['mbid'], track['title'], track['length'], artist, album, track['language'], track['genre'])
                trackDF.loc[len(trackDF)] = [track['mbid'], track['title'], track['length'], artist, album, track['language'], track['genre']]
        else:
            hits['track'] += 1
            track = _track.iloc[0]
        x['name'] = track.get('mbid',np.nan)
        return x

    def getAlbum(x):
        album = x['album'].iloc[0]
        if len(album) == 0:
            x['album'] = np.nan
            return x
        _album = albumDF.loc[albumDF['album_name'].apply(lambda x: compute_similarity(str(x), str(album))) > .5]

        if _album.empty:
            logging.info(f"Album '{album}' not found in DB. Looking up using MusicBrainz")
            a = album
            album = mb.getAlbumMeta(album)
            if album is None or compute_similarity(album['album_name'],str(a)) < .5:
                logging.warning(f"'{a}' not found in MusicBrainz")
                if album is not None: logging.debug(album)
                album = {}
            else:
                wh.addAlbum(album)
                albumDF.loc[len(albumDF)] = [album['mbid'], album['album_name'], album['label'], album['year']]

        else:
            hits['album'] += 1
            album = _album.iloc[0]
        x['album'] = album.get('mbid',np.nan)
        return x.groupby(['name']).apply(getTrack).reset_index(drop=True)

    def getArtist(x):
        artist = x['artist'].iloc[0]
        _artist = artistDF.loc[artistDF['artist_name'].apply(lambda x: compute_similarity(re.sub(r'\W+', ' ', str(x)), re.sub(r'\W+', ' ', str(artist))) > .95)]

        if _artist.empty:
            logging.info(f"Artist '{artist}' not found in DB. Looking up using MusicBrainz")
            a = artist
            artist = mb.getArtistMeta(artist,debug=False)

            if artist is None or compute_similarity(artist['artist_name'],str(a)) < .80:
                logging.warning(f"'{a}' not found in MusicBrainz")
                if artist is not None: logging.debug(artist)
                x['artist'] = np.nan
                return x
            else:
                wh.addArtist(artist)
                artistDF.loc[len(artistDF)] = [artist['mbid'], artist['artist_name'], artist['country'], artist['band']]

        else:
            hits['artist'] += 1
            artist = _artist.iloc[0]

        x['artist'] = artist.get('mbid',np.nan)
        return x.groupby(['album']).apply(getAlbum).reset_index(drop=True)

    hits['total'] = len(df)
    rdf = df.copy()
    #df[['artist', 'name', 'album', 'date']].copy()

    rdf = rdf.groupby(['artist']).apply(getArtist).reset_index(drop=True)
    #print(rdf.head())
    rdf = rdf.dropna()

    return rdf, (artistDF, albumDF, trackDF)



def clean(df: pd.DataFrame) -> pd.DataFrame:
    df.dropna(inplace=True)
    df['date'] = pd.to_datetime(df['date'].apply(lambda x: int(x['uts'])), unit='s')
    df['artist'] = df['artist'].apply(lambda x: x['#text'])
    df['album'] = df['album'].apply(lambda x: x['#text'])
    return df
