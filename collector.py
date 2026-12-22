import calendar, json, pathlib, re, time
import feedparser

BBC = "https://feeds.bbci.co.uk/"
FEEDS = [  # (address, topic)
    (BBC + "news/world/rss.xml", "World"),
    (BBC + "news/world/asia/india/rss.xml", "India"),
    (BBC + "news/business/rss.xml", "Business"),
    (BBC + "news/technology/rss.xml", "Technology"),
    (BBC + "news/health/rss.xml", "Health"),
    (BBC + "news/science_and_environment/rss.xml", "Science"),
    (BBC + "news/entertainment_and_arts/rss.xml", "Entertainment"),
    (BBC + "sport/rss.xml", "Sports"),
    ("https://pib.gov.in/RssMain.aspx?ModId=6&Lang=1&Regid=3", "Government"),
]

TOPICS = {
    "Monetary": "RBI,repo rate,inflation,interest rate,central bank,rupee",
    "Policy": "cabinet,bill,parliament,policy,ministry,scheme,assembly",
    "Tragedy": "killed,dies,dead,crash,flood,earthquake,fire,cyclone",
    "Movies": "film,movie,box office,actor,actress",
    "Music": "music,album,singer,concert,song",
}
STATES = ("Andhra Pradesh,Arunachal Pradesh,Assam,Bihar,Chhattisgarh,Goa,Gujarat,Haryana,"
          "Himachal Pradesh,Jharkhand,Karnataka,Kerala,Madhya Pradesh,Maharashtra,Manipur,"
          "Meghalaya,Mizoram,Nagaland,Odisha,Punjab,Rajasthan,Sikkim,Tamil Nadu,Telangana,"
          "Tripura,Uttar Pradesh,Uttarakhand,West Bengal,Andaman and Nicobar,Chandigarh,"
          "Dadra and Nagar Haveli,Delhi,Jammu and Kashmir,Ladakh,Lakshadweep,Puducherry")
COUNTRIES = ("India,China,Japan,Pakistan,Bangladesh,Sri Lanka,Nepal,Russia,Ukraine,France,"
             "Germany,UK,US,Canada,Brazil,Australia,Israel,Iran,Saudi Arabia,South Africa")

def found(words, text):
    return [w for w in words.split(",")
            if re.search(rf"\b{re.escape(w)}\b", text, 0 if w == "US" else re.I)]

path = pathlib.Path("news.json")
items = json.loads(path.read_text()) if path.exists() else {}

for url, default in FEEDS:
    entries = feedparser.parse(url).entries
    print(default, len(entries))
    for e in entries:
        link, title = e.get("link"), e.get("title")
        if not link or not title or link in items:
            continue
        text = title + " " + e.get("summary", "")
        date = e.get("published_parsed")
        items[link] = {
            "title": title,
            "topics": sorted({default} | {t for t, w in TOPICS.items() if found(w, text)}),
            "states": found(STATES, text),
            "countries": found(COUNTRIES, text),
            "time": calendar.timegm(date) if date else time.time(),
        }

newest = sorted(items.items(), key=lambda x: x[1]["time"], reverse=True)[:3000]
path.write_text(json.dumps(dict(newest)))
print(len(newest), "stories saved")