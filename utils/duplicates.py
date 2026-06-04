from collections import defaultdict
import pandas as pd
from Levenshtein import distance as levenshtein_distance


def serialize(x: pd.Series) -> str:
    return f"artist:{x['Artist Name']},track:{x['Track Name']},album:{x['Album Name']}"
def deserialize(s: str):
    parts = dict(part.split(":", 1) for part in s.split(",") if ":" in part)
    artist = parts.get("artist", "").strip()
    track = parts.get("track", "").strip()
    album = parts.get("album", "").strip()
    return artist, track, album

def create_simple_key(artist:str, track:str, album:str) -> str:
    key = f"{artist[:3].lower()}_{track.lower()}_{album[:3].lower()}"
    return key

def track_to_string(track:pd.Series):
    #    return f"{track['Album Name'].lower()}-{track['Track Name'].lower()}-{track['Artist Name'].lower()}"
    return f"{track['Artist Name'].strip().lower()}-{track['Track Name'].strip().lower()}-{track['Album Name'].strip().lower()}"
#output: "album a-song x-artist b"


# Blocking: Unterteilen Sie die Spuren in Blöcke und sortieren Sie die Daten innerhalb jedes Blocks.
def blocking(tracks:pd.DataFrame):
    blocks = defaultdict(list)
    for index, track in tracks.iterrows():
        key = create_simple_key(track['Artist Name'], track['Track Name'], track['Album Name'])
        blocks[key].append(track)
    # sortieren
    for key in blocks:
        blocks[key] = sorted(blocks[key], key=lambda t: track_to_string(t))
    return blocks

def compute_similarity(x:str,y:str):
    return 1 - (levenshtein_distance(x.lower(), y.lower()) / max(len(x), len(y)))
# Levenshtein Distance
def is_similar(x, y, threshold):
    try:
        similarity = compute_similarity(x,y)
        return similarity >= threshold, similarity
    except ZeroDivisionError:
        return False, 0.0

def is_similar_for_artist_album_track(x:str, y:str, threshold:float):
    try:
        album_x, artist_x, track_x = deserialize(x)
        album_y, artist_y, track_y = deserialize(y)
        is_similar_album, album_similarity = is_similar(album_x, album_y, threshold)
        is_similar_artist, artist_similarity = is_similar(artist_x, artist_y, threshold)
        is_similar_track, track_similarity = is_similar(track_x, track_y, threshold)
        if(is_similar_album and is_similar_artist):  # 1. AlbumName, Michael Jackson, Beat it 1. AlbumName, Michael Jackson, Beat ot
            return is_similar_track, track_similarity
        if(is_similar_artist and is_similar_track):
            return is_similar_album, album_similarity
        if(is_similar_album and is_similar_track):  # 1. War, Blabla, Fight    2. War, Other, Fight
            return is_similar_artist, artist_similarity
        return False, 0
    except ZeroDivisionError:
        return True

def cluster_based_on_centers(edges):
    node_to_cluster = {} # Notieren Sie den Cluster, zu dem jeder Knoten gehört
    clusters = defaultdict(list) # Speichern Sie die Cluster-ID und die Liste der dazugehörigen Knoten
    cluster_id = 0

    # Sortieren Sie Kanten nach Ähnlichkeit (absteigend), um stärkere Verbindungen zu priorisieren
    edges = sorted(edges, key=lambda x: x[2], reverse=True)

    for one, two, weight in edges:
        one_cluster = node_to_cluster.get(one)
        two_cluster = node_to_cluster.get(two)

        # Fall 1) Zwei Knoten gehören bereits zum Cluster
        if one == two:
            if one in node_to_cluster:
                clusters[node_to_cluster[one]].append(one)  # Mehrfach speichern
            else:
                cluster_id += 1
                node_to_cluster[one] = cluster_id
                clusters[cluster_id] = [one, one]  # Direkt doppelt speichern
            continue  # Self-Loops brauchen keine neue Verbindung

        # Fall 2) Beide Nodes sind in verschiedenen Clustern → Merge
        if one_cluster is not None and two_cluster is not None:
            if one_cluster != two_cluster:
                clusters[one_cluster].extend(clusters[two_cluster])
                for node in clusters[two_cluster]:
                    node_to_cluster[node] = one_cluster
                del clusters[two_cluster]

        # Fall 3) Einer ist in einem Cluster → Anderen hinzufügen
        # wenn one gehört zum Cluster, dann node ist two
        # node_to_cluster[two] = cluster -> append(two)
        elif one_cluster is not None:
            node_to_cluster[two] = one_cluster
            clusters[one_cluster].append(two)
        elif two_cluster is not None:
            node_to_cluster[one] = two_cluster
            clusters[two_cluster].append(one)
        # Fall 4) Beide sind noch nicht in einem Cluster → Neues Cluster
        else:
            cluster_id += 1  # Fügen Sie dem neuen Cluster zwei Knoten hinzu
            node_to_cluster[one] = cluster_id  # Verbinde den ersten Knoten mit dem Cluster
            node_to_cluster[two] = cluster_id  # Verbinde den zweiten Knoten mit dem Cluster
            clusters[cluster_id].extend([one, two])


    return clusters



