# benchmark_lastfm.py
import asyncio
import time
import matplotlib.pyplot as plt
import pandas as pd

from Extraction.lastfm import fetch_all_users, get_targets

# Teste mit verschiedenen Rate-Limits
RATE_LIMITS = [1, 5, 10, 15, 20]
ARTIST = "System of a Down"  # <- kannst du beliebig ändern

def benchmark_fetch(RATE_LIMITS, targets):
    results = []

    for rate in RATE_LIMITS:
        print(f"Testing RATE_LIMIT = {rate}")
        start = time.time()
        try:
            df = asyncio.run(fetch_all_users(targets, RATE_LIMIT=rate))
            #print(len(df))
            elapsed = time.time() - start
            num_tracks = len(df)
        except Exception as e:
            print(f"Error with rate {rate}: {e}")
            elapsed = None
            num_tracks = 0

        results.append({
            "RATE_LIMIT": rate,
            "time_sec": elapsed,
            "num_tracks": num_tracks
        })

    return pd.DataFrame(results)

def plot_results(df):
    fig, ax1 = plt.subplots()

    #ax2 = ax1.twinx()
    ax1.plot(df["RATE_LIMIT"], df["time_sec"], 'g-')
    #ax2.plot(df["RATE_LIMIT"], range(len(df["num_tracks"])), 'b-')

    ax1.set_xlabel('Rate Limit (requests/sec)')
    ax1.set_ylabel('Time (s)', color='g')
    #ax2.set_ylabel('Number of Tracks Fetched', color='b')

    plt.title("Benchmark LastFM API Rate Limits")
    plt.savefig("benchmark_lastfm.png")
    plt.show()

if __name__ == "__main__":
    targets = get_targets(ARTIST)
    if not targets:
        print("Keine Targets gefunden. Prüfe den Künstlernamen.")
    else:
        df_results = benchmark_fetch(RATE_LIMITS, targets)#[:20])  # begrenze auf 10 Nutzer für schnelleren Test
        print(df_results)
        plot_results(df_results)
