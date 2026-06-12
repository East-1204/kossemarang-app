import base64
import os

import streamlit as st

from data.kos_data import KOS_LIST
from utils.format_helpers import format_rupiah, safe
from utils.i18n import PROMO_LIST, TRANSLATIONS, init_lang, t

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = {
    "beranda": "app.py",
    "cari": "pages/1_Cari_Kos.py",
    "peta": "pages/2_Peta_Lokasi.py",
    "tanya": "pages/3_Tanya_Kosi.py",
    "tentang": "pages/4_Tentang.py",
    "kontak": "pages/5_Kontak.py",
    "detail": "pages/02_Detail_Kos.py",
    "bayar": "pages/03_Pembayaran.py",
}

TOTAL_KAMAR = sum(k["tersedia"] for k in KOS_LIST)


def _hero_bg_b64():
    path = os.path.join(ROOT, "assets", "hero-bg.jpg")
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""


def load_css():
    css_path = os.path.join(ROOT, "assets", "style.css")
    with open(css_path, "r") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    init_lang()


# ===== SVG LOGO =====
LOGO_SVG = """<svg viewBox="0 0 40 40" xmlns="http://www.w3.org/2000/svg" class="nav-logo-svg">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#2EAD6A;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#0064D2;stop-opacity:1" />
    </linearGradient>
    <linearGradient id="houseGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#FFFFFF;stop-opacity:0.95" />
      <stop offset="100%" style="stop-color:#E0F4FF;stop-opacity:0.9" />
    </linearGradient>
  </defs>
  <circle cx="20" cy="20" r="19" fill="url(#bgGrad)"/>
  <path d="M 8 16 A 12 12 0 0 1 32 16" stroke="rgba(255,255,255,0.35)" stroke-width="2.5" fill="none" stroke-linecap="round"/>
  <polygon points="20,9 30,19 27,19 27,30 13,30 13,19 10,19" fill="url(#houseGrad)"/>
  <rect x="17" y="23" width="6" height="7" rx="1" fill="url(#bgGrad)" opacity="0.9"/>
  <rect x="22" y="18" width="4" height="3.5" rx="0.5" fill="url(#bgGrad)" opacity="0.7"/>
  <rect x="22.5" y="9" width="2.5" height="5" rx="0.5" fill="rgba(255,255,255,0.7)"/>
</svg>"""


@st.dialog("🔥 Promo Kos Semarang")
def show_promo_dialog():
    lang = st.session_state.get("lang", "id")
    sub = TRANSLATIONS[lang]["promo_dialog_sub"]
    st.markdown(f"**{sub}**")
    st.markdown("---")
    for p in PROMO_LIST:
        per = "/mo" if lang == "en" else "/bln"
        st.html(
            f"""<div class="promo-popup-item">
            <div class="promo-popup-name">{p['nama']}</div>
            <div class="promo-popup-meta">📍 {p['area']} · <span class="promo-popup-discount">-{p['diskon']}</span></div>
            <div class="promo-popup-price">{p['harga']}<span>{per}</span></div>
            </div>"""
        )
    st.info("Gunakan kode **KOSHEMAT** saat booking untuk diskon tambahan 5%!" if st.session_state.get("lang", "id") == "id"
            else "Use code **KOSHEMAT** when booking for an extra 5% discount!")


def render_topbar():
    """Topbar ala tiket.com: full HTML, tombol fungsional di bawahnya disembunyikan CSS."""
    lang = st.session_state.get("lang", "id")
    partner_label = "Jadi Mitra Kos" if lang == "id" else "Be a Partner"
    orders_label  = "Pesanan Saya"   if lang == "id" else "Your Orders"
    help_label    = "Bantuan"        if lang == "id" else "Help"
    lang_label    = "EN | IDR ▾"    if lang == "id" else "ID | IDR ▾"

    # ── Visual topbar (pure HTML, zero Streamlit columns) ──
    st.markdown(f"""
<div class="topbar-tiket">
  <div class="topbar-left-group">
    <span class="topbar-promo-badge">🏷️ Promo</span>
    <span class="topbar-sep">|</span>
    <span class="topbar-item">{partner_label}</span>
    <span class="topbar-sep">|</span>
    <span class="topbar-item">{orders_label}</span>
  </div>
  <div class="topbar-right-group">
    <span class="topbar-item">{help_label}</span>
    <span class="topbar-sep">|</span>
    <span class="topbar-lang">{lang_label}</span>
  </div>
</div>""", unsafe_allow_html=True)

    # ── Fungsional: tombol tersembunyi di dalam container sempit ──
    st.markdown('<div class="topbar-btn-row">', unsafe_allow_html=True)
    tb1, tb2 = st.columns([1, 1])
    with tb1:
        if st.button("🏷️ Promo", key="topbar_promo_btn", use_container_width=True):
            show_promo_dialog()
    with tb2:
        if st.button(lang_label, key="topbar_lang_btn", use_container_width=True):
            st.session_state.lang = "en" if lang == "id" else "id"
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


