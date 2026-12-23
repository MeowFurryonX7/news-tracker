import calendar, functools, html, json, pathlib, re, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
import feedparser

H = "https://www.thehindu.com/"
B = "https://feeds.bbci.co.uk/"
F = "feeder/default.rss"

# (address, section, state)
FEEDS = [
    (H + "news/national/" + F, "India", None),
    (H + "news/international/" + F, "World", None),
    (H + "business/" + F, "Business", None),
    (H + "sport/" + F, "Sports", None),
    (H + "entertainment/movies/" + F, "Cinema", None),
    (H + "entertainment/music/" + F, "Music", None),
    (H + "news/national/tamil-nadu/" + F, "States", "Tamil Nadu"),
    (H + "news/national/kerala/" + F, "States", "Kerala"),
    (H + "news/national/karnataka/" + F, "States", "Karnataka"),
    (H + "news/national/andhra-pradesh/" + F, "States", "Andhra Pradesh"),
    (H + "news/national/telangana/" + F, "States", "Telangana"),
    (H + "news/national/other-states/" + F, "States", None),
    (B + "news/world/rss.xml", "World", None),
    (B + "news/business/rss.xml", "Business", None),
    (B + "sport/rss.xml", "Sports", None),
    (B + "news/entertainment_and_arts/rss.xml", "Entertainment", None),
    (B + "news/technology/rss.xml", "Technology", None),
    ("https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3", "Government", None),
    ("https://timesofindia.indiatimes.com/rssfeedstopstories.cms", "India", None),
    ("https://feeds.feedburner.com/ndtvnews-top-stories", "India", None),
    ("https://indianexpress.com/section/india/feed/", "India", None),
    ("https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml", "India", None),
    ("https://www.indiatoday.in/rss/home", "India", None),
    ("https://www.news18.com/rss/india.xml", "India", None),
    ("https://www.aljazeera.com/xml/rss/all.xml", "World", None),
]
SOURCES = {"thehindu": "The Hindu", "bbci": "BBC", "pib.gov": "PIB", "timesofindia": "Times of India",
           "ndtv": "NDTV", "indianexpress": "Indian Express", "hindustantimes": "Hindustan Times",
           "indiatoday": "India Today", "news18": "News18", "aljazeera": "Al Jazeera"}
KEYWORDS = {
    "Politics": "election,elections,BJP,Congress,minister,MLA,MP,parliament,party",
    "Auto": "car,cars,automobile,EV,motorcycle,scooter,Maruti,Tata Motors",
    "Travel": "travel,tourism,tourist,airport,airlines,flight,railway",
    "Lifestyle": "lifestyle,food,fashion,fitness,recipe,wellness",
    "Health": "health,hospital,doctors,disease,vaccine,medical",
    "Science": "science,scientists,ISRO,NASA,space,research",
    "Education": "school,schools,college,university,students,exam,exams",
    "Jobs": "jobs,recruitment,hiring,vacancies,employment,layoffs",
    "Weather": "weather,rain,rainfall,IMD,cyclone,heatwave,snow",
    "Crime": "police,arrested,murder,theft,fraud,court",
    "Environment": "climate,pollution,forest,wildlife,environment",
    "Money": "RBI,repo rate,inflation,interest rate,rupee",
    "Government": "cabinet,parliament,Lok Sabha,Rajya Sabha,ministry,Centre,assembly",
    "Sports": "cricket,football,hockey,tennis,badminton,chess,IPL,match,tournament,medal,Olympics",
    "Cinema": "film,films,movie,cinema,box office,actor,actress",
    "Music": "music,album,singer,song,concert,composer",
    "Entertainment": "film,films,movie,cinema,actor,actress,music,singer,concert,OTT,web series",
    "Business": "company,market,shares,investment,industry,startup",
    "Technology": "technology,AI,software,smartphone,internet",
    "Buzz": "rumour,rumours,gossip,dating,wedding,divorce,teaser,trailer",
}
STATES = ("Arunachal Pradesh,Assam,Bihar,Chhattisgarh,Goa,Gujarat,Haryana,Himachal Pradesh,"
          "Jharkhand,Madhya Pradesh,Maharashtra,Manipur,Meghalaya,Mizoram,Nagaland,Odisha,"
          "Punjab,Rajasthan,Sikkim,Tripura,Uttar Pradesh,Uttarakhand,West Bengal,Delhi,"
          "Jammu and Kashmir,Ladakh,Puducherry,Tamil Nadu,Kerala,Karnataka,Andhra Pradesh,Telangana,"
          "Chandigarh,Lakshadweep,Andaman and Nicobar,Dadra and Nagar Haveli").split(",")

