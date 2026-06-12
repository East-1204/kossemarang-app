import streamlit as st
import uuid
from datetime import datetime, timedelta


def generate_booking_id():
    prefix = "KSB"
    timestamp = datetime.now().strftime("%d%m%y")
    unique = str(uuid.uuid4())[:4].upper()
    return f"{prefix}{timestamp}{unique}"


def init_booking_session():
    if "bookings" not in st.session_state:
        st.session_state.bookings = {}
    if "current_booking" not in st.session_state:
        st.session_state.current_booking = None
    if "payment_status" not in st.session_state:
        st.session_state.payment_status = {}
    if "selected_kos" not in st.session_state:
        st.session_state.selected_kos = None
    if "booking_data" not in st.session_state:
        st.session_state.booking_data = None


def create_booking(kos_data, user_data, durasi, tanggal_masuk):
    booking_id = generate_booking_id()
    total = kos_data["harga"] * durasi

    booking = {
        "booking_id": booking_id,
        "kos_id": kos_data["id"],
        "kos_nama": kos_data["nama"],
        "kos_alamat": kos_data["alamat"],
        "user_nama": user_data["nama"],
        "user_hp": user_data["hp"],
        "user_email": user_data["email"],
        "durasi": durasi,
        "tanggal_masuk": str(tanggal_masuk),
        "tanggal_keluar": (datetime.strptime(str(tanggal_masuk), "%Y-%m-%d") + timedelta(days=30 * durasi)).strftime("%Y-%m-%d"),
        "harga_per_bulan": kos_data["harga"],
        "total_bayar": total,
        "status": "pending",
        "created_at": datetime.now().strftime("%d %B %Y, %H:%M"),
        "expired_at": (datetime.now() + timedelta(minutes=15)).strftime("%H:%M")
    }

    st.session_state.bookings[booking_id] = booking
    st.session_state.current_booking = booking_id
    st.session_state.payment_status[booking_id] = "pending"

    return booking


def simulate_payment_check(booking_id):
    if booking_id in st.session_state.payment_status:
        st.session_state.payment_status[booking_id] = "paid"
        if booking_id in st.session_state.bookings:
            st.session_state.bookings[booking_id]["status"] = "paid"
        return True
    return False


def get_booking(booking_id):
    return st.session_state.bookings.get(booking_id, None)