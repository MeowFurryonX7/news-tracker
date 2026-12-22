import json
from datetime import datetime, timedelta, timezone
import streamlit as st

IST = timezone(timedelta(hours=5, minutes=30))
st.title("My News")
with open("news.json") as f:
    items = json.load(f)

picks = {}
for key in ["topics", "countries", "states"]:
    options = sorted({v for i in items.values() for v in i[key]})
    picks[key] = st.sidebar.multiselect(key.title(), options)
search = st.sidebar.text_input("Search").lower()

shown = 0
for link, i in items.items():
    ok = all(not p or set(p) & set(i[k]) for k, p in picks.items())
    if ok and search in i["title"].lower():
        st.markdown(f"**[{i['title']}]({link})**")
        when = datetime.fromtimestamp(i["time"], IST).strftime("%d %b, %H:%M")
        st.caption(" · ".join([when] + i["topics"]))
        shown += 1
    if shown == 100:
        break