# ⚡ Sharp Recruit v3.5

AI-powered recruiting tools. Less admin. More human.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
streamlit run app.py

# Run tests
python tests/run_tests.py
```

## Features

- 📄 **CV Screener** - AI-powered resume screening
- 📝 **JD Writer** - Generate job descriptions in 2 mins
- 🎤 **Interview Coach** - AI interview analysis
- 📊 **Pipeline** - Kanban candidate tracking
- 📧 **Outreach** - AI-written messages
- 🤖 **AI Assistant** - Chat with your data
- 💰 **Revenue** - Track placements & billing
- 📈 **Market Intel** - Salary benchmarks

## Environment Variables

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
ANTHROPIC_API_KEY=sk-ant-...
```

## Deploy to Railway

1. Push to GitHub
2. Connect Railway to your repo
3. Add environment variables
4. Deploy!

## Database Setup

Run these SQL files in Supabase (in order):
1. `database/schema_migration.sql`
2. `database/schema_extension_v2.sql`

## Testing

```bash
# Run all tests
python tests/run_tests.py

# Quick connectivity check
python tests/run_tests.py --quick

# Test against specific URL
python tests/run_tests.py --url https://your-app.railway.app
```

## Support

- Email: judd@sharphuman.com
- Book a call: calendly.com/sharphuman/60min

---

Built with ❤️ by Sharp Human