CITIES = {
    "Tamil Nadu": "Chennai,Coimbatore,Madurai,Tiruchi,Salem",
    "Kerala": "Kochi,Thiruvananthapuram,Kozhikode",
    "Karnataka": "Bengaluru,Mysuru,Mangaluru",
    "Andhra Pradesh": "Visakhapatnam,Vijayawada,Tirupati",
    "Telangana": "Hyderabad,Warangal",
    "Maharashtra": "Mumbai,Pune,Nagpur",
    "Gujarat": "Ahmedabad,Surat",
    "West Bengal": "Kolkata",
    "Uttar Pradesh": "Lucknow,Varanasi,Noida",
    "Rajasthan": "Jaipur",
    "Bihar": "Patna",
    "Madhya Pradesh": "Bhopal,Indore",
}

def picture(e):
    for m in e.get("media_content", []) + e.get("media_thumbnail", []):
        if m.get("url", "").startswith("https://"):
            return m["url"]
    for m in e.get("links", []):
        if m.get("type", "").startswith("image") and m.get("href", "").startswith("https://"):
            return m["href"]
    return ""

def has(word, text):
    return re.search(rf"\b{re.escape(word)}\b", text, re.I)

# Tamil outlets: (name, website, feed addresses to try). Google News is the backup.
TAMIL = [
    ("Dinamalar", "dinamalar.com", ["https://rss.dinamalar.com/tamilnadunews.asp",
                                    "https://feeds.feedburner.com/dinamalar/Front_page_news"]),
    ("Daily Thanthi", "dailythanthi.com", ["https://www.dailythanthi.com/stories.rss",
                                           "https://www.dailythanthi.com/feed"]),
    ("News18 Tamil", "tamil.news18.com", ["https://tamil.news18.com/commonfeeds/v1/tam/rss/tamil-nadu.xml"]),
    ("Hindu Tamil", "hindutamil.in", ["https://feeds.feedburner.com/Hindu_Tamil_tamilnadu",
                                      "https://www.hindutamil.in/stories.rss"]),
    ("Polimer News", "polimernews.com", ["https://www.polimernews.com/feed"]),
    ("Puthiya Thalaimurai", "puthiyathalaimurai.com", ["https://www.puthiyathalaimurai.com/stories.rss",
                                                       "https://www.puthiyathalaimurai.com/feed"]),
    ("Thanthi TV", "thanthitv.com", ["https://www.thanthitv.com/stories.rss", "https://www.thanthitv.com/feed"]),
]
TAMIL_WORDS = {
    "Sports": "கிரிக்கெட்,விளையாட்டு", "Cinema": "சினிமா,திரைப்பட,நடிகர்,நடிகை",
    "Entertainment": "சினிமா,திரைப்பட,நடிகர்,நடிகை", "Music": "இசை,பாடல்",
    "Politics": "தேர்தல்,அரசியல்,திமுக,அதிமுக,பாஜக,அமைச்சர்", "Government": "அரசு,முதலமைச்சர்,சட்டசபை",
    "Money": "ரூபாய்,தங்கம் விலை,ரிசர்வ் வங்கி", "Business": "வணிகம்,பங்குச்சந்தை",
    "Weather": "மழை,வானிலை,புயல்", "Crime": "கைது,கொலை,போலீஸ்", "Education": "பள்ளி,கல்லூரி,தேர்வு",
    "Jobs": "வேலைவாய்ப்பு", "Health": "மருத்துவ,சுகாதார", "Technology": "தொழில்நுட்ப",
}

@functools.lru_cache(maxsize=5000)
def page_picture(link):  # the picture a news page offers for sharing
    page = download(link)[:300000].decode("utf-8", "ignore")
    for tag in re.findall(r"<meta[^>]+>", page):
        if "og:image" in tag:
            found = re.search(r"""content=["'](https://[^"']+)""", tag)
            if found:
                return html.unescape(found.group(1))
    return ""

