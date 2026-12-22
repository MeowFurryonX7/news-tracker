import html, json, re
from datetime import datetime, timedelta, timezone
import streamlit as st

NAME = "World's Dispatch"                  # change your brand name here
TAGLINE = "Every state. Every country. Every story."
SECTIONS = ["Top stories", "India", "States", "World", "Government", "Money", "Business",
            "Sports", "Cinema", "Music", "Entertainment", "Buzz", "Technology"]
IST = timezone(timedelta(hours=5, minutes=30))

st.set_page_config(page_title=NAME, page_icon="🌍", layout="wide")
st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Mukta:wght@400;600&family=Newsreader:wght@600;700&display=swap');
.stApp,header[data-testid="stHeader"]{background:#000;color:#fff}
.block-container{max-width:1100px;padding-top:3rem}
.mast{background:#000;color:#fff;padding:22px 0;border-bottom:6px solid #D71920}
.mast h1{font:700 clamp(2rem,6vw,3.6rem) Newsreader,serif;color:#fff;margin:0;padding:0}
.mast p{font-family:Mukta,sans-serif;margin:0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:0 28px}
.story{border-top:1px solid #7a1519;padding:14px 0;font-family:Mukta,sans-serif}
.story a{font:600 1.25rem/1.3 Newsreader,serif;color:#fff;text-decoration:none}
.story a:hover{color:#ff4d52;text-decoration:underline}
.story p{margin:6px 0;color:#fff}
.story small{color:#ff4d52}
.story img{width:100%;aspect-ratio:16/9;object-fit:cover;display:block;margin-bottom:8px}
.lead{grid-column:1/-1}
.lead img{max-height:420px}
.lead a{font-size:clamp(1.6rem,4vw,2.5rem)}
</style>""")
st.html(f"<div class='mast'><h1>{NAME}</h1><p>{TAGLINE}</p></div>")

with open("news.json") as f:
    items = json.load(f)

section = st.pills("Section", SECTIONS, default="Top stories", label_visibility="collapsed",
                   on_change=lambda: st.session_state.update(state="All states"))
left, right = st.columns(2)
states = sorted({s for i in items.values() for s in i["states"]})
state = left.selectbox("State", ["All states"] + states, key="state")
search = right.text_input("Search").lower()

pictured, plain = [], []
for link, i in sorted(items.items(), key=lambda x: x[1]["time"], reverse=True):
    if section not in (None, "Top stories") and section not in i["topics"]:
        continue
    if state != "All states" and state not in i["states"]:
        continue
    if re.search(r"[\u0900-\u0D7F]", i["title"]):  # skip Hindi and other Indian scripts
        continue
    if search not in i["title"].lower():
        continue
    when = datetime.fromtimestamp(i["time"], IST).strftime("%d %b, %H:%M")
    photo = ""
    lead = ""
    if i.get("image"):
        photo = f"<img src='{html.escape(i['image'])}' alt='' loading='lazy' referrerpolicy='no-referrer'>"
        lead = "" if pictured else " lead"
    (pictured if photo else plain).append(
        f"<div class='story{lead}'>{photo}<a href='{html.escape(link)}' target='_blank'>{html.escape(i['title'])}</a>"
        f"<p>{html.escape(i.get('summary', ''))}</p><small>{i.get('source', '')}, {when}</small></div>")
    if len(pictured) + len(plain) == 90:
        break

for block in (pictured, plain):
    if block:
        st.html("<div class='grid'>" + "".join(block) + "</div>")
if not pictured and not plain:
    st.info("No stories here yet. Try another section or state.")
