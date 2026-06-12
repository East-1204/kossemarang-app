# 🏠 KosSemarang — Platform Booking Kos di Semarang

Website booking kos berbasis **Streamlit** dengan tampilan modern ala tiket.com (biru muda & putih), chatbot AI **Tio** (powered by Groq), dan pembayaran via **QR Code**.

## ✨ Fitur

- 🔍 **Cari Kos** — Filter berdasarkan tipe, harga, dan lokasi
- 📋 **Detail & Booking** — Form booking lengkap dengan kalkulasi otomatis
- 💳 **Pembayaran QR** — QR Code scannable langsung setelah booking
- 🤖 **Tio AI Chatbot** — Asisten cerdas powered by Groq (Llama 3.3)
- 🎨 **UI Modern** — Desain biru muda & putih seperti tiket.com

## 🚀 Cara Menjalankan

### 1. Install dependencies

```bash
cd kosbot-semarang
python3 -m venv .venv
source .venv/bin/activate   # macOS/Linux
python -m pip install -r requirements.txt
```

> **Catatan:** Jika `pip` atau `streamlit` tidak ditemukan setelah `activate`, gunakan `python -m pip` dan `python -m streamlit` sebagai alternatif, atau jalankan `./run.sh`.

### 2. Setup API Key Groq

Buat file `.env` dari template:

```bash
cp .env.example .env
```

Isi `GROQ_API_KEY` dengan key dari [console.groq.com](https://console.groq.com) (gratis).

### 3. Jalankan aplikasi

```bash
streamlit run app.py
# atau
./run.sh
```

Buka browser di `http://localhost:8501`

## 📱 Alur Booking

1. **Beranda** → Cari kos atau lihat rekomendasi
2. **Cari Kos** → Filter & pilih kos
3. **Detail Kos** → Isi form booking → Lanjut ke Pembayaran
4. **Pembayaran** → Scan QR Code → Cek status → Booking dikonfirmasi ✅

## 🤖 Chatbot Tio

Tio menggunakan Groq API dengan model Llama 3.3 untuk respons natural. Jika API key belum diset, Tio tetap bisa menjawab dalam mode offline dengan jawaban preset.

## 📁 Struktur Proyek

```
kosbot-semarang/
├── app.py                  # Halaman beranda
├── pages/
│   ├── 1_Cari_Kos.py       # Pencarian & filter
│   ├── 02_Detail_Kos.py    # Detail & form booking
│   ├── 03_Pembayaran.py    # QR payment
│   └── 04_Tio_Chatbot.py   # AI chatbot
├── data/kos_data.py        # Data dummy kos
├── utils/
│   ├── chatbot.py          # Integrasi Groq
│   ├── qr_generator.py     # Generator QR pembayaran
│   └── booking_manager.py  # Manajemen booking
└── assets/style.css        # Custom styling
```

## 🔒 Catatan

- Data kos bersifat dummy untuk demo
- QR Code berisi payload pembayaran valid yang bisa di-scan HP
- Status pembayaran disimulasikan via tombol "Cek Status" atau "Simulasi Sudah Scan"
