from utils.oracleDB_connector import DataBaseConnection
import pandas as pd
import logging

log = logging.getLogger(__name__)

class trackDB:
    '''
    CREATE TABLE Song(
    ID VARCHAR(150), -- AUTO_INCREMENT,
    TITLE VARCHAR(255),
    "LENGTH" Int CHECK ("Length" > 0),
    ARTIST VARCHAR(150),
    ALBUM VARCHAR(150),
    "LANGUAGE" VARCHAR(100),
    GENRE VARCHAR(100),
    PRIMARY KEY (ID),
    FOREIGN KEY(Album) REFERENCES Album(ID),
    FOREIGN KEY(Artist) REFERENCES Artist(ID)
    );
    '''
    log = logging.getLogger("TrackDB")

    def __init__(self,db_con:DataBaseConnection):
        self.con = db_con.connect()

    def check(self,id:str) -> bool:
        q = """SELECT count(*) FROM SONG WHERE SONG.ID = :id"""
        # print(q)
        try:
            with self.con.cursor() as cursor:
                cursor.execute(q,{'id':id})
                return cursor.fetchone()[0] > 0
        except Exception as e:
            log.error(f"Error checking for track {id}")
            log.error(e)
            return False

    def get(self, track:str, artist:str, album:str):
        # rather join with artist and album db to have names instead of ID for lookup
        q = """
        SELECT ID
        FROM SONG
        WHERE SONG.TITLE = :track
        AND SONG.ARTIST = :artist
        AND SONG.ALBUM = :album
        """
        try:
            with self.con.cursor() as cursor:
                cursor.execute(q,{'track':track,'artist':artist,'album':album})
                r = cursor.fetchone()
                return r[0] if r is not None else None
        except Exception as e:
            log.error(f"Error getting track {track} by {artist} from album {album}")
            log.error(e)
            return None


    def insert(self,id:str, title:str, length:int, artist:str, album:str, language,genre):
        if not self.check(id):
            query = """
            INSERT INTO Song (ID, TITLE, LENGTH, ARTIST, ALBUM, LANGUAGE, GENRE) VALUES
            (:id, :title, :length, :artist, :album, :language, :genre)
            """
            try:
                with self.con.cursor() as cursor:
                    #log.info(f"Inserting track {title} with id {id} by {artist} into DB")
                    cursor.execute(query, {'id':id,'title':title,'length':length,'artist':artist,'album':album,'language':language,'genre':genre})
                    self.con.commit()
            except Exception as e:
                log.error(f"Error inserting track {title} with id {id} by {artist} into DB")
                log.error(e)
        else:
            log.error(f"Track {title} with id {id} by {artist} already exists in DB")
    def get_df(self, engine):
        query = "SELECT * FROM SONG"
        return pd.read_sql(query, engine)

class albumDB:
    '''
    CREATE TABLE Album(
    ID VARCHAR(150), -- auto_increment,
    "NAME" VARCHAR(255),
    "LABEL" VARCHAR(255),
    "YEAR" INT CHECK("YEAR" > 1920 AND "YEAR" < 2030),
    PRIMARY KEY(ID));
    '''
    log = logging.getLogger("AlbumDB")

    def __init__(self,db_con:DataBaseConnection):
        self.con = db_con.connect()

    def check(self, id:str) -> bool:
        q = """SELECT count(*) FROM ALBUM WHERE ALBUM.ID = :id"""
        # print(q)
        try:
            with self.con.cursor() as cursor:
                cursor.execute(q,{'id':id})
                return cursor.fetchone()[0] > 0
        except Exception as e:
            log.error(f"Error checking for album {id}")
            log.error(e)
            return False

    def get(self,album:str):
        q = "SELECT ID FROM ALBUM WHERE ALBUM.NAME = :album"
        try:
            with self.con.cursor() as cursor:
                cursor.execute(q,{'album':album})
                r = cursor.fetchone()
                return r[0] if r is not None else None
        except Exception as e:
            log.error(f"Error getting album {album}")
            log.error(e)
            return None


    def insert(self,id:str, name:str, label:str, year:int):
        if not self.check(id):
            q = """
            INSERT INTO ALBUM (ID, NAME, LABEL, YEAR)
            VALUES (:1, :2, :3, :4)
            """
            #log.info(f"Inserting album {name} with id {id} into DB")
            try:
                with self.con.cursor() as cursor:
                    cursor.execute(q, [id, name, label, year])
                    self.con.commit()
            except Exception as e:
                log.error(f"Error inserting album {name} with id {id} into DB")
                log.error(e)
        else:
            log.error(f"Album {name} with id {id} already exists in DB")

    def get_df(self,engine):
        query = "SELECT * FROM ALBUM"
        return pd.read_sql(query, engine)

