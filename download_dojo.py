"""
CLASS DOJO DOWNLOADER
by https://github.com/devmaestro1

The script downloads all the videos and pictures from your ClassDojo timeline and puts them in a neatly organised set of folders ordered by date and with a description. 
The script also creates a "desc.txt" file to give more information based on the Dojo comment info.

Credit to https://gist.github.com/dedy-purwanto for the base inspiration for this code


Usage:

  python download_dojo.py --cookies "dojo_log_session_id=INSERTVALUEHERE;dojo_login.sid=INSERTVALUEHERE;dojo_home_login.sid=INSERTVALUEHERE"
		 
Example:
		 
  python download_dojo.py --cookies "dojo_log_session_id=3e542c95-55a1-6c6c-1b85-14b694ca18de;dojo_login.sid=s%2DHO09333PV.Z4nsFhnwnkkwuu%2Ba3%2GHHAOo;dojo_home_login.sid=s:vxCCCCmrAX3kyNUZLB9C1OhY1zVqgshPV.YsnsFmea34ZGOQDFFx2xM+a3+EWCmKjoTWD"

Once the script has completed, you will have a folder in the "classdojo" folder which contains your entire timeline.

Trouble-shooting:
- If the "python" command does not work, you will need to install it first.
- If you have issues when executing, make sure you can access the URL https://home.classdojo.com/api/storyFeed?includePrivate=true in your browser

"""

import requests
import json
import tempfile
from urllib.parse import urlparse, urljoin
import os
import re
import sys
import argparse

print('Starting ClassDojo download...')

FEED_URL = 'https://home.classdojo.com/api/storyFeed?includePrivate=true'
DESTINATION_BASE = 'classdojo'
os.makedirs(DESTINATION_BASE, exist_ok=True)
DESTINATION = tempfile.mkdtemp(dir=DESTINATION_BASE)  # temporary subfolder inside base output

# Default session cookies (fallback if not given in CLI)
DEFAULT_SESSION_COOKIES = {
    'dojo_log_session_id': 'PASTE_SESSION_ID_HERE',
    'dojo_login.sid': 'PASTE_LOGIN_ID_HERE',
    'dojo_home_login.sid': 'PASTE_HOME_LOGIN_ID_HERE',
}

REQUIRED_COOKIE_KEYS = [
    "dojo_log_session_id",
    "dojo_login.sid",
    "dojo_home_login.sid"
]

descs = []
artdates = []
arttimes = []

def parse_cookies(cookie_string):
    """Parse cookie string from CLI into a dictionary."""
    cookies = {}
    for pair in cookie_string.split(';'):
        if '=' in pair:
            key, value = pair.strip().split('=', 1)
            cookies[key.strip()] = value.strip()
    return cookies


def validate_cookies(cookies_dict):
    """Ensure all required cookies are present."""
    missing = [key for key in REQUIRED_COOKIE_KEYS if key not in cookies_dict]
    if missing:
        raise ValueError(
            f"Missing required cookies: {', '.join(missing)}. "
            f"You must provide all of: {', '.join(REQUIRED_COOKIE_KEYS)}"
        )


def sanitize_filename(name: str, max_len=100) -> str:
    if not name:
        return "no_description"
    name = re.sub(r'[<>:\"/\\|?*\n\r]+', '_', name)
    name = name.strip()
    if len(name) > max_len:
        name = name[:max_len].rstrip()
    return name or "no_description"


def save_json(json_content):
    path = os.path.join(DESTINATION, 'data.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(json_content, f, indent=4, ensure_ascii=False)


def get_items(feed_url, session_cookies):
    print(f'Fetching items: {feed_url}..')
    resp = requests.get(feed_url, cookies=session_cookies)
    resp.raise_for_status()
    data = resp.json()
    prev = data.get('_links', {}).get('prev', {}).get('href')
    if prev and prev.startswith('/'):
        prev = urljoin(feed_url, prev)
    return data.get('_items', []), prev


def get_urls(feed_url, session_cookies):
    items, prev = get_items(feed_url, session_cookies)

    while prev and feed_url != prev:
        prev_items, prev = get_items(prev, session_cookies)
        items.extend(prev_items)

    save_json(items)

    urls = []
    for item in items:
        full_date = item.get('time')
        date_str, time_str = split_iso_datetime(full_date)

        body = item.get('contents', {}).get('body', 'no_description')
        body = sanitize_filename(body)
        attachments = item.get('contents', {}).get('attachments', [])
        if not attachments:
            continue
        for attachment in attachments:
            path = attachment.get('path')
            if path:
                urls.append(path)
                descs.append(body)
                artdates.append(date_str)
                arttimes.append(time_str)

    return urls


def get_name_from_url(url, without_extension=False):
    parsed = urlparse(url)
    filename = os.path.basename(parsed.path)
    if without_extension:
        filename = os.path.splitext(filename)[0]
    return filename


def split_iso_datetime(iso_str):
    iso_str = iso_str.rstrip('Z')
    date_part, time_part = iso_str.split('T', 1)
    return date_part, time_part


def download_urls(urls, session_cookies):
    total = len(urls)
    for index, url in enumerate(urls, start=1):
        name = artdates[index - 1] + " - " + get_name_from_url(url)

        folder = os.path.join(DESTINATION, artdates[index - 1] + " - " + descs[index - 1])
        os.makedirs(folder, exist_ok=True)
        fullpathname = os.path.join(folder, name)
		
        # Save desc.txt
        with open(os.path.join(folder, "desc.txt"), "w", encoding="utf-8") as f:
            f.write(descs[index - 1])

        print(f'Downloading {index}/{total} {url} -> {fullpathname}')
        if not url.lower().startswith('http'):
            url = urljoin(FEED_URL, url)
        resp = requests.get(url, cookies=session_cookies)
        resp.raise_for_status()
        with open(fullpathname, 'wb') as f:
            f.write(resp.content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download ClassDojo feed attachments.")
    parser.add_argument("--cookies", help="Session cookies as a single string, e.g. 'key1=value1; key2=value2'")
    args = parser.parse_args()

    if args.cookies:
        session_cookies = parse_cookies(args.cookies)
        validate_cookies(session_cookies)
    else:
        session_cookies = DEFAULT_SESSION_COOKIES

    urls = get_urls(FEED_URL, session_cookies)
    download_urls(urls, session_cookies)
    print('Done! All your files have been saved to:', DESTINATION)
