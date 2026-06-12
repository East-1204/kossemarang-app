import os
import re
import sys
from datetime import date, datetime, timedelta

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data.kos_data import KOS_LIST
from utils.chatbot import chat_with_groq, get_groq_client
from utils.i18n import t
from utils.ui_components import load_css, render_footer, render_navbar, render_page_header, render_topbar

st.set_page_config(page_title="Tanya Kosi - KosSemarang.id", page_icon="🤖", layout="wide", initial_sidebar_state="collapsed")

lang = st.session_state.get("lang", "id")


def format_bot_message(content: str) -> str:
    content_html = content.replace("\n", "<br>")
    return re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", content_html)


def render_telegram_chat(messages):
    now = datetime.now().strftime("%H:%M")
    status = "online · KosSemarang Assistant" if lang == "en" else "online · Asisten KosSemarang"
    html = '<div class="tg-app"><div class="tg-header">'
    html += '<div class="tg-avatar">🤖</div>'
    html += f'<div><div class="tg-name">Kosi</div><div class="tg-status">{status}</div></div>'
    html += '</div><div class="tg-chat-area">'

    for msg in messages:
        if msg["role"] == "user":
            html += f'''
            <div class="tg-msg-row user">
                <div class="tg-bubble user">
                    {msg["content"]}
                    <div class="tg-time">{now} ✓✓</div>
                </div>
            </div>'''
        else:
            html += f'''
            <div class="tg-msg-row bot">
                <div class="tg-bot-avatar">🤖</div>
                <div class="tg-bubble bot">
                    {format_bot_message(msg["content"])}
                    <div class="tg-time">{now}</div>
                </div>
            </div>'''

    html += "</div></div>"
    return html


def submit_survey(kos_name, survey_date, survey_time, survey_name, survey_phone):
    msg = (
        f"Survey request: {kos_name} on {survey_date.strftime('%d %b %Y')} at {survey_time}. "
        f"Contact: {survey_name} ({survey_phone})"
        if lang == "en"
        else f"Permintaan survei: {kos_name} tanggal {survey_date.strftime('%d %b %Y')} jam {survey_time}. "
        f"Kontak: {survey_name} ({survey_phone})"
    )
    st.session_state.kosi_messages.append({"role": "user", "content": msg})
    reply = (
        f"✅ Survey request received!\n\n"
        f"**Property:** {kos_name}\n"
        f"**Date:** {survey_date.strftime('%d %b %Y')} · **Time:** {survey_time}\n"
        f"**Contact:** {survey_name} · {survey_phone}\n\n"
        f"Our team will contact you within 1×24 hours to confirm the visit. 😊"
        if lang == "en"
        else f"✅ Permintaan survei diterima!\n\n"
        f"**Kos:** {kos_name}\n"
        f"**Tanggal:** {survey_date.strftime('%d %b %Y')} · **Jam:** {survey_time}\n"
        f"**Kontak:** {survey_name} · {survey_phone}\n\n"
        f"Tim kami akan hubungi kamu dalam 1×24 jam untuk konfirmasi kunjungan. 😊"
    )
    st.session_state.kosi_messages.append({"role": "assistant", "content": reply})
    st.session_state.show_survey = False


load_css()
render_topbar()
render_navbar("tanya")

groq_ready = get_groq_client() is not None

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

page_title = "Ask Kosi" if lang == "en" else "Tanya Kosi"
page_sub = (
    "AI assistant for boarding house recommendations in Semarang — powered by Groq"
    if lang == "en"
    else "Asisten AI untuk rekomendasi kos di Semarang — powered by Groq"
)
render_page_header(page_title, page_sub, icon="🤖", badge="AI Chat")

if not groq_ready:
    st.warning(
        "GROQ_API_KEY not configured — Kosi runs in offline mode."
        if lang == "en"
        else "GROQ_API_KEY belum dikonfigurasi — Kosi berjalan dalam mode offline."
    )

welcome_msg = (
    "Hi! 👋 I'm **Kosi**, KosSemarang assistant.\n\n"
    "Ask me anything about boarding houses in Semarang — price, location, facilities, or how to book! 😊\n\n"
    "Want to visit in person? Tap **📅 Schedule Survey** below the chat."
    if lang == "en"
    else "Halo! 👋 Saya **Kosi**, asisten KosSemarang.\n\n"
    "Tanya apa saja tentang kos di Semarang — harga, lokasi, fasilitas, atau cara booking! 😊\n\n"
    "Mau lihat kos langsung? Klik **📅 Jadwalkan Survei** di bawah chat."
)

