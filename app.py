import html, json, re
from datetime import datetime, timedelta, timezone
import streamlit as st

NAME = "World's Dispatch"                  # change your brand name here
TAGLINE = "Every state. Every story."
SECTIONS = ["Top stories", "India", "States", "World", "Government", "Money", "Business",
            "Sports", "Cinema", "Music", "Entertainment", "Buzz", "Technology",
            "Health", "Science", "Education", "Jobs", "Weather", "Crime", "Environment"]
IST = timezone(timedelta(hours=5, minutes=30))

st.set_page_config(page_title=NAME, page_icon="🌍", layout="wide")
st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=Mukta:wght@400;600&family=Newsreader:wght@600;700&display=swap');
.stApp,header[data-testid="stHeader"]{background:#000;color:#fff}
.block-container{max-width:1140px;padding:3rem 1rem}
.mast{text-align:center;padding:12px 0 16px;border-bottom:3px solid #D71920}
.mast h1{font:700 clamp(2rem,7vw,3.8rem) Newsreader,serif;color:#fff;margin:0;padding:0}
.mast p{font-family:Mukta,sans-serif;margin:0;color:#ff4d52}
div[data-testid="stButtonGroup"] div:has(>button){flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;padding-bottom:6px}
div[data-testid="stButtonGroup"] button{flex:0 0 auto}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:18px;margin-bottom:10px}
a.story{display:flex;flex-direction:column;background:#111;border:1px solid #262626;border-radius:16px;
 overflow:hidden;text-decoration:none;font-family:Mukta,sans-serif;transition:transform .2s,border-color .2s}
a.story:hover{transform:translateY(-4px);border-color:#D71920}
.story img{width:100%;aspect-ratio:16/9;object-fit:cover}
.text{display:flex;flex-direction:column;gap:6px;padding:14px 16px}
.text b{font:600 1.2rem/1.3 Newsreader,serif;color:#fff}
.text span{color:#c4c4c4;font-size:.95rem;line-height:1.45}
.text small{color:#ff4d52}
@media(min-width:760px){
 a.lead{grid-column:1/-1;flex-direction:row}
 .lead img{width:58%}
 .lead .text{justify-content:center;padding:28px}
 .lead b{font-size:2.1rem}
}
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
        f"<a class='story{lead}' href='{html.escape(link)}' target='_blank' rel='noopener'>{photo}"
        f"<span class='text'><small>{i.get('source', '')} · {when}</small>"
        f"<b>{html.escape(i['title'])}</b><span>{html.escape(i.get('summary', ''))}</span></span></a>")
    if len(pictured) + len(plain) == 90:
        break

for block in (pictured, plain):
    if block:
        st.html("<div class='grid'>" + "".join(block) + "</div>")
if not pictured and not plain:
    st.info("No stories here yet. Try another section or state.")
