import html, json, re
from datetime import datetime, timedelta, timezone
import streamlit as st

NAME = "World's Dispatch"                  # change your brand name here
TAGLINE = "Global Facts. Delivered Daily."
SECTIONS = ["Top stories", "India", "States", "World", "Government", "Money", "Business",
            "Sports", "Cinema", "Music", "Entertainment", "Buzz", "Technology",
            "Health", "Science", "Education", "Jobs", "Weather", "Crime", "Environment"]
IST = timezone(timedelta(hours=5, minutes=30))

st.set_page_config(page_title=NAME, page_icon="🌍", layout="wide")
st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Mukta:wght@400;600&family=Newsreader:wght@600;700&display=swap');
.stApp,header[data-testid="stHeader"]{background:#000;color:#fff}
.block-container{max-width:1600px;padding:2.2rem 1rem 1rem}
.mast{text-align:center;padding:0 0 4px;border-bottom:3px solid #D71920}
.mast h1{font:700 clamp(1.8rem,6vw,2.6rem) Newsreader,serif;color:#fff;margin:0;padding:0}
.mast p{font-family:Mukta,sans-serif;margin:0;color:#ff4d52}
.st-key-main{background:#2a0b0d;padding:0 8px;border-radius:6px}
.st-key-more{border-bottom:1px solid #333;padding:0 8px 6px}
div[data-testid="stButtonGroup"] div:has(>button){flex-wrap:wrap;gap:0}
div[data-testid="stButtonGroup"] button{background:transparent;border:0;border-radius:0;color:#fff;margin:0;padding:8px 12px}
div[data-testid="stButtonGroup"] button p{font:600 1rem Mukta,sans-serif}
.st-key-more button p{font-weight:400;font-size:.9rem}
div[data-testid="stButtonGroup"] button:hover{color:#ff4d52}
button[data-testid="stBaseButton-pillsActive"]{background:#fff!important;color:#D71920!important}
.st-key-state div[data-baseweb="select"]>div,div[data-testid="stTextInput"] div[data-baseweb="input"]{
 background:#111;border:1px solid #333;border-radius:999px;font-size:.9rem}
div[data-testid="stTextInput"] input{background:transparent}
@media(max-width:640px){.st-key-layout [data-testid="stColumn"]:nth-of-type(2){order:-1}}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:10px}
a.story{display:flex;gap:12px;align-items:center;min-height:104px;box-sizing:border-box;padding:8px;background:#111;
 border:1px solid #262626;border-radius:12px;text-decoration:none;font-family:Mukta,sans-serif}
a.story:hover{border-color:#D71920}
.story img{width:128px;height:86px;flex:0 0 auto;object-fit:cover;border-radius:8px}
.text{display:flex;flex-direction:column;gap:3px;min-width:0}
.text small{color:#ff4d52}
.text b,.text span{display:-webkit-box;-webkit-box-orient:vertical;overflow:hidden}
.text b{font:600 1.02rem/1.3 Newsreader,serif;color:#fff;-webkit-line-clamp:3}
.text span{display:none;color:#c4c4c4;line-height:1.4;-webkit-line-clamp:2}
a.lead{grid-column:1/-1;padding:10px}
.lead img{width:40%;height:190px}
.lead b{font-size:1.5rem}
.lead span{display:-webkit-box}
@media(max-width:640px){.story img{width:100px;height:76px}.lead img{height:130px}.lead b{font-size:1.1rem}.lead span{display:none}}
</style>""")
st.html(f"<div class='mast'><h1>{NAME}</h1><p>{TAGLINE}</p></div>")

with open("news.json") as f:
    items = json.load(f)

MAIN = ["Top stories", "India", "States", "World", "Government", "Money", "Business",
        "Sports", "Cinema", "Entertainment", "Technology"]
MORE = [x for x in SECTIONS if x not in MAIN]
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

pictured, plain = [], []
for link, i in sorted(items.items(), key=lambda x: x[1]["time"], reverse=True):
    if section not in (None, "Top stories") and section not in i["topics"]:
        continue
    if state != "All states" and state not in i["states"]:
        continue
    if re.search(r"[\u0900-\u0D7F]", i["title"]):  # skip Hindi and other Indian scripts
        continue
    when = datetime.fromtimestamp(i["time"], IST).strftime("%d %b, %H:%M")
    photo = ""
    if i.get("image"):
        photo = f"<img src='{html.escape(i['image'])}' alt='' loading='lazy' referrerpolicy='no-referrer'>"
    (pictured if photo else plain).append(
        f"<a class='story' href='{html.escape(link)}' target='_blank' rel='noopener'>{photo}"
        f"<span class='text'><small>{i.get('source', '')} · {when}</small>"
        f"<b>{html.escape(i['title'])}</b><span>{html.escape(i.get('summary', ''))}</span></span></a>")
    if len(pictured) + len(plain) == 90:
        break

def market(tabs, height=460):  # free live widget from TradingView
    settings = {"colorTheme": "dark", "isTransparent": True, "showChart": False, "showSymbolLogo": False,
                "locale": "en", "width": "100%", "height": height,
                "tabs": [{"title": t, "symbols": [{"s": code, "d": name} for code, name in rows]}
                         for t, rows in tabs.items()]}
    st.iframe(
        "<div class='tradingview-widget-container'><div class='tradingview-widget-container__widget'></div>"
        "<script src='https://s3.tradingview.com/external-embedding/embed-widget-market-overview.js' async>"
        + json.dumps(settings) + "</script></div>", height=height + 20)

with st.container(key="layout"):
    stocks, news, rates = st.columns([1.1, 3, 1.1])

with stocks:
    st.markdown("**Stock markets**")
    market({"India": [("BSE:SENSEX", "Sensex"), ("BSE:RELIANCE", "Reliance"), ("BSE:TCS", "TCS"),
                      ("BSE:HDFCBANK", "HDFC Bank"), ("BSE:INFY", "Infosys"), ("BSE:SBIN", "SBI")],
            "World": [("FOREXCOM:SPXUSD", "S&P 500"), ("FOREXCOM:NSXUSD", "Nasdaq 100"),
                      ("FOREXCOM:DJI", "Dow Jones"), ("BITSTAMP:BTCUSD", "Bitcoin")]})

with rates:
    st.markdown("**Metals and currency**")
    market({"Metals": [("OANDA:XAUUSD", "Gold $/oz"), ("OANDA:XAGUSD", "Silver $/oz"),
                       ("OANDA:XPTUSD", "Platinum $/oz")],
            "Rupee": [("FX_IDC:USDINR", "US dollar"), ("FX_IDC:EURINR", "Euro"), ("FX_IDC:GBPINR", "Pound"),
                      ("FX_IDC:AEDINR", "UAE dirham"), ("FX_IDC:SGDINR", "Singapore dollar"),
                      ("FX_IDC:JPYINR", "Japanese yen")]})

stories = (pictured + plain)[:60]
with news:
    if stories:
        stories[0] = stories[0].replace("class='story'", "class='story lead'", 1)
        st.html("<div class='grid'>" + "".join(stories) + "</div>")
    else:
        st.info("No stories here yet. Try another section or state.")
