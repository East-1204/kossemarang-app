# app.py - Halaman Utama KosSemarang.id

import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

# ===== KONFIGURASI HALAMAN =====
st.set_page_config(
    page_title="KosSemarang.id - Cari Kos Terbaik di Semarang",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://wa.me/6281234567890",
        "About": "KosSemarang.id - Platform booking kos terpercaya di Semarang"
    }
)

# ===== LOAD CSS =====
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ===== INIT SESSION STATE =====
if "booking_data" not in st.session_state:
    st.session_state.booking_data = {}
if "chat_history" not in st.session_state:
    from components.chatbot import init_chat_history
    st.session_state.chat_history = init_chat_history()
if "payment_status" not in st.session_state:
    st.session_state.payment_status = {}
if "groq_api_key" not in st.session_state:
    st.session_state.groq_api_key = os.getenv("GROQ_API_KEY", "")

# ===== SIDEBAR =====
with st.sidebar:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1565C0, #42A5F5); 
                padding: 1rem; border-radius: 12px; margin-bottom: 1rem; text-align: center;">
        <h2 style="color: white; margin: 0; font-size: 1.3rem;">🏠 KosSemarang.id</h2>
        <p style="color: #E3F2FD; margin: 0; font-size: 0.8rem;">Cari Kos Terbaik di Semarang</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 📍 Navigasi")
    
    if st.button("🏠 Beranda", use_container_width=True):
        st.switch_page("app.py")
    if st.button("🔍 Cari Kos", use_container_width=True):
        st.switch_page("pages/1_Cari_Kos.py")
    
    # Booking status di sidebar
    if st.session_state.booking_data:
        st.markdown("---")
        st.markdown("### 🛒 Pesanan Aktif")
        bd = st.session_state.booking_data
        st.markdown(f"""
        <div style="background: #E3F2FD; border-radius: 8px; padding: 0.8rem; font-size: 0.85rem;">
            <b>📋 {bd.get('kos_nama', '-')}</b><br>
            👤 {bd.get('nama_penyewa', '-')}<br>
            💰 Rp {bd.get('total', 0):,}<br>
            <span style="color: {'#4CAF50' if bd.get('paid') else '#FF9800'}; font-weight: bold;">
                {'✅ Lunas' if bd.get('paid') else '⏳ Menunggu Bayar'}
            </span>
        </div>
        """.replace(",", "."), unsafe_allow_html=True)
        
        if not bd.get("paid"):
            if st.button("💳 Bayar Sekarang", use_container_width=True, type="primary"):
                st.switch_page("pages/3_Pembayaran.py")
    
    # Groq API Key input
    st.markdown("---")
    with st.expander("⚙️ Konfigurasi API"):
        api_key_input = st.text_input(
            "Groq API Key",
            value=st.session_state.groq_api_key,
            type="password",
            placeholder="gsk_xxxxxxxxxxxx",
            help="Dapatkan API key gratis di console.groq.com"
        )
        if api_key_input != st.session_state.groq_api_key:
            st.session_state.groq_api_key = api_key_input
            st.success("✅ API Key disimpan!")
    
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #90A4AE; font-size: 0.75rem;">
        © 2024 KosSemarang.id<br>
        📞 081234567890<br>
        📧 info@kossemarang.id
    </div>
    """, unsafe_allow_html=True)

# ===== KONTEN UTAMA =====

# Hero Section
st.markdown("""
<div style="background: linear-gradient(135deg, #1565C0 0%, #1976D2 50%, #42A5F5 100%);
            padding: 3rem 2rem; border-radius: 20px; margin-bottom: 2rem; 
            box-shadow: 0 8px 32px rgba(21, 101, 192, 0.25);">
    <div style="max-width: 600px;">
        <h1 style="color: white; font-size: 2.2rem; font-weight: 800; margin-bottom: 0.5rem; line-height: 1.2;">
            🏠 Temukan Kos Impianmu<br>di Semarang
        </h1>
        <p style="color: #BBDEFB; font-size: 1rem; margin-bottom: 1.5rem;">
            Ratusan pilihan kos terbaik di Tembalang, Banyumanik, dan seluruh Semarang. 
            Booking mudah, pembayaran via QR!
        </p>
        <div style="display: flex; gap: 1rem; flex-wrap: wrap;">
            <div style="background: rgba(255,255,255,0.15); border-radius: 10px; padding: 0.5rem 1rem; color: white; font-size: 0.85rem;">
                ✅ 200+ Kos Terverifikasi
            </div>
            <div style="background: rgba(255,255,255,0.15); border-radius: 10px; padding: 0.5rem 1rem; color: white; font-size: 0.85rem;">
                🔒 Booking Aman & Terpercaya
            </div>
            <div style="background: rgba(255,255,255,0.15); border-radius: 10px; padding: 0.5rem 1rem; color: white; font-size: 0.85rem;">
                💳 Bayar Mudah via QRIS
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Search bar cepat
st.markdown("### 🔍 Cari Kos Sekarang")
col1, col2, col3, col4 = st.columns([3, 2, 2, 1])

