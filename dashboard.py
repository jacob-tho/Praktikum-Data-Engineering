from Loading.data_warehouse import Warehouse
import pandas as pd
import matplotlib.pyplot as plt

'''
Input Track Name and Artist Name
Output is a simple Plot of Total Amount and Unique Users over time
'''

def get(self, track:str, artist:str):
    # rather join with artist and album db to have names instead of ID for lookup?
    q = f"""
    SELECT TITLE, NAME, DAY, AMOUNT, USERS
    FROM FACTS LEFT JOIN (SONG LEFT JOIN ARTIST ON SONG.ARTIST = ARTIST.ID) ON FACTS.SONGID = SONG.ID
    WHERE TITLE = :track
    AND NAME = :artist
    GROUP BY DAY, TITLE, NAME, AMOUNT, USERS
    ORDER BY DAY
    """
    with self.con.cursor() as cursor:
        cursor.execute(q,{'track':track,'artist':artist})
        r = cursor.fetchall()
        df = pd.DataFrame(r, columns=["Title", "Artist", "Day", "Total Amount", "Unique Users"])
        df["Day"] = pd.to_datetime(df["Day"], errors='coerce')
        df = df.dropna(subset=["Day"])
        if r is not None:
            create_plot(df, track, artist)
            return r
        else:
            return None

def create_plot(result_df, title, artist):
    plt.figure(figsize=(10,5))
    plt.plot(result_df["Day"], result_df["Total Amount"], label="Total Amount", color="red")
    plt.plot(result_df["Day"], result_df["Unique Users"], label="Unique Users", color="blue")
    plt.title(f"Song {title} from {artist}")
    plt.xlabel("Day")
    plt.ylabel("Count")
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)
    plt.show()
    #x_axis is time
    #y_axis is count of total listens
    #also plot a line for unique listeners
    #Maybe do a forecast analysis (least squares problem) for future predictions
    #But this is really just a huge bonus

con = Warehouse()
db = con.factDB
track = input("Enter track title: ")
artist = input("Einter artist name: ")

get(db, track, artist)