if "kosi_messages" not in st.session_state:
    st.session_state.kosi_messages = [{"role": "assistant", "content": welcome_msg}]

if "show_survey" not in st.session_state:
    st.session_state.show_survey = False


def handle_user_message(text: str):
    st.session_state.kosi_messages.append({"role": "user", "content": text})
    with st.spinner(""):
        response = chat_with_groq(st.session_state.kosi_messages, text)
    st.session_state.kosi_messages.append({"role": "assistant", "content": response})
    st.rerun()


col_chat, col_side = st.columns([1.4, 1], gap="large")

with col_chat:
    st.html(render_telegram_chat(st.session_state.kosi_messages))

    survey_label = "📅 Schedule Survey" if lang == "en" else "📅 Jadwalkan Survei"
    if st.button(survey_label, key="toggle_survey", use_container_width=False):
        st.session_state.show_survey = not st.session_state.show_survey
        st.rerun()

    if st.session_state.show_survey:
        st.markdown(
            f'<div class="survey-in-chat"><p class="survey-in-chat-title">{t("survey_title")}</p>'
            f'<p class="survey-in-chat-sub">{t("survey_sub")}</p></div>',
            unsafe_allow_html=True,
        )
        with st.form("survey_in_chat"):
            kos_names = [k["nama"] for k in KOS_LIST]
            c1, c2 = st.columns(2)
            with c1:
                survey_kos = st.selectbox(t("survey_kos"), kos_names)
                survey_date = st.date_input(t("survey_date"), min_value=date.today(), value=date.today() + timedelta(days=1))
            with c2:
                time_opts = ["09:00", "10:00", "11:00", "13:00", "14:00", "15:00", "16:00"]
                survey_time = st.selectbox(t("survey_time"), time_opts)
                survey_name = st.text_input(t("survey_name"), placeholder="John Doe" if lang == "en" else "Budi Santoso")
            survey_phone = st.text_input(t("survey_phone"), placeholder="08xxxxxxxxxx")
            survey_submit = st.form_submit_button(t("survey_submit"), use_container_width=True, type="primary")

            if survey_submit:
                if not survey_name.strip() or not survey_phone.strip():
                    st.error("Name and phone required!" if lang == "en" else "Nama dan nomor HP wajib diisi!")
                elif len(survey_phone.strip()) < 10:
                    st.error("Invalid phone!" if lang == "en" else "Nomor HP tidak valid!")
                else:
                    submit_survey(survey_kos, survey_date, survey_time, survey_name.strip(), survey_phone.strip())
                    st.rerun()

    with st.form("kosi_form", clear_on_submit=True):
        c1, c2 = st.columns([5, 1])
        with c1:
            user_input = st.text_input("msg", placeholder=t("chat_placeholder"), label_visibility="collapsed", key="kosi_input")
        with c2:
            send = st.form_submit_button("➤", use_container_width=True)
        if send and user_input.strip():
            handle_user_message(user_input.strip())

with col_side:
    st.markdown(f"#### 💡 {t('popular_q')}")
    quick_qs = (
        [
            "Cheap kos near UNDIP?",
            "Female kos with AC?",
            "How to book?",
            "I want to survey a kos",
            "Kos near Simpang Lima?",
            "Premium kos recommendations?",
        ]
        if lang == "en"
        else [
            "Kos murah dekat UNDIP?",
            "Kos putri dengan AC?",
            "Cara booking kos?",
            "Mau survei kos langsung",
            "Kos dekat Simpang Lima?",
            "Rekomendasi kos premium?",
        ]
    )
    for q in quick_qs:
        if st.button(q, key=f"q_{q}", use_container_width=True):
            if "survei" in q.lower() or "survey" in q.lower():
                st.session_state.show_survey = True
                st.rerun()
            else:
                handle_user_message(q)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    if st.button(f"🗑️ {t('clear_chat')}", use_container_width=True):
        reset_msg = "Chat reset. How can I help? 😊" if lang == "en" else "Chat direset. Ada yang bisa dibantu? 😊"
        st.session_state.kosi_messages = [{"role": "assistant", "content": reset_msg}]
        st.session_state.show_survey = False
        st.rerun()

    st.markdown(f"""
    <div style="background:#E8F2FC;border-radius:10px;padding:14px;margin-top:12px;font-size:12px;color:#0064D2;line-height:1.8;">
        <b>Status AI:</b> {'🟢 Groq Online' if groq_ready else '⚠️ Offline Mode'}<br>
        <b>Model:</b> Llama 3.3<br>
        <b>Data:</b> 16+ kos Semarang
    </div>
    """, unsafe_allow_html=True)

render_footer()