with col1:
    search_query = st.text_input("", placeholder="Cari nama kos atau lokasi...", label_visibility="collapsed")
with col2:
    tipe_filter = st.selectbox("", ["Semua Tipe", "Putri", "Putra", "Campur"], label_visibility="collapsed")
with col3:
    lokasi_filter = st.selectbox("", ["Semua Lokasi", "Tembalang", "Gajahmada", "Banyumanik", "Pleburan", "Pedurungan"], label_visibility="collapsed")
with col4:
    if st.button("🔍 Cari", type="primary", use_container_width=True):
        st.session_state["search_query"] = search_query
        st.session_state["tipe_filter"] = tipe_filter.replace(" Tipe", "").replace("Semua", "Semua")
        st.session_state["lokasi_filter"] = lokasi_filter.replace(" Lokasi", "").replace("Semua", "Semua")
        st.switch_page("pages/1_Cari_Kos.py")

st.markdown("---")

# Stats section
col1, col2, col3, col4 = st.columns(4)
stats = [
    ("🏠", "200+", "Kos Tersedia"),
    ("⭐", "4.7", "Rating Rata-rata"),
    ("👥", "5.000+", "Penyewa Puas"),
    ("📍", "6", "Area di Semarang"),
]
for col, (icon, nilai, label) in zip([col1, col2, col3, col4], stats):
    with col:
        st.markdown(f"""
        <div style="background: white; border: 1px solid #E3F2FD; border-radius: 12px; 
                    padding: 1.2rem; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.05);">
            <div style="font-size: 1.8rem;">{icon}</div>
            <div style="font-size: 1.5rem; font-weight: 800; color: #1565C0;">{nilai}</div>
            <div style="font-size: 0.8rem; color: #78909C;">{label}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")

# Kos Populer
st.markdown("### 🔥 Kos Populer di Semarang")

from components.kos_data import KOS_DATA

cols = st.columns(3)
for i, kos in enumerate(KOS_DATA[:6]):
    with cols[i % 3]:
        tipe_color = {"Putri": "#FCE4EC", "Putra": "#E3F2FD", "Campur": "#E8F5E9"}
        tipe_text_color = {"Putri": "#C2185B", "Putra": "#1565C0", "Campur": "#2E7D32"}
        
        st.markdown(f"""
        <div style="background: white; border: 1px solid #E3F2FD; border-radius: 12px; 
                    padding: 1.2rem; margin-bottom: 0.5rem; 
                    box-shadow: 0 2px 8px rgba(0,0,0,0.06); height: 100%;">
            <div style="font-size: 2.5rem; text-align: center; margin-bottom: 0.5rem;">{kos['foto']}</div>
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 0.3rem;">
                <b style="font-size: 0.9rem; color: #1A1A2E; line-height: 1.3;">{kos['nama']}</b>
                <span style="background: {tipe_color.get(kos['tipe'], '#F5F5F5')}; 
                             color: {tipe_text_color.get(kos['tipe'], '#666')}; 
                             border-radius: 20px; padding: 2px 8px; font-size: 0.7rem; font-weight: 600; 
                             white-space: nowrap; margin-left: 4px;">{kos['tipe']}</span>
            </div>
            <div style="color: #78909C; font-size: 0.8rem; margin-bottom: 0.5rem;">📍 {kos['lokasi']}</div>
            <div style="color: #FFA000; font-size: 0.85rem; margin-bottom: 0.5rem;">
                {'⭐' * int(kos['rating'])} {kos['rating']} ({kos['ulasan']} ulasan)
            </div>
            <div style="font-size: 1.1rem; font-weight: 700; color: #1565C0; margin-bottom: 0.5rem;">
                Rp {kos['harga_bulan']:,}/bulan
            </div>
            <div style="font-size: 0.75rem; color: #4CAF50; font-weight: 600;">
                ✅ {kos['kamar_tersedia']} kamar tersedia
            </div>
        </div>
        """.replace(",", "."), unsafe_allow_html=True)
        
        if st.button(f"Lihat Detail", key=f"home_kos_{kos['id']}", use_container_width=True):
            st.session_state["selected_kos_id"] = kos["id"]
            st.switch_page("pages/2_Detail_Kos.py")

st.markdown("---")

# ===== CHATBOT SECTION =====
st.markdown("### 🤖 Tanya Kosi - Asisten Virtual Kami")
st.markdown("""
<div style="background: #F5F9FF; border-radius: 12px; padding: 1rem; border: 1px solid #E3F2FD; margin-bottom: 1rem;">
    <p style="margin: 0; color: #546E7A; font-size: 0.85rem;">
        💡 <b>Kosi</b> siap membantu kamu menemukan kos yang sesuai! Tanya apa saja tentang kos di Semarang.
    </p>
</div>
""", unsafe_allow_html=True)

# Chat container
chat_container = st.container()
with chat_container:
    for msg in st.session_state.chat_history:
        if msg["role"] == "assistant":
            st.markdown(f"""
            <div style="display: flex; gap: 0.5rem; margin-bottom: 0.8rem; align-items: flex-start;">
                <div style="background: #1565C0; color: white; border-radius: 50%; 
                            width: 32px; height: 32px; display: flex; align-items: center; 
                            justify-content: center; font-size: 0.9rem; flex-shrink: 0;">🤖</div>
                <div style="background: #F5F9FF; color: #1A1A2E; border-radius: 18px 18px 18px 4px; 
                            padding: 0.7rem 1rem; border: 1px solid #E3F2FD; 
                            max-width: 80%; font-size: 0.88rem; line-height: 1.5;">
                    {msg['content'].replace(chr(10), '<br>')}
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="display: flex; gap: 0.5rem; margin-bottom: 0.8rem; 
                        align-items: flex-start; flex-direction: row-reverse;">
                <div style="background: #42A5F5; color: white; border-radius: 50%; 
                            width: 32px; height: 32px; display: flex; align-items: center; 
                            justify-content: center; font-size: 0.9rem; flex-shrink: 0;">👤</div>
                <div style="background: #1565C0; color: white; border-radius: 18px 18px 4px 18px; 
                            padding: 0.7rem 1rem; max-width: 75%; font-size: 0.88rem; line-height: 1.5;">
                    {msg['content']}
                </div>
            </div>
            """, unsafe_allow_html=True)

# Quick questions
st.markdown("**Pertanyaan Cepat:**")
quick_cols = st.columns(4)
quick_questions = [
    "💰 Kos termurah?",
    "📍 Kos di Tembalang?",
    "🌟 Kos terbaik?",
    "📋 Cara booking?",
]
for qcol, qq in zip(quick_cols, quick_questions):
    with qcol:
        if st.button(qq, use_container_width=True):
            user_q = qq.split(" ", 1)[1]
            st.session_state.chat_history.append({"role": "user", "content": user_q})
            
            from components.chatbot import get_groq_response
            with st.spinner("Kosi sedang mengetik..."):
                response = get_groq_response(
                    st.session_state.chat_history,
                    st.session_state.groq_api_key
                )
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()

# Input chat
with st.form("chat_form", clear_on_submit=True):
    chat_col1, chat_col2 = st.columns([5, 1])
    with chat_col1:
        user_input = st.text_input(
            "", 
            placeholder="Ketik pertanyaan kamu tentang kos di Semarang...",
            label_visibility="collapsed"
        )
    with chat_col2:
        send_btn = st.form_submit_button("Kirim 📨", use_container_width=True, type="primary")

if send_btn and user_input.strip():
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    
    from components.chatbot import get_groq_response
    with st.spinner("🤖 Kosi sedang berpikir..."):
        response = get_groq_response(
            st.session_state.chat_history,
            st.session_state.groq_api_key
        )
    st.session_state.chat_history.append({"role": "assistant", "content": response})
    st.rerun()

if len(st.session_state.chat_history) > 2:
    if st.button("🗑️ Reset Chat", type="secondary"):
        from components.chatbot import init_chat_history
        st.session_state.chat_history = init_chat_history()
        st.rerun()