def render_navbar(active="beranda"):
    """Navbar ala tiket.com: Logo | Search | Menu links """
    lang = st.session_state.get("lang", "id")

    nav_labels = {
        "beranda": t("nav_home"),
        "cari":    t("nav_search"),
        "peta":    t("nav_map"),
        "tanya":   t("nav_chat"),
        "tentang": t("nav_about"),
        "kontak":  t("nav_contact"),
    }
    nav_order = ["beranda", "cari", "peta", "tanya", "tentang", "kontak"]

    # Baris tunggal: Logo (kecil) | Search (sedang) | Links (lebar) | Auth (kecil)
    c_logo, c_search, c_links, c_auth = st.columns([1.6, 2.2, 5.2, 1.8], gap="small")

    # 1. LOGO
    with c_logo:
        st.markdown(f"""
<div class="nav-logo">
  <div class="nav-logo-mark">{LOGO_SVG}</div>
  <div class="nav-logo-wordmark">
    <span class="brand-kos">Kos</span><span class="brand-city">Semarang</span><span class="brand-tld">.id</span>
  </div>
</div>""", unsafe_allow_html=True)

    # 3. NAV LINKS — 6 kolom sama besar
    with c_links:
        cols = st.columns(6, gap="small")
        for col, key in zip(cols, nav_order):
            with col:
                css = "nav-link-active" if active == key else "nav-link-item"
                st.markdown(f'<div class="{css}">', unsafe_allow_html=True)
                st.page_link(PAGES[key], label=nav_labels[key], use_container_width=True)
                st.markdown("</div>", unsafe_allow_html=True)

  
    st.markdown("</div>", unsafe_allow_html=True)


def render_hero(title=None, subtitle=None):
    title = title or t("hero_title")
    subtitle = subtitle or t("hero_sub")
    bg_b64 = _hero_bg_b64()
    bg_style = (
        f"background-image:linear-gradient(rgba(0,20,60,0.52),rgba(0,20,60,0.68)),url('data:image/jpeg;base64,{bg_b64}');"
        if bg_b64 else "background:linear-gradient(160deg,#0A3D7C 0%,#0064D2 50%,#1A7A42 100%);"
    )
    st.html(f"""<div class="hero-section" style="{bg_style}">
        <h1 class="hero-title">{safe(title)}</h1>
        <p class="hero-subtitle">{safe(subtitle)}</p>
    </div>""")


def render_page_header(title, subtitle="", icon="📋", badge=""):
    badge_html = f'<span class="page-header-badge">{safe(badge)}</span>' if badge else ""
    st.html(f"""<div class="page-header-pro">
        <div class="page-header-inner">
            <div class="page-header-icon">{icon}</div>
            <div class="page-header-text">
                <div class="page-header-title">{safe(title)} {badge_html}</div>
                <div class="page-header-sub">{safe(subtitle)}</div>
            </div>
        </div>
    </div>""")


def render_stats_bar():
    st.html(f"""<div class="stats-bar">
        <div class="stat-item"><div class="stat-num">{len(KOS_LIST)}+</div><div class="stat-label">{t('stats_kos')}</div></div>
        <div class="stat-divider"></div>
        <div class="stat-item"><div class="stat-num">{TOTAL_KAMAR}+</div><div class="stat-label">{t('stats_rooms')}</div></div>
        <div class="stat-divider"></div>
        <div class="stat-item"><div class="stat-num">10</div><div class="stat-label">{t('stats_areas')}</div></div>
        <div class="stat-divider"></div>
        <div class="stat-item"><div class="stat-num">2.500+</div><div class="stat-label">{t('stats_users')}</div></div>
    </div>""")


