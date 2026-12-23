import html, json, re
from datetime import datetime, timedelta, timezone
import streamlit as st
import collector

NAME = "World's Dispatch"                  # change your brand name here
TAGLINE = "Global Facts. Delivered Daily."
MAIN = ["Top stories", "India", "States", "World", "Government", "Politics", "Money", "Business",
        "Sports", "Cinema", "Entertainment", "Technology"]
MORE = ["Music", "Buzz", "Health", "Science", "Education", "Jobs", "Weather", "Crime", "Environment",
        "Auto", "Travel", "Lifestyle"]
IST = timezone(timedelta(hours=5, minutes=30))

st.set_page_config(page_title=NAME, page_icon="🌍", layout="wide")
st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Federo&family=Mukta+Malar:wght@400;600&family=Mukta:wght@400;600&family=Newsreader:wght@600;700&display=swap');
.stApp,header[data-testid="stHeader"]{background:#000;color:#fff}
.block-container{max-width:1200px;padding:4rem 1rem 2rem}
.mast{text-align:center}
.mast h1{font:400 clamp(2.4rem,9vw,4.8rem)/1.15 Federo,serif;text-transform:uppercase;color:#fff;margin:0 0 6px;padding:0;letter-spacing:.01em}
.mast p{font-family:Mukta,sans-serif;margin:0;color:#ff4d52}
.st-key-main,.st-key-more{width:100%!important;background:#2a0b0d}
.st-key-main{border-radius:8px 8px 0 0;border-bottom:1px solid #5a1a1d;margin-bottom:-1rem}
.st-key-more{border-radius:0 0 8px 8px}
.st-key-main div,.st-key-more div{width:100%;max-width:100%}
.st-key-main div:has(>button),.st-key-more div:has(>button){display:flex;flex-wrap:wrap;gap:0}
.st-key-main button,.st-key-more button{flex:1 1 auto;justify-content:center;background:transparent;border:0;border-radius:0;color:#fff;margin:0;padding:9px 8px}
.st-key-main button div,.st-key-more button div{width:auto}
.st-key-main button p,.st-key-more button p{font:600 .98rem Mukta,sans-serif;white-space:nowrap}
.st-key-main button:hover,.st-key-more button:hover{color:#ff4d52}
button[data-testid="stBaseButton-pillsActive"]{background:#fff!important;color:#D71920!important}
.st-key-state div[data-baseweb="select"]>div,div[data-testid="stTextInput"] div[data-baseweb="input"]{
 background:#111;border:1px solid #333;border-radius:999px;font-size:.9rem}
div[data-testid="stTextInput"] input{background:transparent}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
a.card{display:flex;flex-direction:column;background:#111;border:1px solid #262626;border-radius:12px;
 overflow:hidden;text-decoration:none;font-family:Mukta,sans-serif}
a.card:hover{border-color:#D71920}
.card img{display:block;width:100%;aspect-ratio:2/1;object-fit:cover}
.body{padding:10px 12px}
.body small{color:#ff4d52;display:block}
.body b,.body p{display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden}
.body b{font:600 1.08rem/1.35 Newsreader,'Mukta Malar',serif;color:#fff;-webkit-line-clamp:3}
.body p{color:#bbb;font-size:.9rem;line-height:1.45;margin:6px 0 0;-webkit-line-clamp:2}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:600px){.grid{grid-template-columns:minmax(0,1fr)}}
</style>""")
st.html(f"<div class='mast'><h1>{NAME}</h1><p>{TAGLINE}</p></div>")
st.iframe("""<body style='margin:0;text-align:center;color:#ccc;font:14px sans-serif'><span id='t'></span>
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
settings = {"symbols": [{"proName": code, "title": name} for code, name in TICKER], "colorTheme": "dark",
            "isTransparent": True, "showSymbolLogo": False, "displayMode": "regular", "locale": "en"}
st.iframe("<div class='tradingview-widget-container'><div class='tradingview-widget-container__widget'></div>"
          "<script src='https://s3.tradingview.com/external-embedding/embed-widget-ticker-tape.js' async>"
          + json.dumps(settings) + "</script></div>", height=80)

@st.cache_data(ttl=60, show_spinner="Fetching the latest news...")
def load_news():  # reads the sources at most once a minute
    return collector.latest()

items = load_news()

st.session_state.setdefault("main", "Top stories")

def choose(other):  # one topic at a time, and reset the state
    st.session_state[other] = None
    st.session_state["state"] = "All states"

top = st.pills("Main topics", MAIN, key="main", on_change=choose, args=("more",), label_visibility="collapsed")
extra = st.pills("More topics", MORE, key="more", on_change=choose, args=("main",), label_visibility="collapsed")
section = top or extra

left, _ = st.columns([1, 3])
states = sorted({s for i in items.values() for s in i["states"]})
state = left.selectbox("State", ["All states"] + states, key="state", label_visibility="collapsed")

@st.fragment(run_every=60)
def show_stories():  # refreshes by itself every minute
    items = load_news()
    st.caption("Last checked " + datetime.now(IST).strftime("%H:%M:%S") + " IST")
    tamil, pictured, plain = [], [], []
    for link, i in sorted(items.items(), key=lambda x: x[1]["time"], reverse=True):
        if section not in (None, "Top stories") and section not in i["topics"]:
            continue
        if state != "All states" and state not in i["states"]:
            continue
        is_tamil = i.get("lang") == "ta"
        if is_tamil and state != "Tamil Nadu":  # Tamil news appears only under Tamil Nadu
            continue
        if not is_tamil and re.search(r"[\u0900-\u0D7F]", i["title"]):  # otherwise English only
            continue
        when = datetime.fromtimestamp(i["time"], IST).strftime("%d %b, %H:%M")
        photo = ""
        if i.get("image"):
            photo = f"<img src='{html.escape(i['image'])}' alt='' loading='lazy' referrerpolicy='no-referrer'>"
        (tamil if is_tamil else pictured if photo else plain).append(
            f"<a class='card' href='{html.escape(link)}' target='_blank' rel='noopener'>{photo}"
            f"<div class='body'><small>{i.get('source', '')} · {when}</small>"
            f"<b>{html.escape(i['title'])}</b><p>{html.escape(i.get('summary', ''))}</p></div></a>")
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
