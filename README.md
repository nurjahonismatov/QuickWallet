# QuickWallet — Professional Telegram Digital Wallet Bot (DEMO)

**Tagline:** *Your Money. Your Control. Your Wallet.*

QuickWallet is a fully functional **demo** digital wallet running entirely inside Telegram.  
All balances, cards and transactions are **simulated**. No real money or real bank cards are involved.

## Features

- User registration with validation
- Age restriction (minimum 13 years) with permanent blocking
- Virtual demo wallet (UZS / USD / EUR ready)
- Demo card management (Uzcard, Humo, Visa, Mastercard labels)
- Simulated balance top-ups
- Transaction history with pagination
- User profile
- Multilingual interface (Uzbek, English, Russian)
- Admin panel (statistics, search, block/unblock, broadcast)
- Clean modular architecture
- SQLAlchemy 2 + async PostgreSQL
- Ready for future real payment-provider integration

## Technology Stack

- Python 3.12+
- aiogram 3
- PostgreSQL + asyncpg
- SQLAlchemy 2
- Pydantic Settings
- Redis (optional, prepared)
- python-dotenv

## Project Structure

```
QuickWallet/
├── bot.py                 # Entry point
├── config.py              # Settings
├── requirements.txt
├── .env.example
├── handlers/              # All message & callback handlers
├── keyboards/             # Reply & Inline keyboards
├── database/              # Models, session, queries
├── services/              # Business logic
├── middlewares/           # DB & language middlewares
├── states/                # FSM states
├── locales/               # uz.json, en.json, ru.json
├── utils/                 # Validators, logger
└── tests/
```

## Installation

### 1. Clone / Extract

```bash
cd QuickWallet
```

### 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate   # Linux / macOS
# or
venv\Scripts\activate      # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
BOT_TOKEN=123456:ABC-DEF...          # From @BotFather
ADMIN_IDS=123456789,987654321        # Your Telegram ID(s)
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/quickwallet
REDIS_URL=redis://localhost:6379/0
ENVIRONMENT=development
LOG_LEVEL=INFO
DEFAULT_CURRENCY=UZS
MIN_AGE=13
DEMO_MODE=true
```

### 5. Prepare PostgreSQL

```sql
CREATE DATABASE quickwallet;
CREATE USER quickwallet_user WITH PASSWORD 'yourpassword';
GRANT ALL PRIVILEGES ON DATABASE quickwallet TO quickwallet_user;
```

Update `DATABASE_URL` accordingly.

### 6. Run the bot

```bash
python bot.py
```

On first start the bot automatically creates all required tables.

## Commands

| Command        | Description                  |
|----------------|------------------------------|
| /start         | Start / Registration         |
| /help          | Help                         |
| /wallet        | My Wallet                    |
| /cards         | Manage demo cards            |
| /topup         | Demo balance top-up          |
| /transactions  | Transaction history          |
| /profile       | User profile                 |
| /settings      | Settings                     |
| /language      | Change language              |
| /about         | About QuickWallet            |
| /admin         | Admin dashboard (admins only)|
| /stats         | Bot statistics (admins only) |

## Admin Panel

Only Telegram IDs listed in `ADMIN_IDS` (or records in the `admins` table) can access `/admin`.

Features:
- Dashboard statistics
- Search user by Telegram ID
- Block / Unblock users
- View age restrictions
- Broadcast (demo mode)

## Important Notes

- **This is a DEMO environment.** All money is virtual.
- Never request real card PIN, CVV or bank passwords.
- Age is self-declared and not verified identity.
- For any real-money deployment you must integrate an authorized payment provider and comply with local regulations and age-verification requirements.
- The architecture is prepared for future tokenization and real payment flows.

## License

This project is provided as a demonstration template. Use and modify freely for learning and non-commercial purposes.

---

Made with ❤️ for the Telegram community.
