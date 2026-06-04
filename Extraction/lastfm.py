from dotenv import load_dotenv
import aiohttp
import asyncio
import requests
import json
import os
from bs4 import BeautifulSoup
import numpy as np
from datetime import datetime, timezone, time
import pandas as pd


import logging

log = logging.getLogger(__name__)

API_KEY = os.getenv("LASTFM_API_KEY")
BASE_URL = "https://ws.audioscrobbler.com/2.0/"
HEADERS = {"user-agent": "thorwaja"}

def get_today_midnight_unix():
    # Today 00:00 UTC
    now = datetime.now(timezone.utc)
    midnight = datetime.combine(now.date(), time.min, tzinfo=timezone.utc)
    return int(midnight.timestamp())

def lastfm_get(payload: dict):
    headers = HEADERS
    url = BASE_URL

    payload["api_key"] = API_KEY #TODO need way to store indiv api keys or use common
    payload["format"] = "json"
    try:
        response = requests.get(url, headers=headers, params=payload)
    except Exception as e:
        log.error(f"Error in lastfm_get: {e}")
        return None
    return response


#RATE_LIMIT = 20
#semaphore = asyncio.Semaphore(RATE_LIMIT)

# Async-Variant of lastfm_get
async def async_lastfm_get(payload: dict, session: aiohttp.ClientSession, semaphore: asyncio.Semaphore, RATE_LIMIT: int):
    '''
    Using aihttp and asyncio to do mulitple API calls in the same time
    '''
    async with semaphore:
        await asyncio.sleep(1 / RATE_LIMIT)
        payload["api_key"] = API_KEY
        payload["format"] = "json"

        try:
            async with session.get(BASE_URL, headers=HEADERS, params=payload) as response:
                return await response.json()
        except Exception as e:
            log.error(f"Error in async_lastfm_get: {e}")
            return None

def getRecentTracks(user: str):
    method = {
            "method" : "user.getRecentTracks",
            "user" : user,
            "limit" : 200,
            "from": get_today_midnight_unix()
            }
    response = lastfm_get(method)
    log.debug(f"Response: {response}")
    return response.json()

# Async-Variant of getRecentTracks
async def async_getRecentTracks(user: str, session: aiohttp.ClientSession, semaphore: asyncio.Semaphore, RATE_LIMIT: int):
    '''
    Using aiohttp and asyncio for asynchronously calling LastFM API and
    getting recent Tracks (of the entire day) of a listener
    '''
    method = {
        "method": "user.getRecentTracks",
        "user": user,
        "limit": 200,
        "from": get_today_midnight_unix(),

    }
    data = await async_lastfm_get(method, session, semaphore, RATE_LIMIT)
    if not data or "recenttracks" not in data or "track" not in data["recenttracks"]:
        logging.error(f"Failed to fetch recent tracks for user {user}", exc_info=True)
        return pd.DataFrame()
    #TODO Wenn jemand keine Tracks hat, wird das nicht durch if abgenomemn?
    try:
        tracks_raw = data["recenttracks"]["track"]
        tracks = [tracks_raw] if isinstance(tracks_raw, dict) else tracks_raw
        df = pd.DataFrame.from_dict(tracks)[['artist','name', 'mbid', 'album','url','date']]
        df["user"] = user
        logging.info(f"Got tracks of user {user}")
        return df
    except Exception as e:
        logging.error(f"Failed to fetch recent tracks for user {user}: {e}", exc_info=True)
        return pd.DataFrame()

async def fetch_all_users(targets, RATE_LIMIT: int):
    semaphore = asyncio.Semaphore(RATE_LIMIT)
    async with aiohttp.ClientSession() as session:
        tasks = [async_getRecentTracks(user, session, semaphore, RATE_LIMIT) for user in targets]
        results = await asyncio.gather(*tasks)
        combined_df = pd.concat(results, ignore_index=True)
        logging.info("Fetched all Tracks from all Users")
        return combined_df


def get_artist_info(artist: str) -> tuple[str, str, str]:
    """
    Using LastFM API to get a tuple of Name, MBID and URL of an Artist
    """
    method =  {"method" : "artist.search",
            "limit": 10,
            "artist": artist}

    response = lastfm_get(method)

    artist_name = response.json()["results"]["artistmatches"]["artist"][0]["name"]
    artist_mbid = response.json()["results"]["artistmatches"]["artist"][0]["mbid"]
    artist_url = response.json()["results"]["artistmatches"]["artist"][0]["url"]
    return artist_name, artist_mbid, artist_url

def scrape_listeners(url: str) -> list:
    """
    Using Webscraping (BeautifulSoup) to get the names of every Top Listener
    Arguments: LastFM URL of an Artists' listeners, that is fetched by get_artist_info
    Returns: List of names
    """
    all_pages = get_page(url)
    if all_pages is None:
        print("This artist has no Listeners")
        return None
    all_users = []
    base_url = f"{url}?page="
    headers = {"User-Agent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36'}
    for page in range(1, all_pages + 1):
        url = base_url + str(page)
        html = requests.get(url, headers = headers)
        html = html.content.decode()

        bsObj = BeautifulSoup(html, features="lxml")
        user_list = [h3.find("a", class_="link-block-target").text for h3 in bsObj.find_all("h3", class_="top-listeners-item-name")]
        all_users.extend(user_list)
    return all_users

def get_page(url) -> str:
    '''
    Find maximum amount of pages of top listeners. Gets used in scrape_listeners.
    Arguments: LastFM URL of an Artists' listeners, that is fetched by get_artist_info
    Returns: Number of Pages of total listeners
    '''
    base_url = f"{url}/+listeners"
    headers = {"User-Agent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36'}
    html = requests.get(url, headers = headers)
    html = html.content.decode()

    bsObj = BeautifulSoup(html, features="lxml")
    if len(bsObj.find_all(class_="pagination-list")) > 0:
        if "N" in bsObj.find_all(class_="pagination-list")[-1].get_text(strip=True):
            all_pages = int(bsObj.find_all(class_="pagination-list")[-1].get_text(strip=True)[-5])
        elif '1' in list(bsObj.find_all(class_="pagination-list")[-1].get_text(strip=True)):
            all_pages = int(bsObj.find_all(class_="pagination-list")[-1].get_text(strip=True)[-1])
        else:
            return None
        return all_pages


def get_targets(artist_name: str):
    listeners_url = get_artist_info(artist_name)[2] + "/+listeners"
    user_list = scrape_listeners(listeners_url)
    return user_list