def find_duplicates_with_cluster(tracks:pd.DataFrame, threshold:float):
    track_counts = defaultdict(int)
    blocks = defaultdict(list)  #  Eingestellt, um doppelte Vergleiche zu vermeiden
    edges = [] # List für Clustering

    blocks = blocking(tracks)

    # Anzahl in jedem Block: 1. [A1: 2, A2: 1] 2. [B1: 2, B2: 1], 3. [C1: 1, C2:1]
    for block in blocks:
        block_track_counts = defaultdict(int)
        matched = False
        for track in blocks[block]:
            track = serialize(track)
            for existing_track in block_track_counts:
                is_similar_result, similarity = is_similar_for_artist_album_track(existing_track, track, threshold=threshold)
                if is_similar_result:
                    block_track_counts[existing_track] += 1
                    matched = True
                    edges.append((existing_track, track, similarity))
            if not matched:
                block_track_counts[track] = 1

        # Wir mergen nun das Blockergebnis in das eigentliche Ergebnis
        # Sonderfall beachten: Wir haben Batman als B2 in Block 2, aber Catman als C2 in Block 3. Batman und Catman sind jedoch similar (also gleich)
        # Wir müssen also beim Mergen der Blocks wieder vergleichen
        for block_track in block_track_counts:
            matched = False
            for track in track_counts:
                is_similar_result, similarity = is_similar_for_artist_album_track(block_track, track, threshold=threshold)
                if is_similar_result:
                    track_counts[track] += block_track_counts[block_track]
                    matched = True
                    edges.append((block_track, track, similarity))
            if not matched:
                track_counts[block_track] = block_track_counts[block_track]

    return track_counts, edges


def find_center_cluster(clusters):
    centers_cluter = []
    for cluster_id, nodes in clusters.items():
        if nodes:
            centers_cluter.append({"Cluster ID":cluster_id, "Center Cluster": nodes[0],"Cluster Node Size": len(nodes)})

    df_centers_cluster = pd.DataFrame(centers_cluter)

    return df_centers_cluster

def duplicate(tracks):
    tracks.rename(columns={
    'artist': 'Artist Name',
    'name': 'Track Name',
    'album': 'Album Name',
    'User': 'user',
    'USER': 'user',
    'user': 'user',
    }, inplace=True)

    tracks['serialized'] = tracks.apply(serialize, axis=1)

    track_counts, edges = find_duplicates_with_cluster(tracks, threshold=0.9)
    clusters = cluster_based_on_centers(edges)
    center_cluster = find_center_cluster(clusters)

    center_cluster[['Artist Name', 'Track Name', 'Album Name']] = center_cluster['Center Cluster'].apply(
        lambda s: pd.Series(deserialize(s))
    )

    # serialize merged
    center_cluster['serialized'] = center_cluster['Center Cluster']
    merged = pd.merge(
        center_cluster,
        tracks.drop(columns=['Artist Name', 'Track Name', 'Album Name'], errors='ignore'),
        on='serialized',
        how='left'
    )

    # user counts per song
    user_counts = tracks.groupby('serialized')['user'].nunique().reset_index()
    user_counts.rename(columns={'user': 'Users Count'}, inplace=True)

    # find original tracks row, for 'mbid', 'user', 'url', 'date', 'user'
    merged = pd.merge(merged, user_counts, on='serialized', how='left')

    # clean
    merged = merged.drop(columns=['Center Cluster', 'serialized', 'user'])

    # Cluster Node Size == Total Plays
    merged.rename(columns={'Cluster Node Size' : 'Total Plays'}, inplace=True)

    # sort colum
    final_colum = ['Artist Name', 'Track Name', 'mbid', 'Album Name', 'url', 'date', 'Total Plays', 'Users Count']
    for col in final_colum:
        if col not in merged.columns:
            #print(f"'{col}' is missing — filling with NA")
            merged[col] = pd.NA
    merged = merged[final_colum]

    #print("Result Clustering:")
    #for cluster_id, nodes in clusters.items():
    #    print(f"Cluster {cluster_id} ({len(nodes)} nodes): {nodes}")
    #    print(f"Center Cluter {cluster_id} Nodes: {nodes[0]}")  # Center Cluster

    #print("after merge", merged.columns.tolist())
    #print("first rows")
    #print(merged.head())
    merged = merged.drop_duplicates(subset=['Artist Name', 'Track Name', 'Album Name', 'url'])
    return merged
