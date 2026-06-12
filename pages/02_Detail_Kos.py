import os
import sys
import time
from datetime import date, timedelta

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.kos_data import FASILITAS_ICONS
from utils.booking_manager import create_booking, init_booking_session
from utils.format_helpers import format_rupiah, safe
from utils.i18n import t
from utils.ui_components import (
    load_css,
    render_booking_stepper,
    render_footer,
    render_navbar,
    render_topbar,
)

st.set_page_config(page_title="Detail Kos - KosSemarang.id", page_icon="📋", layout="wide", initial_sidebar_state="collapsed")

load_css()
init_booking_session()
render_topbar()
render_navbar("cari")

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

if "selected_kos" not in st.session_state or st.session_state.selected_kos is None:
    st.error("Belum ada kos yang dipilih." if st.session_state.get("lang", "id") == "id" else "No property selected.")
    if st.button("← " + t("nav_home")):
        st.switch_page("app.py")
    st.stop()

kos = st.session_state.selected_kos
img_url = safe(kos.get("gambar_url", "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=600&q=80"))
harga_asli = kos.get("harga_asli", kos["harga"])
nama = safe(kos["nama"])
area = safe(kos.get("area", "Semarang"))
deskripsi = safe(kos["deskripsi"])
alamat = safe(kos["alamat"])
jarak = safe(kos["jarak_kampus"])

render_booking_stepper(step=1)

st.html(f"""
<div class="detail-gallery">
    <img src="{img_url}" class="detail-gallery-main" alt="{nama}"/>
    <img src="{img_url}" class="detail-gallery-sub" alt="{nama}"/>
    <div class="detail-gallery-sub-wrap">
        <img src="{img_url}" class="detail-gallery-sub" alt="{nama}"/>
        <span class="detail-gallery-btn">📷 {t('view_photos')}</span>
    </div>
</div>
""")

sisa_html = (
    f'<span class="detail-sisa">⚠ {t("rooms_left", n=kos["tersedia"])}</span>'
    if kos["tersedia"] <= 2 else ""
)

st.html(f"""
<div class="detail-header">
    <div class="detail-badges">
        <span class="kos-badge">Kos {safe(kos['tipe'])}</span>
        <span class="rating-star">★ {kos['rating']}/5</span>
        {sisa_html}
    </div>
    <h2 class="detail-title">{nama}</h2>
    <p class="detail-loc">📍 {area}, Semarang · {jarak}</p>
    <p class="detail-desc">{deskripsi}</p>
</div>
""")

tab1, tab2, tab3 = st.tabs([t("tab_info"), t("tab_facilities"), t("tab_location")])

with tab1:
    st.html(f"""
    <div class="detail-info-card">
        <p>{deskripsi}</p>
        <div class="detail-info-list">
            📞 {t('contact')}: {safe(kos['kontak'])}<br>
            👤 {t('type')}: Kos {safe(kos['tipe'])}<br>
            ⭐ {t('rating')}: {kos['rating']}/5 ({kos['ulasan']} {t('reviews')})
        </div>
    </div>
    """)

with tab2:
    fasilitas_items = "".join([
        f'<div class="detail-fac-item">{FASILITAS_ICONS.get(f, "•")} {safe(f)}</div>'
        for f in kos["fasilitas"]
    ])
    st.html(f'<div class="detail-fac-grid">{fasilitas_items}</div>')

with tab3:
    st.markdown(f"📍 **{kos['alamat']}**")
    st.caption(f"Koordinat: {kos['koordinat']['lat']}, {kos['koordinat']['lon']}")

col_form, col_price = st.columns([1.6, 1], gap="large")

with col_price:
    st.html(f"""
    <div class="detail-price-card">
        <div class="detail-price-label">{t('from_price')}</div>
        <div class="detail-price-old">{format_rupiah(harga_asli)}</div>
        <div class="detail-price-main">{format_rupiah(kos['harga'])}</div>
        <div class="detail-price-note">{t('tax_included')}</div>
        <div class="detail-price-info">
            🏠 {nama}<br>
            📍 {area}<br>
            ✅ {kos['tersedia']} {t('rooms_available')}
        </div>
    </div>
    """)

with col_form:
    st.markdown(f"### {t('booker_detail')}")
    st.caption(t("booker_hint"))

    with st.form("booking_form", clear_on_submit=False):
        title_opts = ["Bapak", "Ibu", "Nona"] if st.session_state.get("lang", "id") == "id" else ["Mr.", "Mrs.", "Ms."]
        st.radio("Title", title_opts, horizontal=True)
        nama_input = st.text_input(t("full_name"), placeholder="John Doe")
        hp = st.text_input(t("phone"), placeholder="08xxxxxxxxxx")
        email = st.text_input(t("email"), placeholder="email@example.com")

        col_dur, col_tgl = st.columns(2)
        with col_dur:
            durasi = st.selectbox(t("duration"), [1, 2, 3, 6, 12], format_func=lambda x: f"{x} {t('months')}")
        with col_tgl:
            tanggal_masuk = st.date_input(t("checkin"), min_value=date.today(), value=date.today() + timedelta(days=1))

        total = kos["harga"] * durasi
        tanggal_keluar = tanggal_masuk + timedelta(days=30 * durasi)

        st.html(f"""
        <div class="detail-total-box">
            <div class="detail-total-row">
                <span>{format_rupiah(kos['harga'])} × {durasi} {t('months').lower()}</span>
                <span>{format_rupiah(total)}</span>
            </div>
            <div class="detail-total-row sub">Out: {tanggal_keluar.strftime('%d %b %Y')}</div>
            <div class="detail-total-row total">
                <span>{t('total')}</span><span>{format_rupiah(total)}</span>
            </div>
        </div>
        """)

        agree = st.checkbox(t("agree_terms"))
        submitted = st.form_submit_button(t("pay_qr"), use_container_width=True, type="primary")

        if submitted:
            if not nama_input.strip() or not hp.strip() or not email.strip():
                st.error("All fields required!" if st.session_state.get("lang") == "en" else "Semua field wajib diisi!")
            elif len(hp.strip()) < 10:
                st.error("Invalid phone!" if st.session_state.get("lang") == "en" else "Nomor HP tidak valid!")
            elif "@" not in email:
                st.error("Invalid email!" if st.session_state.get("lang") == "en" else "Format email tidak valid!")
            elif not agree:
                st.error("Please agree to terms!" if st.session_state.get("lang") == "en" else "Harap centang persetujuan!")
            else:
                user_data = {"nama": nama_input.strip(), "hp": hp.strip(), "email": email.strip()}
                booking = create_booking(kos, user_data, durasi, str(tanggal_masuk))
                st.session_state.booking_data = booking
                st.session_state.pop("qr_bytes", None)
                st.session_state.pop("qr_booking_id", None)
                time.sleep(0.5)
                st.switch_page("pages/03_Pembayaran.py")

if st.button(t("back_search")):
    st.switch_page("pages/1_Cari_Kos.py")

render_footer()
