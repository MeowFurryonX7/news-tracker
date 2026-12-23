import html, json, re, threading, time, urllib.parse
from datetime import datetime, timedelta, timezone
import streamlit as st
import collector

NAME = "World's Dispatch"                  # change your brand name here
TAGLINE = "Global Facts. Delivered Daily."
FRONT = ["Top stories", "India", "States", "World", "Business", "Sports", "Entertainment"]
GROUPS = {  # these sit inside the drop-down menu
    "News and public affairs": ["Politics", "Government", "Crime", "Weather", "Environment"],
    "Money and work": ["Money", "Jobs", "Auto"],
    "Films and life": ["Cinema", "Music", "Buzz", "Lifestyle", "Travel"],
    "Knowledge": ["Technology", "Science", "Health", "Education"],
}
IST = timezone(timedelta(hours=5, minutes=30))

st.set_page_config(page_title=NAME, page_icon="🌍", layout="wide")
light = st.toggle("☀️ Light mode", value=st.query_params.get("theme") == "light")
st.query_params["theme"] = "light" if light else "dark"  # remembered when the page is reloaded
bg, text, card, line, bar, muted = (("#ffffff", "#111111", "#ffffff", "#dddddd", "#fdeaea", "#555555") if light
                                    else ("#000000", "#ffffff", "#111111", "#2c2c2c", "#2a0b0d", "#bbbbbb"))
colours = f":root{{--bg:{bg};--text:{text};--card:{card};--line:{line};--bar:{bar};--muted:{muted}}}"
st.html("<style>" + colours + """
@import url('https://fonts.googleapis.com/css2?family=Federo&family=Mukta+Malar:wght@400;600&family=Mukta:wght@400;600&family=Newsreader:wght@600;700&display=swap');
.stApp,header[data-testid="stHeader"]{background:var(--bg);color:var(--text)}
header[data-testid="stHeader"] *{color:var(--text)}
.stApp label p,.stApp h3,.stApp [data-testid="stCaptionContainer"] p{color:var(--text)}
.block-container{max-width:1200px;padding:3.5rem 1rem 2rem}
.mast{text-align:center}
.mast h1{font:400 clamp(1.7rem,8.4vw,4.8rem)/1.2 Federo,serif;text-transform:uppercase;white-space:nowrap;color:var(--text);margin:0;padding:0}
.mast p{font-family:Mukta,sans-serif;margin:0;color:#D71920}
.st-key-front{background:var(--bar);border-radius:10px;padding:4px}
.st-key-front div:has(>button){flex-wrap:wrap;justify-content:center;gap:2px;width:100%}
.stApp button[data-variant="pills"]{background:transparent;border:0;color:var(--text);margin:0}
.stApp button[data-variant="pills"] p{font:600 .95rem Mukta,sans-serif}
.stApp button[data-variant="pills"][data-selected="true"]{background:#D71920;color:#fff}
[data-testid="stPopover"] button,.st-key-state div[data-baseweb="select"]>div,.st-key-state [role="combobox"],.st-key-state input{
 background:var(--card)!important;color:var(--text)!important;border-color:var(--line)!important}
.st-key-state div{color:var(--text)}
[data-testid="stPopoverBody"],[role="listbox"],[role="option"]{background:var(--card)!important;color:var(--text)!important}
[data-testid="stPopoverBody"] p{color:var(--text)}
.stApp button[data-variant="pills"],[data-testid="stPopoverBody"] button[data-variant="pills"]{
 background:transparent!important;color:var(--text)!important;border:0!important}
.stApp button[data-variant="pills"][data-selected="true"],[data-testid="stPopoverBody"] button[data-variant="pills"][data-selected="true"]{
 background:#D71920!important;color:#fff!important}
button[data-variant="pills"] *{color:inherit!important}
.st-key-state div{background-color:var(--card)!important}
.st-key-state svg{color:var(--text)!important;fill:var(--text)}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:12px;
 overflow:hidden;font-family:Mukta,sans-serif;transition:transform .2s,box-shadow .2s,border-color .2s}
@media(hover:hover){.card:hover{border-color:#D71920;transform:translateY(-5px);box-shadow:0 10px 22px rgba(215,25,32,.25)}}
.card a.main{display:flex;flex-direction:column;flex:1;text-decoration:none;min-width:0}
 .card a.share{align-self:flex-end;display:flex;align-items:center;justify-content:center;width:26px;height:26px;
 margin:0 10px 8px;border-radius:50%;background:#128C4A;flex:0 0 auto}
.card a.share img{width:14px;height:14px;margin:0;aspect-ratio:1;filter:brightness(0) invert(1)}
.card img{display:block;width:100%;aspect-ratio:2/1;object-fit:cover}
.body{padding:10px 12px;min-width:0}
.body small{color:#D71920;display:block}
.body b,.body p{display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden}
.body b{font:600 1.08rem/1.35 Newsreader,'Mukta Malar',serif;color:var(--text);-webkit-line-clamp:3}
.body p{color:var(--muted);font-size:.9rem;line-height:1.45;margin:6px 0 0;-webkit-line-clamp:2}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){
 .grid{grid-template-columns:minmax(0,1fr);gap:10px}
 .card a.main{flex-direction:row;align-items:center}
 .card a.main img{width:112px;height:90px;flex:0 0 auto;margin-left:8px;border-radius:8px}
 .body{padding:8px 10px}.body b{font-size:.98rem}.body p{display:none}
 .stApp button[data-variant="pills"]{padding:4px 10px;min-height:32px}
}
[data-testid="stPopoverBody"]{border:1px solid var(--line)!important;border-top:3px solid #D71920!important;border-radius:14px!important}
[data-testid="stPopoverBody"] [data-testid="stWidgetLabel"]{width:100%;border-bottom:1px solid var(--line);padding-bottom:4px;margin-bottom:6px}
[data-testid="stPopoverBody"] [data-testid="stWidgetLabel"] p{color:#D71920;font:600 .8rem Mukta,sans-serif;text-transform:uppercase;letter-spacing:.08em}
[data-testid="stPopoverBody"] div:has(>button[data-variant="pills"]){gap:8px;flex-wrap:wrap}
[data-testid="stPopoverBody"] button[data-variant="pills"]{background:var(--bar)!important;border:1px solid var(--line)!important;
 border-radius:10px!important;padding:6px 14px;margin:0;transition:transform .2s,box-shadow .2s,border-color .2s}
@media(hover:hover){[data-testid="stPopoverBody"] button[data-variant="pills"]:hover{transform:translateY(-4px);
 border-color:#D71920!important;box-shadow:0 8px 16px rgba(215,25,32,.3)}}
[data-testid="stPopoverBody"] .stElementContainer,[data-testid="stPopoverBody"] .stButtonGroup{width:100%!important}
</style>""")
st.html(f"<div class='mast'><h1>{NAME}</h1><p>{TAGLINE}</p></div>")
st.iframe("""<body style='margin:0;text-align:center;color:#888;font:13px sans-serif'><span id='t'></span>
<script>
function tick(){document.getElementById('t').textContent=new Date().toLocaleString('en-IN',
{timeZone:'Asia/Kolkata',weekday:'long',day:'numeric',month:'long',year:'numeric',hour:'2-digit',minute:'2-digit',second:'2-digit'})+' IST'}
tick();setInterval(tick,1000)
</script></body>""", height=24)

