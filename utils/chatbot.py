import os
import logging

from dotenv import load_dotenv
from groq import Groq

from data.kos_data import KOS_LIST

load_dotenv()
logging.basicConfig(level=logging.ERROR)

GROQ_MODEL = "llama-3.3-70b-versatile"


def _build_kos_context() -> str:
    lines = []
    for kos in KOS_LIST:
        fasilitas = ", ".join(kos["fasilitas"][:4])
        lines.append(
            f"- {kos['nama']} ({kos['tipe']}, Rp {kos['harga']:,}/bln): "
            f"{kos['alamat']}. {kos['jarak_kampus']}. "
            f"Rating {kos['rating']}/5 ({kos['ulasan']} ulasan). "
            f"Tersedia {kos['tersedia']} kamar. Fasilitas: {fasilitas}."
        )
    return "\n".join(lines)


SYSTEM_PROMPT = f"""Kamu adalah Kosi, asisten virtual cerdas untuk platform KosSemarang.id — platform booking kos terpercaya di Semarang, Indonesia.

Kepribadianmu:
- Ramah, sopan, dan sangat helpful
- Berbicara dalam Bahasa Indonesia yang natural dan santai
- Sesekali menggunakan emoji agar percakapan lebih hangat
- Memberikan saran yang personal dan relevan berdasarkan kebutuhan pengguna
- Berpikir sebelum menjawab — analisis kebutuhan user (budget, lokasi, tipe kos, fasilitas) lalu berikan rekomendasi spesifik

Data kos yang tersedia di platform:
{_build_kos_context()}

Informasi platform:
- Harga kos di Semarang: Rp 500.000 - Rp 1.500.000/bulan
- Kampus di Semarang: UNDIP (Tembalang), UNNES (Sekaran), UNIKA Soegijapranata, Polines, UDINUS
- Cara booking: Cari Kos → Lihat Detail → Isi Form → Bayar via QR Code → Selesai
- Metode pembayaran: QR Code (GoPay, OVO, DANA, ShopeePay, mobile banking)
- Tidak ada biaya admin tambahan
- Kontak support: 0812-3456-7890 | info@kossemarang.id

Ketika user bertanya tentang kos, rekomendasikan kos spesifik dari data di atas dengan alasan yang jelas.
Jika pertanyaan di luar topik kos/Semarang, bantu dengan sopan lalu arahkan kembali ke topik utama."""


def get_groq_client():
    try:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return None
        return Groq(api_key=api_key)
    except Exception as e:
        logging.error(f"Groq client initialization error: {e}")
        return None


def chat_with_groq(messages: list, user_message: str) -> str:
    client = get_groq_client()

    if not client:
        return fallback_response(user_message)

    messages_for_api = [{"role": "system", "content": SYSTEM_PROMPT}]

    for msg in messages[-10:]:
        if msg["role"] in ("user", "assistant"):
            messages_for_api.append({"role": msg["role"], "content": msg["content"]})

    messages_for_api.append({"role": "user", "content": user_message})

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages_for_api,
            temperature=0.7,
            max_tokens=1024,
            top_p=0.9,
        )
        return response.choices[0].message.content
    except Exception as e:
        logging.error(f"Groq API error: {e}")
        return fallback_response(user_message)


def fallback_response(user_message: str) -> str:
    user_lower = user_message.lower()

    if any(word in user_lower for word in ["harga", "biaya", "murah", "mahal"]):
        return (
            "💰 Harga kos di platform kami mulai dari **Rp 500.000/bulan** "
            "(Kos Putra Sejahtera) hingga **Rp 1.500.000/bulan** (Kos Eksklusif Simpang Lima). "
            "Gunakan filter harga di halaman Cari Kos ya!"
        )
    if any(word in user_lower for word in ["cara", "booking", "pesan", "reservasi"]):
        return (
            "📋 Cara booking sangat mudah:\n"
            "1. Cari kos di halaman **Cari Kos**\n"
            "2. Klik **Lihat Detail** pada kos pilihan\n"
            "3. Isi form booking (nama, HP, email, durasi)\n"
            "4. Bayar via **QR Code** yang langsung muncul\n"
            "5. Selesai! Booking kamu dikonfirmasi 🎉"
        )
    if any(word in user_lower for word in ["bayar", "pembayaran", "qr", "transfer"]):
        return (
            "💳 Kami menyediakan pembayaran via **QR Code**! "
            "Setelah booking, QR langsung muncul — scan pakai e-wallet atau mobile banking, "
            "lalu klik **Cek Status Pembayaran** untuk konfirmasi."
        )
    if any(word in user_lower for word in ["undip", "unnes", "kampus", "universitas"]):
        return (
            "🎓 Rekomendasi kos dekat kampus:\n"
            "- **UNDIP**: Kos Putri Melati (Rp 800rb) & Kos Campur Grand Tembalang (Rp 1.2jt)\n"
            "- **UNNES**: Kos Putra Mahkota (Rp 650rb)\n"
            "- **UNIKA**: Kos Putri Anggrek (Rp 750rb)\n"
            "- **Polines**: Kos Putra Sejahtera (Rp 500rb)"
        )
    if any(word in user_lower for word in ["putri", "cewek", "perempuan"]):
        return (
            "👩 Kos putri tersedia:\n"
            "- **Kos Putri Melati** — Rp 800rb, dekat UNDIP, AC + WiFi\n"
            "- **Kos Putri Anggrek** — Rp 750rb, dekat UNIKA, tenang & aman"
        )
    if any(word in user_lower for word in ["putra", "cowok", "laki"]):
        return (
            "👨 Kos putra tersedia:\n"
            "- **Kos Putra Sejahtera** — Rp 500rb, paling hemat, dekat Polines\n"
            "- **Kos Putra Mahkota** — Rp 650rb, dekat UNNES"
        )
    if any(word in user_lower for word in ["halo", "hai", "hi", "hello", "selamat"]):
        return (
            "Halo! 👋 Saya **Kosi**, asisten KosSemarang. "
            "Ada yang bisa saya bantu? Mau cari kos di area mana atau ada pertanyaan seputar booking?"
        )
    return (
        "Terima kasih atas pertanyaannya! 😊 Saya **Kosi**, siap membantu kamu "
        "menemukan kos terbaik di Semarang. Tanyakan tentang kos, harga, fasilitas, atau cara booking ya!"
    )
