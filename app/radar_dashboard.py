"""Radar national des arnaques - tableau de bord pour l'ANC (Streamlit).

    python -m hubi dashboard   (or: make dashboard)

Shows ONLY aggregates of at least 3 reports. Starts with SYNTHETIC demo data
if the database is empty.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from hubi.core.explain import CATEGORY_NAME  # noqa: E402
from hubi.radar import store  # noqa: E402
from hubi.radar.demo_data import ensure_demo  # noqa: E402

st.set_page_config(page_title="Hubi – Radar national des arnaques", page_icon="📡", layout="wide")

LANG_NAME = {"so": "somali", "fr": "français", "ar": "arabe", "en": "anglais"}


def cat_fr(c: str) -> str:
    return CATEGORY_NAME.get(c, {}).get("fr", c)


total = ensure_demo()
with store.connect() as con:
    synthetic_share = con.execute("SELECT AVG(synthetic) FROM events").fetchone()[0] or 0

st.title("📡 Radar national des arnaques — Hubi")
st.caption(f"Base : `{store.db_path()}` · {total} signalements anonymisés · "
           f"seuls les groupes d'au moins {store.MIN_GROUP} signalements sont affichés.")
if synthetic_share > 0:
    st.warning(f"⚠️ {synthetic_share:.0%} des événements sont des **données de démonstration SYNTHÉTIQUES** "
               "(générées avec une graine fixe). Elles ne décrivent pas la situation réelle à Djibouti.")

cat = pd.DataFrame(store.by_category(), columns=["catégorie", "signalements", "score moyen"])
lang = pd.DataFrame(store.by_lang(), columns=["langue", "signalements"])
chan = pd.DataFrame(store.by_channel(), columns=["canal", "signalements"])
daily = pd.DataFrame(store.by_category_day(), columns=["jour", "catégorie", "signalements"])
doms = pd.DataFrame(store.top_domains(15), columns=["domaine", "signalements", "dernier jour"])
tr = pd.DataFrame(store.trends())

c1, c2, c3, c4 = st.columns(4)
c1.metric("Arnaques signalées", int(cat["signalements"].sum()) if not cat.empty else 0)
c2.metric("Catégorie n° 1", cat_fr(cat.iloc[0]["catégorie"]) if not cat.empty else "—")
c3.metric("Langue n° 1", LANG_NAME.get(lang.iloc[0]["langue"], "—") if not lang.empty else "—")
c4.metric("Domaines suspects distincts", len(doms))

st.subheader("Arnaques par jour et par catégorie")
if not daily.empty:
    daily["catégorie"] = daily["catégorie"].map(cat_fr)
    pivot = daily.pivot_table(index="jour", columns="catégorie", values="signalements", fill_value=0)
    st.area_chart(pivot)
else:
    st.info("Pas encore assez de signalements.")

left, right = st.columns(2)
with left:
    st.subheader("Par catégorie")
    if not cat.empty:
        cat["catégorie"] = cat["catégorie"].map(cat_fr)
        st.bar_chart(cat.set_index("catégorie")["signalements"], horizontal=True)
with right:
    st.subheader("Par langue")
    if not lang.empty:
        lang["langue"] = lang["langue"].map(lambda l: LANG_NAME.get(l, l))
        st.bar_chart(lang.set_index("langue")["signalements"])
    st.subheader("Par canal")
    if not chan.empty:
        st.dataframe(chan, hide_index=True, use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Domaines les plus signalés")
    st.caption("Domaine enregistré normalisé (sans chemin ni paramètres). À transmettre aux registres / opérateurs pour blocage.")
    st.dataframe(doms, hide_index=True, use_container_width=True)
with right:
    st.subheader("Tendances (7 derniers jours vs 7 jours précédents)")
    if not tr.empty:
        tr["category"] = tr["category"].map(cat_fr)
        tr.columns = ["catégorie", "7 derniers jours", "7 jours précédents", "évolution %"]
        st.dataframe(tr, hide_index=True, use_container_width=True)
        rising = tr.dropna(subset=["évolution %"]).sort_values("évolution %", ascending=False)
        if not rising.empty and rising.iloc[0]["évolution %"] > 30:
            st.error(f"📈 Alerte : « {rising.iloc[0]['catégorie']} » en hausse de {rising.iloc[0]['évolution %']:.0f} %.")

st.divider()
st.download_button("⬇️ Export CSV agrégé pour l'ANC", store.export_csv(), file_name="hubi_radar_agregats.csv",
                   mime="text/csv")
st.caption("Aucun message brut n'est conservé. Champs stockés : catégorie, langue, canal, heure arrondie, "
           "niveau et score de risque, domaine suspect normalisé. Voir docs/privacy.md.")