TICKER = [("BSE:SENSEX", "Sensex"), ("OANDA:XAUUSD", "Gold $/oz"), ("OANDA:XAGUSD", "Silver $/oz"),
          ("OANDA:XPTUSD", "Platinum $/oz"), ("FX_IDC:USDINR", "US dollar ₹"), ("FX_IDC:EURINR", "Euro ₹"),
          ("FX_IDC:GBPINR", "Pound ₹"), ("FX_IDC:AEDINR", "Dirham ₹"), ("BSE:RELIANCE", "Reliance"),
          ("BSE:TCS", "TCS"), ("BSE:HDFCBANK", "HDFC Bank"), ("BSE:INFY", "Infosys"),
          ("FOREXCOM:SPXUSD", "S&P 500"), ("FOREXCOM:NSXUSD", "Nasdaq 100"), ("BITSTAMP:BTCUSD", "Bitcoin")]
settings = {"symbols": [{"proName": code, "title": name} for code, name in TICKER], "colorTheme": "light" if light else "dark",
            "isTransparent": True, "showSymbolLogo": False, "displayMode": "regular", "locale": "en"}
st.iframe("<div class='tradingview-widget-container'><div class='tradingview-widget-container__widget'></div>"
          "<script src='https://s3.tradingview.com/external-embedding/embed-widget-ticker-tape.js' async>"
          + json.dumps(settings) + "</script></div>", height=80)

@st.cache_resource
def store():  # shared by all visitors: saved news shows at once
    return {"items": collector.saved(), "checked": 0.0, "busy": False}

def refresh(box):  # runs quietly in the background
    try:
        box["items"] = collector.latest()
        box["checked"] = time.time()
    finally:
        box["busy"] = False