def render_booking_stepper(step=2):
    steps = [(1, t("step_detail")), (2, t("step_pay")), (3, t("step_done"))]
    html = '<div class="stepper">'
    for i, (num, label) in enumerate(steps):
        if num < step:
            cc, lc = "done", ""
        elif num == step:
            cc, lc = "active", "active"
        else:
            cc, lc = "", ""
        check = "✓" if num < step else str(num)
        html += f'<div class="step"><div class="step-circle {cc}">{check}</div><span class="step-label {lc}">{label}</span></div>'
        if i < len(steps) - 1:
            html += f'<div class="step-line {"done" if num < step else ""}"></div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def build_tiket_card_html(kos):
    promo_badge = (
        '<div class="tiket-card-badge">PROMO</div>'
        if kos.get("promo")
        else '<div class="tiket-card-badge-spacer"></div>'
    )
    harga_asli = kos.get("harga_asli", kos["harga"])
    sisa = (
        f'<span class="badge-limited">{t("rooms_left", n=kos["tersedia"])}</span>'
        if kos["tersedia"] <= 2
        else '<span class="badge-spacer"></span>'
    )
    per = t("per_month")
    rev = t("reviews")

    return f"""<div class="tiket-card">
<img class="tiket-card-img" src="{safe(kos.get('gambar_url',''))}" alt="{safe(kos['nama'])}" loading="lazy"/>
<div class="tiket-card-body">
{promo_badge}
<div class="tiket-card-name">{safe(kos['nama'])}</div>
<div class="tiket-card-loc">📍 {safe(kos.get('area','Semarang'))}, Semarang · {safe(kos['tipe'])}</div>
<div class="tiket-card-rating">★ {kos['rating']}/5 <span>({kos['ulasan']} {rev})</span><br/>{sisa}</div>
<div class="tiket-card-price-wrap">
<div class="tiket-price-old">{format_rupiah(harga_asli)}</div>
<div class="tiket-price">{format_rupiah(kos['harga'])}<span class="tiket-price-note"> {per}</span></div>
</div>
</div></div>"""


def display_tiket_card(kos):
    st.html(build_tiket_card_html(kos))


