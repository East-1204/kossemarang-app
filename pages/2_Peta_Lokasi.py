import os
import sys

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.kos_data import KOS_LIST
from utils.ui_components import load_css, render_footer, render_navbar, render_page_header, render_topbar

st.set_page_config(page_title="Peta Lokasi - KosSemarang.id", page_icon="🗺️", layout="wide", initial_sidebar_state="collapsed")

load_css()
render_topbar()
render_navbar("peta")

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
render_page_header("Peta Lokasi Kos", "Temukan kos berdasarkan area di Semarang", icon="🗺️")

areas = {}
for kos in KOS_LIST:
    areas.setdefault(kos.get("area", "Semarang"), []).append(kos)

for area, kos_list in areas.items():
    st.markdown(f"#### 📍 {area}")
    for kos in kos_list:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"""
            <div class="kos-card" style="padding:14px 18px;">
                <div style="display:flex;align-items:center;gap:12px;">
                    <img src="{kos['gambar_url']}" style="width:64px;height:48px;object-fit:cover;border-radius:6px;" />
                    <div>
                        <div class="kos-name">{kos['nama']}</div>
                        <div class="kos-address">📍 {kos['alamat']}</div>
                        <span class="kos-badge">{kos['tipe']}</span>
                        <span class="rating-star">★ {kos['rating']}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
            if st.button("Detail", key=f"peta_{kos['id']}", use_container_width=True):
                st.session_state.selected_kos = kos
                st.switch_page("pages/02_Detail_Kos.py")

render_footer()
