import os
import sys
import time

import streamlit as st

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.qr_generator import generate_payment_qr
from utils.booking_manager import init_booking_session, simulate_payment_check
from utils.format_helpers import format_rupiah
from utils.ui_components import (
    load_css,
    render_booking_stepper,
    render_footer,
    render_navbar,
    render_page_header,
    render_topbar,
)

st.set_page_config(page_title="Pembayaran - KosSemarang.id", page_icon="💳", layout="wide", initial_sidebar_state="collapsed")

load_css()
init_booking_session()
render_topbar()
render_navbar("cari")

st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

if "booking_data" not in st.session_state or st.session_state.booking_data is None:
    st.error("Tidak ada data booking. Silakan lakukan booking terlebih dahulu.")
    if st.button("← Kembali ke Beranda"):
        st.switch_page("app.py")
    st.stop()

booking = st.session_state.booking_data
booking_id = booking["booking_id"]
is_paid = st.session_state.payment_status.get(booking_id) == "paid"

render_page_header("Konfirmasi Pembayaran", "Selesaikan pembayaran QR untuk mengkonfirmasi booking", icon="💳")
render_booking_stepper(step=3 if is_paid else 2)

col_form, col_summary = st.columns([1.6, 1], gap="large")

with col_summary:
    st.markdown(f"""
    <div style="background:white;border-radius:10px;border:1px solid #D8DCE8;padding:16px;position:sticky;top:80px;">
        <div style="font-size:13px;font-weight:700;color:#303135;margin-bottom:12px;">Ringkasan Pesanan</div>
        <div style="font-size:13px;font-weight:700;color:#303135;">{booking['kos_nama']}</div>
        <div style="font-size:11px;color:#8B8B8B;margin:4px 0 12px;">📍 {booking['kos_alamat']}</div>
        <div style="font-size:11px;color:#555;line-height:2;">
            📅 Masuk: <b>{booking['tanggal_masuk']}</b><br>
            📅 Keluar: <b>{booking['tanggal_keluar']}</b><br>
            ⏱ Durasi: <b>{booking['durasi']} bulan</b><br>
            👤 {booking['user_nama']}<br>
            📱 {booking['user_hp']}
        </div>
        <div style="border-top:1px dashed #D8DCE8;margin:12px 0;padding-top:12px;display:flex;justify-content:space-between;align-items:center;">
            <span style="font-size:12px;font-weight:600;">Total (termasuk pajak)</span>
            <span style="font-size:18px;font-weight:800;color:#E52424;">{format_rupiah(booking['total_bayar'])}</span>
        </div>
        <div style="font-size:10px;color:#8B8B8B;">ID: {booking_id}</div>
    </div>
    """, unsafe_allow_html=True)

with col_form:
    if is_paid:
        st.markdown("""
        <div style="background:#E8F8EF;border-radius:12px;padding:32px;text-align:center;border:1px solid #A7F3D0;">
            <div style="font-size:56px;">✅</div>
            <h2 style="color:#1A7A42;margin:8px 0;">Pembayaran Berhasil!</h2>
            <p style="color:#2D6A4F;">Booking kamu telah dikonfirmasi 🎉</p>
        </div>
        """, unsafe_allow_html=True)
        st.success(f"Konfirmasi dikirim ke {booking['user_email']}")
        bc1, bc2 = st.columns(2)
        with bc1:
            if st.button("🏠 Ke Beranda", use_container_width=True):
                st.session_state.selected_kos = None
                st.session_state.booking_data = None
                st.switch_page("app.py")
        with bc2:
            if st.button("🔍 Cari Kos Lain", use_container_width=True):
                st.session_state.selected_kos = None
                st.session_state.booking_data = None
                st.switch_page("pages/1_Cari_Kos.py")
    else:
        st.markdown("### 💳 Pilih Pembayaran QR")
        st.markdown("Scan QR Code di bawah menggunakan e-wallet atau mobile banking kamu.")

        if "qr_bytes" not in st.session_state or st.session_state.get("qr_booking_id") != booking_id:
            with st.spinner("Membuat QR Code..."):
                qr_bytes, _, qr_payload = generate_payment_qr(
                    booking_id, booking["total_bayar"], booking["user_nama"]
                )
                st.session_state.qr_bytes = qr_bytes
                st.session_state.qr_payload = qr_payload
                st.session_state.qr_booking_id = booking_id

        st.markdown(f"**{format_rupiah(booking['total_bayar'])}**")
        st.caption(f"⏱ Bayar sebelum {booking['expired_at']} (15 menit)")

        col_qr1, col_qr2, col_qr3 = st.columns([1, 2, 1])
        with col_qr2:
            st.image(st.session_state.qr_bytes, width=260)

        st.markdown("""
        <div style="background:#E8F2FC;border-radius:8px;padding:12px;font-size:12px;color:#0064D2;text-align:left;line-height:1.9;margin-top:8px;">
        <b>Cara Bayar:</b><br>
        1. Buka GoPay / OVO / DANA / Mobile Banking<br>
        2. Pilih <b>Scan QR</b><br>
        3. Arahkan kamera ke QR di atas<br>
        4. Konfirmasi pembayaran<br>
        5. Klik tombol di bawah setelah scan
        </div>
        """, unsafe_allow_html=True)
        st.caption(f"Payload: {st.session_state.get('qr_payload', '')}")
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        pc1, pc2, pc3 = st.columns(3)
        with pc1:
            if st.button("🔄 Cek Status Pembayaran", use_container_width=True, type="primary"):
                with st.spinner("Mengecek pembayaran..."):
                    time.sleep(2)
                    simulate_payment_check(booking_id)
                    st.rerun()
        with pc2:
            if st.button("📱 Simulasi Sudah Scan", use_container_width=True):
                with st.spinner("Memproses..."):
                    time.sleep(1)
                    simulate_payment_check(booking_id)
                    st.rerun()
        with pc3:
            if st.button("← Ubah Booking", use_container_width=True):
                st.switch_page("pages/02_Detail_Kos.py")

render_footer()