class artistDB:
        # CREATE TABLE Artist(
        # ID VARCHAR(150), -- AUTO_INCREMENT,
        # "NAME" VARCHAR(255),
        # NATIONALITY VARCHAR(100),
        # BAND Bool,
        # PRIMARY KEY (ID));
    log = logging.getLogger("ArtistDB")

    def __init__(self,db_con:DataBaseConnection):
        self.con = db_con.connect()

    def check(self, mbid:str) -> bool:
        '''
        Check if Artist exists within ArtistDB.
        returns bool
        '''
        q = """
        SELECT count(*)
        FROM ARTIST
        WHERE ARTIST.ID = :id
        """
        try:
            with self.con.cursor() as cursor:
                cursor.execute(q,{'id':mbid})
                return cursor.fetchone()[0] > 0
        except Exception as e:
            log.error(f"Error checking for artist {mbid}")
            log.error(e)
            return False

    def get(self,artist:str):
        q = "SELECT ID FROM ARTIST WHERE ARTIST.NAME = :artist"
        try:
            with self.con.cursor() as cursor:
                cursor.execute(q,{'artist':artist})
                r = cursor.fetchone()
                return r[0] if r is not None else None
        except Exception as e:
            log.error(f"Error getting artist {artist}")
            log.error(e)
            return None

    def insert(self, id:str, name:str, nationality:str, band:bool) :

        if not self.check(id):
            q = """
            INSERT INTO ARTIST
            VALUES (:id, :name, :nationality, :band)
            """
            #log.info(f"Inserting artist {name} with id {id} into DB")
            try:
                with self.con.cursor() as cursor:
                    cursor.execute(q,{'id':id,'name':name,'nationality':nationality,'band':band})
                    self.con.commit()
            except Exception as e:
                log.error(f"Error inserting artist {name} with id {id} into DB")
                log.error(e)
        else:
            log.error(f"Artist {name} with id {id} already exists in DB")

    def get_df(self, engine):
        query = "SELECT * FROM ARTIST"
        return pd.read_sql(query, engine)

class factDB:
    # fact : [title, nListens, nUser]
    import datetime as dt
    log = logging.getLogger("FactDB")
    def __init__(self,db_con:DataBaseConnection):
        self.con = db_con.connect()


    def insert(self, track:str, day:dt.date, nListens:int, nUser:int):
        '''
        track: track mbid
        day: datime object
        nListens: int
        nUser: int
        '''
        q = """
        merge into FACTS
        USING (SELECT :track AS SONGID,
                    TO_DATE(:day, 'YYYY-MM-DD') AS DAY,
                    :nListen AS AMOUNT,
                    :nUser AS USERS
            FROM dual) new
        ON (FACTS.SONGID = new.SONGID and FACTS.DAY = new.DAY)
        when matched then update set
        USERS = new.USERS,
        AMOUNT = new.AMOUNT
        when not matched then insert
        values (new.SONGID,new.DAY, new.AMOUNT, new.USERS)
        """
        #log.info(f"Inserting fact for track {track} on {day}")
        try:
            with self.con.cursor() as cursor:
                    cursor.execute(q,{'track':track,'day':day,'nListen':nListens,'nUser':nUser})
                    self.con.commit()
        except Exception as e:
            log.error(f"Error inserting fact for track {track} on {day}")
            log.error(e)
