# VOICE EXPENSE TRACKER — Final MVP Blueprint

---

## Your Stack (€0 additional cost)

- **Hetzner server (4GB RAM)** — Docker, n8n already running
- **Groq API (free tier)** — Whisper transcription + Llama 3.3 70B parsing
- **SQLite** — single file database, zero setup
- **Telegram Bot** — voice input client
- **FastAPI + Docker** — backend deployed on Hetzner

---

## 1. The Concept

You speak into Telegram. The bot transcribes, understands, and either logs the expense or answers your question. English and Slovak, handles your accent.

**Log:** "3 euros cigarettes" → ✓ €3.00 — Cigarettes — 16 Feb 14:32

**Query:** "how much on cigarettes last year?" → €187.50 (63 expenses)

---

## 2. Architecture

```
Telegram Voice Message
    → Hetzner Docker Container
        → Groq Whisper (speech to text)
        → Groq Llama (extract intent + data)
        → LOG: save to SQLite
        → QUERY: run predefined template, return result
    → Telegram reply
```

Everything runs on Hetzner. You develop locally on Mac, deploy via Docker.

---

## 3. Data Flow

1. You hold mic in Telegram, say your expense or question
2. Telegram delivers OGG audio to your bot on Hetzner
3. Bot sends audio to Groq Whisper → gets text
4. Bot sends text to Groq Llama → gets structured JSON
5. JSON has intent: "log" or "query"
   - **LOG:** amount, currency, category, description extracted → saved to SQLite with auto timestamp
   - **QUERY:** query type, category, date range extracted → matched to predefined SQL template → executed → results formatted
6. Bot replies with confirmation or answer

---

## 4. Why These Choices

**Telegram Bot (not app):** Voice messages built in. Works on all your devices. Zero frontend work. Offline messages queue in Telegram and deliver when you reconnect.

**Groq free tier (not self-hosted):** Faster and more accurate than self-hosting on 4GB server. Whisper Large v3 Turbo handles Slovak + accented English. Llama 3.3 70B is excellent at structured extraction. Free tier allows ~14,400 requests/day, you'll use ~20.

**SQLite (not PostgreSQL):** Single file, zero setup, uses minimal RAM on your 4GB server. Handles years of expenses. Easy backup — just copy the file.

**Parameter extraction, NOT SQL generation:** Llama extracts structured parameters (category, date range, query type). Your code fills predefined SQL templates. This prevents hallucinated queries and SQL injection. Llama never writes or sees SQL.

**FastAPI (not just a script):** Gives you proper async handling, easy to add a web dashboard later, structured project. Docker-deployable.

---

## 5. Groq Free Tier Details

**Whisper Large v3 Turbo:**
- Slovak + English with auto language detection
- Handles Slavic accents well
- 216x real-time speed (~0.05s for a 10-second clip)
- Send prompt hint: "euros, cigarettes, Netflix, Bolt, subscription, taxi, coffee, rent, bouldering"

**Llama 3.3 70B Versatile:**
- Extracts amount, currency, category, description from natural speech
- Determines intent (log vs query) and extracts query parameters
- ~30 req/min, ~14,400 req/day on free tier
- Your usage: ~20 req/day = 0.1% of limit

---

## 6. Database

Single SQLite table:

| Field | Type | Description |
|-------|------|-------------|
| id | integer | Auto-incrementing |
| amount | real | 3.00, 15.50, etc. |
| currency | text | EUR (default) |
| category | text | One of 12 categories |
| description | text | What you spent on |
| created_at | timestamp | Auto current date + time |
| language | text | en or sk |
| raw_transcript | text | Original voice transcription |

Indexes on: created_at, category, (category + created_at)

---

## 7. Categories (12 total)

| Category | Catches... |
|----------|-----------|
| Food & Drinks | coffee, lunch, groceries, beer, restaurant |
| Transport | taxi, Bolt, fuel, bus, metro, parking |
| Cigarettes | smokes, cigs, tobacco |
| Subscriptions | Netflix, Spotify, gym, phone plan |
| Shopping | clothes, shoes, Amazon, electronics |
| Entertainment | cinema, games, concerts, bars |
| Housing | rent, electricity, water, internet |
| Health | pharmacy, doctor, dentist |
| Education | courses, books, tutorials |
| Travel | flights, hotels, hostels, visas |
| Gifts | presents, donations |
| Other | anything else |

---

## 8. Bot Commands

| Command | Action |
|---------|--------|
| /start | Welcome + instructions |
| /help | Examples of what to say |
| /today | Today's expense summary |
| /week | This week's summary |
| /month | This month's summary |
| /last | Show last 5 expenses |
| /delete | Delete most recent expense |
| /export | Send CSV file of all expenses |

Plus: voice messages (full pipeline) and text messages (skip Whisper, go straight to Llama).

---

## 9. Security

- **ALLOWED_USER_IDS:** Only your Telegram account can use the bot. Checked on every message.
- **No raw AI SQL:** Llama extracts parameters, code builds queries from templates with parameterized inputs.
- **API keys in .env:** Never in code.
- **Docker volume for database:** Data persists across restarts.

---

## 10. Build Plan

### Phase 1: Core MVP (2-3 days)
- Project structure + Docker setup
- Telegram bot with voice + text handlers
- Groq Whisper integration (transcription)
- Groq Llama integration (parsing with system prompt)
- SQLite database + query templates
- Log + query flow working end to end
- All bot commands
- Security (user ID check)

### Phase 2: Polish (1 week)
- Improve Llama prompt based on real usage
- Better error messages
- Edge case handling (unclear amounts, mixed languages)
- CSV export
- Daily summary messages (optional)

### Phase 3: Web Dashboard (future)
- Simple HTML/JS dashboard served from Hetzner
- Spending charts, history, filters
- Same SQLite database
- Password protected

### Future Ideas
- MCP server integration with Open WebUI
- Budget alerts via Telegram
- Receipt photo OCR
- Multi-currency conversion
- Custom categories via voice
- n8n workflow integration

---

## 11. Offline Behavior

Telegram handles offline queueing natively. You record a voice message offline → Telegram holds it → delivers when you reconnect → bot processes normally. No special offline code needed.

---

## 12. Day 1 Actions

1. Create new Telegram bot via BotFather
2. Have Groq API key ready
3. Give Sonnet the SKILL.md file
4. Build locally on Mac, test with real voice messages
5. Deploy Docker container to Hetzner
6. Start using daily
