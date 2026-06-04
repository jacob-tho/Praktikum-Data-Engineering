from utils.db_helpers import artistDB, albumDB, trackDB, factDB
from utils.oracleDB_connector import DataBaseConnection
from sqlalchemy import create_engine
import pdb
from dotenv import load_dotenv
import os

import logging

USERNAME = os.getenv("USERNAME_DB")
PASSWORD = os.getenv("PW_DB")
HOST = os.getenv("HOST_DB")
PORT = 1521
SID = "Free"

log = logging.getLogger(__name__)

class Warehouse:

    def __init__(self):
        self.con = DataBaseConnection(USERNAME,PASSWORD,HOST,PORT,SID)
        self.albumDB = albumDB(self.con)
        self.artistDB = artistDB(self.con)
        self.trackDB = trackDB(self.con)
        self.factDB = factDB(self.con)
        self.engine = create_engine('oracle+oracledb://', creator=lambda: self.con.connect())

    def addArtist(self,artist:dict):
            if self.artistDB.insert(*artist.values()):
                return artist['mbid']
            return None # throw exception instead of return None


    def addAlbum(self,album:dict):
            if self.albumDB.insert(*album.values()):
                return album['mbid']
            return None

    def addTrack(self,track:dict, artist:dict, album:dict):
        '''
        Manages the process of adding Tracks to the Warehouse
        including managing insertion of new connected entries
        like albums and artist for every new track for example.

        params:
        track: dict containing [mbid,title, meta:dict]
        artist: dict [mbid,artist_name, country, band:bool]
        album: dict [mbid,album_name, label, year]
        '''
        album_id = self.albumDB.get(album['name']) # gets mbid if existent (primarykey (ID))
        # print(album_id)

        artist_id = self.artistDB.get(artist['name'])
        # print(artist_id)

        if album_id is None:
            album_id = self.addAlbum(album)

        if artist_id is None:
            artist_id = self.addArtist(artist)
        # exit()
        # print(track.values())
        log.debug(track.values())
        log.info(f"Adding Track: {track['track_title']} by {artist['name']} from {album['name']} to Warehouse")
        self.trackDB.insert(*track.values())

    def _addTrack(self,mbid:str, title:str, length:str, artist:str, album:str, language:str, genre:str):
        #pdb.set_trace()
        if not self.albumDB.check(album) or not self.artistDB.check(artist):
            return None
        log.info(f"Adding Track: {title} by {artist} from {album} to Warehouse")
        self.trackDB.insert(mbid, title.replace("'","''"), length, artist, album, language, genre)

    def updateFacts(self,track,day,nlisten,nlistener):
        log.info(f"Updating Facts for Track: {track} on {day}")
        self.factDB.insert(track,day,nlisten,nlistener)

def main():
    w = Warehouse()

    album = {
                'id':'123-123-123',
                'name':'test',
                'label':'test',
                'year':2020
             }
    artist = {
                'id':'321-321-321',
                'name':'test',
                'country':'test',
                'band':True
              }
    track = {
                'id':'213-213-213',
                'track_title':'test',
                'length':'69420',
                'artist':'321-321-321',
                'album':'123-123-123',
                'language':'test',
                'genre':'test'
             }

    w.addTrack(track, artist, album)

    pass

if __name__ == "__main__":
    main()
