#!/usr/bin/env python3
import json
import re
import requests
import xml.etree.ElementTree as ET

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/121.0.0.0 Safari/537.36"
)

HEADERS = {
    "User-Agent": UA,
    "Referer": "https://www.dailymotion.com/",
    "Origin": "https://www.dailymotion.com",
}

XML_FILE = "dailymotion.xml"
OUTPUT_M3U = "dailymotion.m3u"


def extract_video_id(url):
    if re.fullmatch(r"[a-zA-Z0-9]+", url):
        return url
    m = re.search(r"/video/([^_/?&#]+)", url)
    if not m:
        raise ValueError(f"Could not extract video id from {url}")
    return m.group(1)


def get_metadata(video_id):
    meta_url = f"https://www.dailymotion.com/player/metadata/video/{video_id}"
    r = requests.get(meta_url, headers=HEADERS, timeout=10)
    r.raise_for_status()
    return r.json()


def find_best_hls(metadata):
    qualities = metadata.get("qualities", {})
    for q in ("auto", "1080", "720", "480", "360"):
        for entry in qualities.get(q, []):
            if entry.get("type") == "application/x-mpegURL":
                return entry["url"].split("#")[0]
    raise RuntimeError("No HLS stream found")


def parse_xml(xml_file):
    tree = ET.parse(xml_file)
    root = tree.getroot()
    return root.findall("channel")


def main():
    channels = parse_xml(XML_FILE)

    with open(OUTPUT_M3U, "w", encoding="utf-8") as f:
        f.write("#EXTM3U\n\n")

        for ch in channels:
            channel_name = ch.findtext("channel-name", "").strip()
            tvg_id = ch.findtext("tvg-id", "").strip()
            tvg_name = ch.findtext("tvg-name", "").strip()
            tvg_logo = ch.findtext("tvg-logo", "").strip()
            group_title = ch.findtext("group-title", "").strip()
            dm_url = ch.findtext("dailymotion-url", "").strip()

            if not dm_url:
                print(f"[SKIP] No dailymotion-url for {channel_name}")
                continue

            try:
                video_id = extract_video_id(dm_url)
                metadata = get_metadata(video_id)
                hls_url = find_best_hls(metadata)
            except Exception as e:
                print(f"[ERROR] {channel_name}: {e}")
                continue

            f.write(
                f'#EXTINF:-1 '
                f'tvg-id="{tvg_id}" '
                f'tvg-name="{tvg_name}" '
                f'tvg-logo="{tvg_logo}" '
                f'group-title="{group_title}",'
                f'{channel_name}\n'
            )
            f.write(f'#EXTVLCOPT:http-user-agent={UA}\n')
            f.write('#EXTVLCOPT:http-referrer=https://www.dailymotion.com/\n')
            f.write('#EXTVLCOPT:http-origin=https://www.dailymotion.com\n')
            f.write(hls_url + "\n\n")

            print(f"[OK] {channel_name}")

    print(f"\n[DONE] Written {OUTPUT_M3U}")


if __name__ == "__main__":
    main()