def read_outlet(outlet):
    name, site, addresses = outlet
    for url in addresses:
        entries = feedparser.parse(download(url)).entries
        if entries:
            return name, entries[:25], False
    query = urllib.parse.quote(f"site:{site} when:1d")
    url = f"https://news.google.com/rss/search?q={query}&hl=ta&gl=IN&ceid=IN:ta"
    return name, feedparser.parse(download(url)).entries[:25], True

def tamil_news(known):
    found, need_picture = {}, []
    with ThreadPoolExecutor(7) as pool:
        results = list(pool.map(read_outlet, TAMIL))
    for name, entries, backup in results:
        print(name, "Tamil", len(entries), "(via Google News)" if backup else "")
        for e in entries:
            link, title = e.get("link"), e.get("title", "")
            if backup:
                title = title.rsplit(" - ", 1)[0]
            if not link or not re.search(r"[\u0B80-\u0BFF]", title):  # Tamil stories only
                continue
            summary = "" if backup else html.unescape(re.sub(r"<[^>]+>", "", e.get("summary", ""))).strip()
            date = e.get("published_parsed")
            old = known.get(link, {})
            topics = {t for t, w in TAMIL_WORDS.items() if any(x in title + summary for x in w.split(","))}
            item = found[link] = {
                "title": title, "summary": summary[:160], "image": old.get("image") or picture(e),
                "topics": sorted(topics | {"States"}), "states": ["Tamil Nadu"], "source": name, "lang": "ta",
                "time": min(calendar.timegm(date), time.time()) if date else old.get("time", time.time())}
            if not item["image"] and not backup:
                need_picture.append((link, item))
    with ThreadPoolExecutor(12) as pool:
        images = pool.map(page_picture, [link for link, _ in need_picture])
        for (_, item), image in zip(need_picture, images):
            item["image"] = image
    return found

def download(url):  # give up on a slow source after 8 seconds
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (news reader)"})
        with urllib.request.urlopen(request, timeout=8) as reply:
            return reply.read()
    except Exception:
        return b""

def check_picture(item):
    if not item["image"]:
        return
    try:  # keep the picture only if it really opens
        request = urllib.request.Request(item["image"], headers={"User-Agent": "Mozilla/5.0 (news reader)"})
        with urllib.request.urlopen(request, timeout=8) as reply:
            if not reply.headers.get_content_type().startswith("image/"):
                item["image"] = ""
    except Exception:
        item["image"] = ""

def collect(known):
    """Read every source now. `known` holds stories already saved."""
    fresh = {}
    with ThreadPoolExecutor(12) as pool:
        pages = list(pool.map(download, [f[0] for f in FEEDS]))
    for (url, section, state), page in zip(FEEDS, pages):
        entries = feedparser.parse(page).entries
        source = next(n for k, n in SOURCES.items() if k in url)
        print(source, section, state or "", len(entries))
        for e in entries:
            link, title = e.get("link"), e.get("title")
            if not link or not title:
                continue
            summary = html.unescape(re.sub(r"<[^>]+>", "", e.get("summary", ""))).strip()
            text = title + " " + summary
            date = e.get("published_parsed")
            old = known.get(link, {}).get("time", time.time())
            item = fresh.setdefault(link, {
                "title": title, "summary": summary[:160], "image": picture(e), "topics": [], "states": [],
                "source": source, "time": min(calendar.timegm(date), time.time()) if date else old})
            tags = {section} | {t for t, w in KEYWORDS.items() if any(has(x, text) for x in w.split(","))}
            states = {s for s in STATES if has(s, text)} | ({state} if state else set())
            states |= {s for s, c in CITIES.items() if any(has(x, text) for x in c.split(","))}
            item["topics"] = sorted(tags | set(item["topics"]))
            item["states"] = sorted(states | set(item["states"]))
    new = []
    for link, item in fresh.items():
        if link in known and "image" in known[link]:
            item["image"] = known[link]["image"]  # already checked
        else:
            new.append(item)
    with ThreadPoolExecutor(20) as pool:
        list(pool.map(check_picture, new))
    fresh.update(tamil_news(known))
    return fresh

def saved():
    path = pathlib.Path("news.json")
    return json.loads(path.read_text()) if path.exists() else {}

def latest():
    items = saved()
    items.update(collect(items))
    return dict(sorted(items.items(), key=lambda x: x[1]["time"], reverse=True)[:3000])

if __name__ == "__main__":  # used by the GitHub update
    newest = latest()
    pathlib.Path("news.json").write_text(json.dumps(newest))
    print(len(newest), "stories saved")
