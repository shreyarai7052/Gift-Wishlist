# GiftWish — Production-Ready Wishlist & Gift Registry Web Platform

A modern, full-stack gift registry and wishlist platform built with Python 3.12+, Django 5, HTMX, Tailwind CSS, Pillow, and QRCode.

Guests frequently buy duplicate or unwanted gifts because they lack insight into what the recipients need. GiftWish empowers individuals and couples to publish custom registries (for weddings, birthdays, baby showers, and life moments) accessible through short custom URLs or scannable QR cards, featuring **atomic database row-locking** that guarantees zero duplicate reservations.

---

## 🌟 Key Features

### For Wishlist Owners (Individuals & Couples)
- **Account & Couple Profiles**: Joint names (e.g., *Maya & Leo*), avatar upload with automatic Pillow thumbnail generation, and welcome bio.
- **Multiple Registries**: Create separate registries per occasion (Wedding, Birthday, Baby Shower, Housewarming, etc.) with custom dates.
- **Privacy Controls**: Choose between public shareable links or passcode-protected registries.
- **Surprise Mode**: Toggle guest identity hiding to keep gift-giver names and messages secret until the event!
- **Dynamic Item Management**: Add items with store URLs, estimated prices, images, priorities (Must-Have ⭐ vs. Nice-to-Have), and categories.
- **Group Gifting (Crowdfunding)**: Enable partial contributions towards high-value items with live visual progress bars.
- **Printable Invitation Cards & QR Codes**: Server-side PNG and vector SVG generation formatted for physical wedding/birthday invitation cards (`@media print`).

### For Guests
- **No Sign-Up Required**: Guests browse and reserve items instantly without creating an account.
- **Live Search & Filtering**: Instant category pills, budget brackets (under $25, $25–$50, $50–$100, $100+), and sorting powered by HTMX.
- **Zero Double-Reservations**: Concurrency-safe atomic reservations with `select_for_update()` prevent race conditions when two guests attempt to reserve the final item simultaneously.
- **Real-Time Polling**: Remaining quantities update live in the browser using HTMX polling.
- **Self-Service Management**: Guests receive a secret UUID link allowing them to mark their reservation as purchased or cancel it at any time.

---

## 🏗️ Tech Stack

- **Backend**: Python 3.12 / 3.14 + Django 5 (CBVs, custom user model, Django ORM).
- **Frontend**: Django Templates + [HTMX](https://htmx.org/) + [Tailwind CSS](https://tailwindcss.com/) + Alpine.js.
- **Concurrency & Integrity**: Database row-locking (`select_for_update()`) inside `transaction.atomic()`.
- **Media & QR Generation**: `Pillow` for image scaling, `qrcode` for PNG/SVG output.
- **Configuration & Static Assets**: `django-environ`, `whitenoise`, and `gunicorn`.
- **Testing**: `pytest` + `pytest-django`.

---

## 🚀 Quickstart (Local Development)

### 1. Prerequisites
- Python 3.12+ (tested up to Python 3.14)
- Git

### 2. Setup Virtual Environment
```bash
cd C:\Users\shrey\Desktop\wishlist
python -m venv venv

# Windows PowerShell:
.\venv\Scripts\Activate.ps1

# macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

### 5. Run Migrations & Seed Demo Data
```bash
python manage.py migrate
python manage.py seed_demo
```
> **Demo Owner Account:**
> - **Email**: `maya.leo@example.com`
> - **Password**: `Password123!`
> - **Sample Registry URL**: `http://localhost:8000/w/maya-and-leo-wedding`

### 6. Start Development Server
```bash
python manage.py runserver
```
Visit `http://localhost:8000` in your browser.

---

## 🧪 Running the Pytest Suite

Run all unit, integration, and multi-threaded concurrency tests:
```bash
pytest -v
```

### Concurrency Test Guarantee
`tests/test_concurrency.py` simulates 5 simultaneous threads attempting to book the exact same single remaining unit in parallel. Using `select_for_update()`, exactly 1 transaction succeeds while 4 fail with validation errors, asserting zero over-booking.

---

## 🐳 Production Deployment (Docker + Gunicorn + WhiteNoise + Postgres)

A production-ready `Dockerfile` and `docker-compose.yml` are included.

```bash
docker compose up --build -d
```
This launches:
1. `wishlist_db`: PostgreSQL 16 Alpine
2. `wishlist_web`: Gunicorn server (3 workers, 2 threads) with WhiteNoise serving static files on port 8000.

Run migrations and seed in Docker:
```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py seed_demo
```

---

## 🔮 Future Improvements & Roadmap

1. **Affiliate & Auto-Scraping**: Automatic product metadata extraction (OpenGraph / JSON-LD scraping) to auto-fill title, price, and thumbnail when a host pastes an Amazon, Target, or Shopify URL.
2. **Stripe Cash-Gift Funds**: Integrated Stripe Checkout for group gifting cash funds (honeymoon fund, newborn diaper fund).
3. **Multi-Language Support (i18n)**: Full localization in Spanish, French, and German for destination weddings.
4. **Thank-You Note Tracker**: Built-in address book and exportable thank-you checklist with RSVP status for hosts after the event.