def render_footer():
    lang = st.session_state.get("lang", "id")

    company_title = "Perusahaan" if lang == "id" else "Company"
    products_title = "Layanan" if lang == "id" else "Products"
    support_title  = "Dukungan"  if lang == "id" else "Support"
    app_title      = "Lebih hemat di app" if lang == "id" else "Cheaper on the app"
    rights = t("footer_rights")
    tagline = t("footer_tagline")
    desc = (
        "Platform booking kos terpercaya di Semarang. Temukan, bandingkan, dan pesan kos terbaik dekat kampus."
        if lang == "id" else
        "Trusted boarding house booking platform in Semarang. Find, compare, and book the best kos near campus."
    )

    html = f"""
<div class="site-footer">

  <div class="footer-main-grid">

    <div class="footer-brand-col">
      <div class="footer-logo-wrap">
        <span class="footer-brand-kos">Kos</span><span class="footer-brand-city">Semarang</span><span class="footer-brand-tld">.id</span>
      </div>
      <div class="footer-desc">{desc}</div>
      <div class="footer-contact-item">
        <div>
          <div class="footer-contact-label">WhatsApp</div>
          <div class="footer-contact-val">+62 812-3456-7890</div>
        </div>
      </div>
      <div class="footer-contact-item">
        <span class="footer-contact-icon-wrap">✉️</span>
        <div>
          <div class="footer-contact-label">Email</div>
          <div class="footer-contact-val">info@kossemarang.id</div>
        </div>
      </div>
      <div class="footer-contact-item">
        <span class="footer-contact-icon-wrap">📞</span>
        <div>
          <div class="footer-contact-label">{"Telepon" if lang == "id" else "Phone"}</div>
          <div class="footer-contact-val">(024) 1234-567</div>
        </div>
      </div>
    </div>

    <div class="footer-link-col">
      <div class="footer-col-title">{company_title}</div>
      <a class="footer-link-item">{"Tentang Kami" if lang == "id" else "About Us"}</a>
      <a class="footer-link-item">{"Berita" if lang == "id" else "Newsroom"}</a>
      <a class="footer-link-item">{"Karir" if lang == "id" else "Careers"}</a>
      <a class="footer-link-item">{"Mitra Kos" if lang == "id" else "Partner"}</a>
      <a class="footer-link-item">{"Blog & Tips"}</a>
      <a class="footer-link-item">{"Press & Media"}</a>
    </div>

    <div class="footer-link-col">
      <div class="footer-col-title">{products_title}</div>
      <a class="footer-link-item">{"🔍 Cari Kos" if lang == "id" else "🔍 Find Kos"}</a>
      <a class="footer-link-item">{"🗺️ Peta Lokasi" if lang == "id" else "🗺️ Location Map"}</a>
      <a class="footer-link-item">{"🤖 Tanya Kosi AI"}</a>
      <a class="footer-link-item">{"💳 Bayar via QRIS" if lang == "id" else "💳 QRIS Payment"}</a>
      <a class="footer-link-item">{"📅 Jadwal Survei" if lang == "id" else "📅 Schedule Survey"}</a>
      <a class="footer-link-item">{"🏷️ Promo & Diskon" if lang == "id" else "🏷️ Promos"}</a>
    </div>

    <div class="footer-link-col">
      <div class="footer-col-title">{support_title}</div>
      <a class="footer-link-item">{"Pusat Bantuan" if lang == "id" else "Help Center"}</a>
      <a class="footer-link-item">{"Cara Booking" if lang == "id" else "How to Book"}</a>
      <a class="footer-link-item">{"Kebijakan Privasi" if lang == "id" else "Privacy Policy"}</a>
      <a class="footer-link-item">{"Syarat & Ketentuan" if lang == "id" else "Terms & Conditions"}</a>
      <a class="footer-link-item">{"Daftarkan Kos" if lang == "id" else "Register Your Kos"}</a>
      <a class="footer-link-item">{"Laporkan Masalah" if lang == "id" else "Report an Issue"}</a>
    </div>

    <div class="footer-app-col">
      <div class="footer-col-title">{app_title}</div>
      <div class="footer-app-btn-wrap">
        <div class="footer-app-btn">
          <span class="footer-app-icon">🍎</span>
          <div>
            <div class="footer-app-sub">{"Download di" if lang == "id" else "Download on the"}</div>
            <div class="footer-app-name">App Store</div>
          </div>
        </div>
        <div class="footer-app-btn">
          <span class="footer-app-icon">▶</span>
          <div>
            <div class="footer-app-sub">{"Dapatkan di" if lang == "id" else "Get it on"}</div>
            <div class="footer-app-name">Google Play</div>
          </div>
        </div>
      </div>
    </div>

  </div>

  <div class="footer-divider-dashed"></div>

  <div class="footer-bottom-grid">
    <div class="footer-bottom-section">
      <div class="footer-bottom-title">{"Mitra Resmi" if lang == "id" else "Partner"}</div>
      <div class="footer-partner-badge">
        <span class="footer-partner-icon">🏛️</span>
        <div style="font-size:11px;color:#555;line-height:1.5;">
          {"Mitra Resmi" if lang == "id" else "Official Partner"}<br>
          <b>{"Dinas Pariwisata" if lang == "id" else "Tourism Office"}</b><br>
          {"Kota Semarang" if lang == "id" else "City of Semarang"}
        </div>
      </div>
    </div>
    <div class="footer-bottom-section">
      <div class="footer-bottom-title">{"Transaksi Aman" if lang == "id" else "Secure your transaction"}</div>
      <div class="footer-payment-row">
        <span class="footer-payment-chip">QRIS</span>
        <span class="footer-payment-chip">GoPay</span>
        <span class="footer-payment-chip">OVO</span>
        <span class="footer-payment-chip">DANA</span>
        <span class="footer-payment-chip">BCA</span>
        <span class="footer-payment-chip">Mandiri</span>
        <span class="footer-payment-chip">BRI</span>
      </div>
    </div>
    <div class="footer-bottom-section">
      <div class="footer-bottom-title">{"Penghargaan" if lang == "id" else "Awards"}</div>
      <div class="footer-awards-row">
        <div class="footer-award-icon">🏆</div>
        <div class="footer-award-icon">⭐</div>
        <div class="footer-award-icon">🥇</div>
      </div>
    </div>
    <div class="footer-bottom-section">
      <div class="footer-bottom-title">{"Ikuti Kami" if lang == "id" else "Follow us"}</div>
      <div class="footer-social-row">
        <span class="footer-social-icon">f</span>
        <span class="footer-social-icon">𝕏</span>
        <span class="footer-social-icon">in</span>
        <span class="footer-social-icon">▶</span>
        <span class="footer-social-icon">📸</span>
        <span class="footer-social-icon">♪</span>
      </div>
    </div>
  </div>

  <div class="footer-divider-dashed"></div>

  <div class="footer-copyright-bar">
    <span>{rights}</span>
    <span class="footer-tagline-right">🏠 {tagline}</span>
  </div>

</div>
"""
    st.html(html)


def render_floating_chat():
    fc1, fc2, fc3 = st.columns([8, 1, 0.1])
    with fc2:
        st.markdown('<div class="float-chat">', unsafe_allow_html=True)
        st.page_link(PAGES["tanya"], label="", use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)