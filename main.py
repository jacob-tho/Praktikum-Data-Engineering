import Extraction.lastfm as lastfm
from Extraction import musicbrainz as mb
import pandas as pd
from Loading.data_warehouse import Warehouse
from Transforms.clean import get_meta, clean
from utils.duplicates import duplicate
import sys
import signal
import logging
import time
import asyncio

## TODO:
'''
Line 181:
Duplikaterkennung einbauen
Bericht schreiben
Folien erstellen
'''

THRESHHOLD = .95
LOG_FILE = "main.log"
logging.basicConfig(
    level=logging.INFO,  # Change to DEBUG for more detailed logs
    format="%(asctime)s %(module)-15s\t\t[%(levelname)s]:\t%(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),  # Log to file
        logging.StreamHandler(sys.stdout)  # Log to console
    ]
)
logging.getLogger("musicbrainzngs").setLevel(logging.WARNING)


def getRecentTracks(user: str) -> pd.DataFrame:
    logging.info(f"Get recent tracks from {user}")
    try:
        r = lastfm.getRecentTracks(user)
        df = pd.DataFrame.from_dict(r['recenttracks']['track'])[['artist','name', 'mbid', 'album','url','date']]
        df['user'] = user
        return clean(df)
    except Exception as e:
        logging.error(f"Failed to fetch recent tracks for user {user}: {e}", exc_info=True)
        return pd.DataFrame()

def main(artist_name: str, wh_instance=None):
    global wh
    #exit()
    wh = wh_instance or Warehouse()
    RATE_LIMIT = 20
    signal.signal(signal.SIGINT, handle_interrupt) #Closing Connection after Keyboard Interrupt
    logging.info("Get recent tracks")
    start = time.time()
    targets = lastfm.get_targets(artist_name)#[:15]
    RecentTracks = clean(asyncio.run(lastfm.fetch_all_users(targets, RATE_LIMIT)))
    logging.info(f"Fetched {RecentTracks.shape[0]} Tuples before Duplicate Detection")
    filtered = duplicate(RecentTracks)
    filtered.rename(columns={'Artist Name': 'artist',
            'Track Name': 'name',
            'Album Name': 'album',
            'Total Plays': 'nListen',
            'Users Count': 'nListener'} , inplace=True)

    tuple_count = filtered.shape[0]
    logging.info(f"Fetched {tuple_count} Tuples after Duplicate Detection")
    logging.info(f"That is {format(((tuple_count / RecentTracks.shape[0]) * 100), ".2f")}%")
    del RecentTracks
    #RecentTracks = duplicate(RecentTracks)

    rdf, _ = get_meta(filtered,wh)

    #print(rdf.describe(include='all'))

    logging.info("Get Data for Fact Table")
    #f = rdf.groupby([rdf.date.dt.date,'artist','name']).agg(nListener = ('user','nunique'), nListen = ('user','count')).reset_index()
    f = rdf[['name','date','nListen','nListener']]
    #print(f.head())
    #print(f.info())
    for _,r in f.iterrows():
        wh.updateFacts(*r)
    logging.info("Script complete successfully")
    end = time.time()
    #tuple_count = RecentTracks.shape[0]
    duration = end - start
    logging.info(f"{tuple_count} Tuples")
    logging.info(f"{duration} Seconds")
    logging.info(f"On average {tuple_count / duration} Tuple are passed through the Pipeline")
    return 0

def handle_interrupt(signum, frame):
    #Handles KeyboardInterrupt (Ctrl+C) by closing the database gracefully.
    logging.warning("Shutting down after Keyboard Interrupt")
    if wh:
        try:
            if hasattr(wh, "engine"):
                wh.engine.dispose()
                logging.info("Database engine disposed.")
        except Exception as e:
            logging.error(f"Error closing database: {e}", exc_info=True)
    sys.exit(0)

if __name__ == "__main__":
    try:
        main("System of a Down")
    except Exception as e:
        logging.critical("Fatal error occurred!", exc_info=True)
        print(e)
        if wh:
            wh.engine.dispose()
