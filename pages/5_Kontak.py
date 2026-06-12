import os
import sys

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.ui_components import load_css, render_footer, render_navbar, render_page_header, render_topbar

st.set_page_config(page_title="Kontak - KosSemarang.id", page_icon="📞", layout="wide", initial_sidebar_state="collapsed")

load_css()
render_topbar()
render_navbar("kontak")

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
render_page_header("Hubungi Kami", "Tim support siap membantu kapan saja", icon="📞")

c1, c2 = st.columns(2)
with c1:
    st.markdown("""
    <div style="background:white;border-radius:16px;padding:28px;border:1px solid #E2E8F0;">
        <h3 style="color:#1A202C;margin:0 0 16px 0;">Informasi Kontak</h3>
        <div style="font-size:14px;color:#374151;line-height:2.2;">
            📍 Jl. Pandanaran No. 1, Semarang Tengah<br>
            📞 (024) 1234-567<br>
            📱 WhatsApp: 0812-3456-7890<br>
            📧 info@kossemarang.id<br>
            🕐 Senin – Sabtu, 08:00 – 20:00 WIB
        </div>
    </div>
    """, unsafe_allow_html=True)

with c2:
    with st.form("contact_form"):
        st.text_input("Nama", placeholder="Nama lengkap")
        st.text_input("Email", placeholder="email@example.com")
        st.text_area("Pesan", placeholder="Tulis pesan kamu...")
        if st.form_submit_button("Kirim Pesan", use_container_width=True, type="primary"):
            st.success("✅ Pesan terkirim! Tim kami akan segera menghubungi kamu.")

render_footer()
