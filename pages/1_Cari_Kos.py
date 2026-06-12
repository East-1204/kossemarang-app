import os
import sys
from datetime import date, timedelta

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.kos_data import AREAS, KOS_LIST
from utils.booking_manager import init_booking_session
from utils.i18n import t
from utils.ui_components import (
    display_tiket_card,
    load_css,
    render_footer,
    render_navbar,
    render_page_header,
    render_topbar,
)

st.set_page_config(page_title="Cari Kos - KosSemarang.id", page_icon="🔍", layout="wide", initial_sidebar_state="collapsed")

load_css()
init_booking_session()
render_topbar()
render_navbar("cari")

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

lang = st.session_state.get("lang", "id")
header_title = "Cari Kos di Semarang" if lang == "id" else "Find Boarding Houses in Semarang"
header_sub = (
    f"{len(KOS_LIST)} kos tersedia di {len(AREAS)} area — filter sesuai kebutuhan kamu"
    if lang == "id"
    else f"{len(KOS_LIST)} properties in {len(AREAS)} areas — filter to your needs"
)

render_page_header(header_title, header_sub, icon="🔍", badge=f"{len(KOS_LIST)} kos")

default_kw = st.session_state.get("search_keyword", "")
default_tipe = st.session_state.get("search_tipe", t("all_types"))
default_budget = st.session_state.get("search_budget", t("all_budget"))

all_area = "Semua Area" if lang == "id" else "All Areas"
sort_opts = (
    ["Rating Tertinggi", "Harga Terendah", "Harga Tertinggi"]
    if lang == "id"
    else ["Highest Rating", "Lowest Price", "Highest Price"]
)

col1, col2, col3, col4, col5 = st.columns([3, 1.5, 1.5, 1.5, 1.5])
with col1:
    keyword = st.text_input("Cari", placeholder="Nama kos / alamat / area...", value=default_kw, key="cari_kw")
with col2:
    area_filter = st.selectbox("Area", [all_area] + AREAS, key="cari_area")
with col3:
    tipe_opts = [t("all_types"), "Putra", "Putri", "Campur"]
    tipe_filter = st.selectbox("Tipe", tipe_opts, index=tipe_opts.index(default_tipe) if default_tipe in tipe_opts else 0, key="cari_tipe")
with col4:
    budget_opts = [t("all_budget"), "≤ Rp 700.000", "Rp 700.000 – 1.000.000", "≥ Rp 1.000.000"]
    budget = st.selectbox("Budget", budget_opts, index=budget_opts.index(default_budget) if default_budget in budget_opts else 0, key="cari_budget")
with col5:
    sort_by = st.selectbox("Urutkan" if lang == "id" else "Sort", sort_opts)

filtered = KOS_LIST
kw = keyword.lower() if keyword else ""
if kw:
    filtered = [k for k in filtered if kw in k["nama"].lower() or kw in k["alamat"].lower() or kw in k.get("area", "").lower()]
if area_filter != all_area:
    filtered = [k for k in filtered if k.get("area") == area_filter]
if tipe_filter != t("all_types"):
    filtered = [k for k in filtered if k["tipe"] == tipe_filter]
if budget == "≤ Rp 700.000":
    filtered = [k for k in filtered if k["harga"] <= 700000]
elif budget == "Rp 700.000 – 1.000.000":
    filtered = [k for k in filtered if 700000 < k["harga"] <= 1000000]
elif budget == "≥ Rp 1.000.000":
    filtered = [k for k in filtered if k["harga"] > 1000000]

if sort_by in ("Rating Tertinggi", "Highest Rating"):
    filtered.sort(key=lambda x: float(x["rating"]), reverse=True)
elif sort_by in ("Harga Terendah", "Lowest Price"):
    filtered.sort(key=lambda x: x["harga"])
elif sort_by in ("Harga Tertinggi", "Highest Price"):
    filtered.sort(key=lambda x: x["harga"], reverse=True)

found_label = "Ditemukan" if lang == "id" else "Found"
kos_label = "kos" if lang == "id" else "properties"
st.markdown(f"<p style='color:#8B8B8B;font-size:13px;margin:12px 0;'>{found_label} <b style='color:#0064D2;'>{len(filtered)}</b> {kos_label}</p>", unsafe_allow_html=True)

if not filtered:
    st.info("Kos tidak ditemukan." if lang == "id" else "No properties found. Try changing filters.")
else:
    cols = st.columns(4)
    for idx, kos in enumerate(filtered):
        with cols[idx % 4]:
            display_tiket_card(kos)
            if st.button(t("view_detail"), key=f"cari_{kos['id']}", use_container_width=True):
                st.session_state.selected_kos = kos
                st.switch_page("pages/02_Detail_Kos.py")

render_footer()
