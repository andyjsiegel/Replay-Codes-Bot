import subprocess
import json
import urllib.request
import urllib.error
import re
import time

DATABASE_ID = "37d6b520-933e-8048-bbe4-cd59aaa37f3f"
CHANNEL_URL = "https://www.youtube.com/@OnceToldTale/videos"

MAPS = {
    "Aatlis":                "37d6b520-933e-80e0-a865-e05a60aee807",
    "Antarctic Peninsula":   "37d6b520-933e-80c4-855a-ff2f165103e1",
    "Blizzard World":        "37d6b520-933e-809f-8327-c4da1b5d9f06",
    "Busan":                 "37d6b520-933e-8083-9bc6-f5c615431703",
    "Circuit Royal":         "37d6b520-933e-8013-b59d-da6a365edce3",
    "Colosseo":              "37d6b520-933e-80bc-8977-c98a3776c5c0",
    "Dorado":                "37d6b520-933e-806f-ac6b-f813ad12dca4",
    "Eichenwalde":           "37d6b520-933e-80d2-b7f9-e67504da1e33",
    "Esperanca":             "37d6b520-933e-800d-b118-f72f641be30c",
    "Havana":                "37d6b520-933e-80f0-ad09-d63fa7776db2",
    "Hollywood":             "37d6b520-933e-80b0-b9b7-f9ab0ecd0d8d",
    "Ilios":                 "37d6b520-933e-8082-bc05-dac8ea469261",
    "Junkertown":            "37d6b520-933e-8063-8eca-ef5af0d545e5",
    "King's Row":            "37d6b520-933e-8038-b3c7-cd3d01eed64b",
    "Lijiang Tower":         "37d6b520-933e-8031-bff4-dd75751e2d56",
    "Midtown":               "37d6b520-933e-807f-acfa-e67da58841e9",
    "Nepal":                 "37d6b520-933e-80dc-8107-f860804f47ea",
    "New Junk City":         "37d6b520-933e-801c-bfaf-ea6d61fa45da",
    "New Queen Street":      "37d6b520-933e-8046-93d3-e1231d0fbd05",
    "Numbani":               "37d6b520-933e-8074-bae9-fe900b89118b",
    "Oasis":                 "37d6b520-933e-8011-b1f1-ee661631d4bf",
    "Paraiso":               "37d6b520-933e-8072-9f23-c1372d6293c4",
    "Rialto":                "37d6b520-933e-804d-828f-f5e21e5a032f",
    "Route 66":              "37d6b520-933e-8081-aa4f-d44e03ea79d9",
    "Runasapi":              "37d6b520-933e-803c-82b0-ffc43238a007",
    "Samoa":                 "37d6b520-933e-8094-8ed0-d7ad78d6a203",
    "Shambali Monastery":    "37d6b520-933e-807a-a97b-ef6d6155cd4c",
    "Suravasa":              "37d6b520-933e-8018-895b-dbb54a58f75d",
    "Watchpoint: Gibraltar": "37d6b520-933e-8078-810a-f8fda58c3c76",
}

RANKS = {
    "Bronze":      "37d6b520-933e-819a-859d-f61ead35a2db",
    "Silver":      "37d6b520-933e-81d6-a617-f31a9c316bd0",
    "Gold":        "37d6b520-933e-81d4-b7e4-f8e35b9a7b17",
    "Platinum":    "37d6b520-933e-81cc-ad0e-cac01dd2433d",
    "Diamond":     "37d6b520-933e-810e-b257-e69ed04097e1",
    "Masters":     "37d6b520-933e-8164-be89-fb264532c5af",
    "Grandmaster": "37d6b520-933e-81da-b4b8-c6362d4856ff",
    "Champion":    "37d6b520-933e-8165-9a82-f054e87a8de7",
}

RANK_ALIASES = {
    "bronze":       "Bronze",
    "silver":       "Silver",
    "gold":         "Gold",
    "platinum":     "Platinum",
    "diamond":      "Diamond",
    "master":       "Masters",
    "masters":      "Masters",
    "grandmaster":  "Grandmaster",
    "gm":           "Grandmaster",
    "champion":     "Champion",
}


def parse_map(text):
    # Sort by length descending so "King's Row" matches before "Row"
    for map_name in sorted(MAPS, key=len, reverse=True):
        if map_name.lower() in text.lower():
            return map_name
    return None


def parse_rank(text):
    # Try the description pattern first: "on [Map] in [Rank] 5v5"
    match = re.search(r'\bin\s+(\w+)\s+5v5', text, re.IGNORECASE)
    if match:
        word = match.group(1).lower()
        if word in RANK_ALIASES:
            return RANK_ALIASES[word]

    # Fall back to scanning for rank words in title/description
    for alias, rank in RANK_ALIASES.items():
        if re.search(rf'\b{alias}\b', text, re.IGNORECASE):
            return rank
    return None


def get_notion_token():
    result = subprocess.run(
        ["security", "find-generic-password", "-s", "notion-cli", "-w"],
        capture_output=True, text=True
    )
    return result.stdout.strip()


def create_page(token, title, video_url, thumbnail_url, map_name=None, rank=None):
    properties = {
        "Name": {"title": [{"text": {"content": title}}]},
        "Video URL": {"url": video_url},
        "Thumbnail": {"files": [{"name": "thumbnail", "type": "external", "external": {"url": thumbnail_url}}]},
    }
    if rank and rank in RANKS:
        properties["Rank"] = {"relation": [{"id": RANKS[rank]}]}
    if map_name and map_name in MAPS:
        properties["Map"] = {"relation": [{"id": MAPS[map_name]}]}

    payload = {
        "parent": {"database_id": DATABASE_ID},
        "properties": properties,
    }
    req = urllib.request.Request(
        "https://api.notion.com/v1/pages",
        data=json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28",
        },
        method="POST"
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read())


def get_videos():
    print("Fetching video metadata (this may take a minute)...")
    result = subprocess.run(
        ["yt-dlp", "--no-playlist", "--dump-json", "--flat-playlist",
         "https://www.youtube.com/@OnceToldTale/videos"],
        capture_output=True, text=True
    )
    return [json.loads(line) for line in result.stdout.strip().splitlines()]


if __name__ == "__main__":
    token = get_notion_token()
    videos = get_videos()
    print(f"Found {len(videos)} videos\n")

    for video in videos:
        title = video["title"]
        video_id = video["id"]
        description = video.get("description") or ""
        thumbnail_url = f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"
        video_url = f"https://www.youtube.com/watch?v={video_id}"

        # Parse map and rank from description first, then title
        search_text = description + " " + title
        map_name = parse_map(search_text)
        rank = parse_rank(search_text)

        try:
            create_page(token, title, video_url, thumbnail_url, map_name, rank)
            print(f"OK  [{rank or '?':12}] [{map_name or '?'}] {title}")
        except urllib.error.HTTPError as e:
            print(f"ERR {title}: {e.code} {e.read().decode()}")

        time.sleep(0.34)

    print("\nDone!")
