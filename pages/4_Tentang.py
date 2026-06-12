import os
import sys

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.ui_components import load_css, render_footer, render_navbar, render_page_header, render_topbar

st.set_page_config(page_title="Tentang - KosSemarang.id", page_icon="ℹ️", layout="wide", initial_sidebar_state="collapsed")

load_css()
render_topbar()
render_navbar("tentang")

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
render_page_header("Tentang KosSemarang.id", "Platform booking kos terpercaya #1 di Semarang", icon="ℹ️")

st.markdown("""
<div style="background:white;border-radius:16px;padding:32px;border:1px solid #E2E8F0;line-height:1.8;">
    <p style="font-size:15px;color:#374151;">
        <b>KosSemarang.id</b> adalah platform digital yang membantu mahasiswa, pekerja, dan masyarakat
        menemukan kos terbaik di Semarang dengan mudah, aman, dan transparan.
    </p>
    <p style="font-size:14px;color:#6B7280;">
        Kami hadir dengan misi menyederhanakan proses pencarian dan booking kos —
        dari browsing, booking, hingga pembayaran via QR Code, semuanya dalam satu platform.
    </p>
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin-top:24px;">
        <div style="text-align:center;padding:20px;background:#F8FAFD;border-radius:12px;">
            <div style="font-size:28px;font-weight:800;color:#1A6FE8;">8+</div>
            <div style="font-size:12px;color:#6B7280;">Kos Terverifikasi</div>
        </div>
        <div style="text-align:center;padding:20px;background:#F8FAFD;border-radius:12px;">
            <div style="font-size:28px;font-weight:800;color:#1A6FE8;">2.500+</div>
            <div style="font-size:12px;color:#6B7280;">Pengguna Aktif</div>
        </div>
        <div style="text-align:center;padding:20px;background:#F8FAFD;border-radius:12px;">
            <div style="font-size:28px;font-weight:800;color:#1A6FE8;">10</div>
            <div style="font-size:12px;color:#6B7280;">Kecamatan</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

render_footer()
