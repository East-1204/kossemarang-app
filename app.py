import os
import sys

import streamlit as st

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.kos_data import KOS_LIST
from utils.booking_manager import init_booking_session
from utils.format_helpers import safe
from utils.i18n import t
from utils.ui_components import (
    display_tiket_card,
    load_css,
    render_floating_chat,
    render_footer,
    render_hero,
    render_navbar,
    render_stats_bar,
    render_topbar,
)

st.set_page_config(
    page_title="KosSemarang.id - Cari Kos Terbaik",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="collapsed",
)

load_css()
init_booking_session()

render_topbar()
render_navbar("beranda")
render_hero()

st.markdown('<div class="search-card-wrap"><div class="search-card">', unsafe_allow_html=True)

tab_labels = {
    "id": ["🏠 Cari Kos", "🗺️ Lihat Peta", "🤖 Tanya AI"],
    "en": ["🏠 Find Kos", "🗺️ View Map", "🤖 Ask AI"],
}
tabs = tab_labels.get(st.session_state.get("lang", "id"), tab_labels["id"])

tab = st.radio("Mode", tabs, horizontal=True, label_visibility="collapsed", key="home_tab")

if tab == tabs[0]:
    c1, c2, c3, c4 = st.columns([3, 2, 2, 1.2])
    with c1:
        st.markdown(f'<div class="search-label">{t("search_location")}</div>', unsafe_allow_html=True)
        keyword = st.text_input("lokasi", placeholder="Tembalang, Banyumanik, UNDIP...", label_visibility="collapsed", key="home_kw")
    with c2:
        st.markdown(f'<div class="search-label">{t("search_type")}</div>', unsafe_allow_html=True)
        tipe_opts = [t("all_types"), "Putra", "Putri", "Campur"] if st.session_state.get("lang") == "id" else [t("all_types"), "Male", "Female", "Mixed"]
        tipe_filter = st.selectbox("tipe", tipe_opts, label_visibility="collapsed", key="home_tipe")
    with c3:
        st.markdown(f'<div class="search-label">{t("search_budget")}</div>', unsafe_allow_html=True)
        budget = st.selectbox("budget", [t("all_budget"), "≤ Rp 700.000", "Rp 700.000 – 1.000.000", "≥ Rp 1.000.000"], label_visibility="collapsed", key="home_budget")
    with c4:
        st.markdown('<div class="search-label">&nbsp;</div>', unsafe_allow_html=True)
        if st.button(t("search_btn"), use_container_width=True, type="primary"):
            st.session_state.search_keyword = keyword
            st.session_state.search_tipe = tipe_filter
            st.session_state.search_budget = budget
            st.switch_page("pages/1_Cari_Kos.py")

    st.markdown(f"""
    <div class="popular-tags">
        <span class="popular-label">{t('popular')}</span>
        <span class="tag-chip">Tembalang</span>
        <span class="tag-chip">Banyumanik</span>
        <span class="tag-chip">Kos Putri</span>
        <span class="tag-chip">Kos Putra</span>
    </div>""", unsafe_allow_html=True)

elif tab == tabs[1]:
    st.info("🗺️ " + ("Lihat kos berdasarkan lokasi" if st.session_state.get("lang", "id") == "id" else "View boarding houses by location"))
    if st.button("→ " + t("nav_map")):
        st.switch_page("pages/2_Peta_Lokasi.py")
else:
    st.info("🤖 Kosi — " + ("asisten AI rekomendasi kos" if st.session_state.get("lang", "id") == "id" else "AI assistant for kos recommendations"))
    if st.button("→ " + t("nav_chat")):
        st.switch_page("pages/3_Tanya_Kosi.py")

st.markdown("</div></div>", unsafe_allow_html=True)

render_stats_bar()

promo_kos = [k for k in KOS_LIST if k.get("promo")][:4]
st.markdown(f"""
<div class="promo-section">
    <div class="promo-title">🔥 {t('promo_title')}</div>
    <div class="promo-sub">{t('promo_sub')}</div>
</div>""", unsafe_allow_html=True)

cols = st.columns(4)
for idx, kos in enumerate(promo_kos):
    with cols[idx]:
        display_tiket_card(kos)
        if st.button(t("book_now"), key=f"promo_{kos['id']}", use_container_width=True):
            st.session_state.selected_kos = kos
            st.switch_page("pages/02_Detail_Kos.py")

st.markdown(f'<div class="section-title" style="margin-top:28px;">{t("all_kos")}</div>', unsafe_allow_html=True)

cols2 = st.columns(4)
for idx, kos in enumerate(KOS_LIST):
    with cols2[idx % 4]:
        display_tiket_card(kos)
        if st.button(t("view_detail"), key=f"home_{kos['id']}", use_container_width=True):
            st.session_state.selected_kos = kos
            st.switch_page("pages/02_Detail_Kos.py")

render_footer()
render_floating_chat()
