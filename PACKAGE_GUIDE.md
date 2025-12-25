# Sharp Recruit MVP - Complete Deployment Package

## 📁 File Structure for GitHub

```
sharp-app/
├── app.py                    # Main application (v3.5 complete)
├── requirements.txt          # Dependencies
├── nixpacks.toml            # Railway build config
├── VERSION                   # Version number
├── README.md                 # Documentation
├── HELP.md                   # User help guide
│
├── .streamlit/
│   └── config.toml          # Streamlit theme config
│
├── database/
│   ├── schema_migration.sql        # Base schema (run first)
│   └── schema_extension_v2.sql     # v3.5 features (run second)
│
├── tests/
│   ├── test_app.py          # Automated tests
│   ├── test_data/
│   │   ├── sample_cv.pdf    # Test CV file
│   │   └── sample_cv.txt    # Text version
│   └── run_tests.py         # Test runner
│
└── docs/
    ├── DEPLOYMENT.md        # Deployment guide
    └── API.md               # API documentation
```

## 🚀 Deployment Steps

1. Upload all files to GitHub
2. Ensure Railway is connected to repo
3. Set environment variables in Railway
4. Deploy!

## ⚙️ Required Environment Variables

```
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
ANTHROPIC_API_KEY=sk-ant-...
```