def load_news():
    box = store()
    if not box["busy"] and time.time() - box["checked"] > 60:
        box["busy"] = True
        threading.Thread(target=refresh, args=(box,), daemon=True).start()
    if not box["items"] and box["busy"]:
        time.sleep(8)  # only when nothing has been saved yet
    return dict(box["items"])

items = load_news()

st.session_state.setdefault("section", "Top stories")
st.session_state.setdefault("front", "Top stories")
MENU_KEYS = ["front"] + list(GROUPS)

def choose(key):  # one topic at a time, and reset the state
    picked = st.session_state[key]
    st.session_state["section"] = picked or "Top stories"
    for other in MENU_KEYS:
        if other != key:
            st.session_state[other] = None
    if not picked:
        st.session_state["front"] = "Top stories"
    st.session_state["state"] = "All states"

st.pills("Topics", FRONT, key="front", on_change=choose, args=("front",), label_visibility="collapsed")
section = st.session_state["section"]
row = st.container(horizontal=True)
with row.popover("☰ More topics" if section in FRONT else "☰ " + section):
    for group, topics in GROUPS.items():
        st.pills(group, topics, key=group, on_change=choose, args=(group,))

states = sorted({s for i in items.values() for s in i["states"]})
state = row.selectbox("State", ["All states"] + states, key="state", label_visibility="collapsed", width=240)

SKIP = set("the a an to of in on for and as at is are was with after over from by his her its says said "
           "live updates update news today watch video".split())
SAME = {"dies": "died", "death": "died", "dead": "died", "passes": "died"}

def words(title):  # the meaningful words of a headline
    found = set()
    for w in re.split(r"[\s\-–—:|,]+", title.lower()):
        w = w.strip(".;!?'\"‘’“”()").removesuffix("'s").removesuffix("’s")
        if w and w not in SKIP:
            found.add(SAME.get(w, w))
    return found

def repeated(new, seen):  # the same event worded a little differently
    for old in seen:
        shared = new & old
        if (len(shared) >= 0.45 * len(new | old)
                or (len(shared) >= 4 and len(shared) >= 0.5 * min(len(new), len(old)))
                or ("died" in shared and len(shared) >= 3)):  # two reports of one death
            return True
    return False

@st.fragment(run_every=20)
def show_stories():  # refreshes by itself every minute
    items = load_news()
    checked = store()["checked"]
    st.caption("Last checked " + datetime.fromtimestamp(checked, IST).strftime("%H:%M:%S") + " IST"
               if checked else "Showing saved news while fetching the latest…")
    tamil, pictured, plain = [], [], []
    seen = []  # headlines already shown; stories with pictures get first place
    for link, i in sorted(items.items(), key=lambda x: (bool(x[1].get("image")), x[1]["time"]), reverse=True):
        if len(seen) >= 150:
            break
        if section not in (None, "Top stories") and section not in i["topics"]:
            continue
        if state != "All states" and state not in i["states"]:
            continue
        is_tamil = i.get("lang") == "ta"
        if is_tamil and state != "Tamil Nadu":  # Tamil news appears only under Tamil Nadu
            continue
        if not is_tamil and re.search(r"[\u0900-\u0D7F]", i["title"]):  # otherwise English only
            continue
        key = words(i["title"])
        if repeated(key, seen):
            continue
        seen.append(key)
        when = datetime.fromtimestamp(i["time"], IST).strftime("%d %b, %H:%M")
        photo = ""
        if i.get("image"):
            photo = f"<img src='{html.escape(i['image'])}' alt='' loading='lazy' referrerpolicy='no-referrer'>"
        share = "https://wa.me/?text=" + urllib.parse.quote(i["title"] + " " + link)
        (tamil if is_tamil else pictured if photo else plain).append(
            f"<div class='card'><a class='main' href='{html.escape(link)}' target='_blank' rel='noopener'>{photo}"
            f"<div class='body'><small>{i.get('source', '')} · {when}</small>"
            f"<b>{html.escape(i['title'])}</b><p>{html.escape(i.get('summary', ''))}</p></div></a>"
            f"<a class='share' href='{html.escape(share)}' target='_blank' rel='noopener' title='Share on WhatsApp' aria-label='Share on WhatsApp'>"
            f"<img src='https://cdn.jsdelivr.net/npm/simple-icons@15.0.0/icons/whatsapp.svg' alt='WhatsApp'></a></div>")
    if tamil:
        st.subheader("Tamil news")
        st.html("<div class='grid'>" + "".join(tamil[:60]) + "</div>")
    stories = (pictured + plain)[:60]
    if stories and tamil:
        st.subheader("In English")
    if stories:
        st.html("<div class='grid'>" + "".join(stories) + "</div>")
    elif not tamil:
        st.info("No stories here yet. Try another section or state.")

show_stories()
