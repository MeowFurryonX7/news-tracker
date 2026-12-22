import calendar, html, json, pathlib, re, time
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
]
KEYWORDS = {
    "Money": "RBI,repo rate,inflation,interest rate,rupee",
    "Government": "cabinet,parliament,Lok Sabha,Rajya Sabha,ministry,Centre,assembly",
    "Buzz": "rumour,rumours,gossip,dating,wedding,divorce,teaser,trailer",
}
STATES = ("Arunachal Pradesh,Assam,Bihar,Chhattisgarh,Goa,Gujarat,Haryana,Himachal Pradesh,"
          "Jharkhand,Madhya Pradesh,Maharashtra,Manipur,Meghalaya,Mizoram,Nagaland,Odisha,"
          "Punjab,Rajasthan,Sikkim,Tripura,Uttar Pradesh,Uttarakhand,West Bengal,Delhi,"
          "Jammu and Kashmir,Ladakh,Puducherry,Tamil Nadu,Kerala,Karnataka,Andhra Pradesh,Telangana,"
          "Chandigarh,Lakshadweep,Andaman and Nicobar,Dadra and Nagar Haveli").split(",")

def has(word, text):
    return re.search(rf"\b{re.escape(word)}\b", text, re.I)

fresh = {}
for url, section, state in FEEDS:
    feed = feedparser.parse(url, agent="Mozilla/5.0 (news reader)")
    print(section, state or "", len(feed.entries))
    for e in feed.entries:
        link, title = e.get("link"), e.get("title")
        if not link or not title:
            continue
        summary = html.unescape(re.sub(r"<[^>]+>", "", e.get("summary", ""))).strip()
        text = title + " " + summary
        date = e.get("published_parsed")
        item = fresh.setdefault(link, {
            "title": title, "summary": summary[:160], "topics": [], "states": [],
            "source": "The Hindu" if url.startswith(H) else "BBC" if url.startswith(B) else "PIB",
            "time": calendar.timegm(date) if date else time.time()})
        tags = {section} | {t for t, w in KEYWORDS.items() if any(has(x, text) for x in w.split(","))}
        states = {s for s in STATES if has(s, text)} | ({state} if state else set())
        item["topics"] = sorted(tags | set(item["topics"]))
        item["states"] = sorted(states | set(item["states"]))

path = pathlib.Path("news.json")
items = json.loads(path.read_text()) if path.exists() else {}
items.update(fresh)
newest = sorted(items.items(), key=lambda x: x[1]["time"], reverse=True)[:3000]
path.write_text(json.dumps(dict(newest)))
print(len(newest), "stories saved")
