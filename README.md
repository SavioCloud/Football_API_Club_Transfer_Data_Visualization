# Soccer Transfers Data Pipeline

Fetches transfer data for top European clubs from [API-Football](https://www.api-football.com/), caches it locally, loads it into MongoDB Atlas, and runs basic analytics.

## Prerequisites

- Python 3.8+
- [API-Football API key](https://www.api-football.com/) (free tier: 100 requests/day)
- [MongoDB Atlas](https://www.mongodb.com/atlas) cluster (free tier works)

## Quick Start

```bash
# 1. Clone and enter the repo
git clone <your-repo-url>
cd Final_Project

# 2. Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Edit .env with your API key and MongoDB URI

# 5. Run the pipeline
python transfers_pipeline.py fetch   # Fetch from API (10 requests)
python transfers_pipeline.py load    # Load into MongoDB
python transfers_pipeline.py stats   # View analytics
```

## Configuration

Create a `.env` file (copy from `.env.example`):

```env
# Required
API_FOOTBALL_KEY=your_api_key_here
MONGO_URI=mongodb+srv://user:pass@cluster.xxxxx.mongodb.net/

# Optional (defaults shown)
BASE_URL=https://v3.football.api-sports.io
DB_NAME=SoccerDataVis
COLLECTION=transfers
CACHE_FILE=raw_transfers.json
RATE_LIMIT_SLEEP=7
```

**Never commit `.env`** — it's in `.gitignore`.

## Commands

| Command | Description | API Calls |
|---------|-------------|-----------|
| `fetch` | Pull transfers for all 10 clubs, save to `raw_transfers.json` | 10 |
| `load`  | Parse JSON, upsert into MongoDB | 0 |
| `stats` | Print summary stats from MongoDB | 0 |

### Fetch (Rate Limited)
Free tier = ~10 requests/minute. The script sleeps 7s between calls (configurable via `RATE_LIMIT_SLEEP`). Takes ~70s.

### Load (Idempotent)
Uses `player_id + date + from_id + to_id` as unique key. Safe to re-run — updates existing, inserts new.

### Stats Output
- Total transfers
- By type (Fee / Loan / Free / Loan return / Unknown)
- In/Out/Net spend per club (disclosed fees only)
- Transfers per year
- Top 10 busiest club pairs
- Top 10 biggest disclosed fees

## Project Structure

```
Final_Project/
├── .env                    # Your secrets (gitignored)
├── .env.example            # Template for .env
├── requirements.txt        # Python dependencies
├── transfers_pipeline.py   # Main pipeline (fetch/load/stats)
├── Football_API.py         # Reusable API client library
└── raw_transfers.json      # Cached API response (gitignored)
```

## Clubs Tracked (TOP_CLUBS)

| ID | Club |
|----|------|
| 42 | Arsenal |
| 50 | Manchester City |
| 40 | Liverpool |
| 33 | Manchester United |
| 49 | Chelsea |
| 541 | Real Madrid |
| 529 | Barcelona |
| 157 | Bayern Munich |
| 85 | Paris Saint Germain |
| 505 | Inter |

*Team IDs from API-Football. Verify with `/teams?search=<name>` if needed.*

## Using `Football_API.py` in Your Own Scripts

```python
from Football_API import search_team, get_transfers, print_transfers

# Find a team ID
data = search_team("Arsenal")
# print_teams(data)  # -> ID: 42

# Get transfers for any team
data = get_transfers(42)
print_transfers(data)
```

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `API_FOOTBALL_KEY not set` | Edit `.env` with your key |
| `pymongo.errors.ServerSelectionTimeoutError` | Check `MONGO_URI`, whitelist your IP in Atlas |
| `429 Too Many Requests` | Increase `RATE_LIMIT_SLEEP` in `.env` |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| Empty stats | Run `fetch` then `load` first |

## License

MIT — use freely for your project.