# 🎯 Salary Oracle - Quick Reference Card

## 🚀 Start Services (3 terminals)

### Terminal 1: FastAPI
```bash
uv run uvicorn fastapi_app.main:app --reload
# → http://localhost:8000/docs
```

### Terminal 2: Streamlit Dashboard
```bash
uv run streamlit run streamlit_dashboard/app.py
# → http://localhost:8501
```

### Terminal 3: Test Predictions (optional)
```bash
python
```

---

## 📡 Quick API Tests

### Via cURL
```bash
# Predict + Analyze (recommended)
curl -X POST http://localhost:8000/predict-and-analyze \
  -H "Content-Type: application/json" \
  -d '{
    "experience_level": "SE",
    "employment_type": "FT",
    "job_title": "Data Scientist",
    "company_size": "M"
  }'

# Just predict
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "experience_level": "MI",
    "employment_type": "FT",
    "job_title": "Data Analyst",
    "company_size": "S"
  }'

# Check health
curl http://localhost:8000/health
```

### Via Python
```python
import requests

# Make prediction
response = requests.post('http://localhost:8000/predict-and-analyze', json={
    "experience_level": "SE",
    "employment_type": "FT",
    "job_title": "Data Scientist",
    "company_size": "M"
})

print(response.json())
```

### Via Swagger UI
1. Go to http://localhost:8000/docs
2. Click endpoint
3. Click "Try it out"
4. Fill parameters
5. Execute

---

## 📊 Dashboard Quick Facts

| Tab | What It Shows |
|-----|---------------|
| 📊 Distribution | Latest salary + histogram |
| 💼 Jobs | Average by job title |
| 📍 Experience | Salary ranges by level |
| 📈 Timeline | Trends over time |
| 📋 Data | Raw table + LLM analysis |

**Controls:**
- Top-right corner: Refresh interval & data limit
- "🔄 Refresh Data" button for manual update

---

## 💼 Job Title Options
- Data Scientist
- ML Engineer
- Data Analyst
- Data Engineer

## 📍 Experience Levels
- EN = Entry
- MI = Mid-Level
- SE = Senior
- EX = Executive

## 💼 Employment Types
- FT = Full-time
- PT = Part-time
- CT = Contract
- FL = Freelance

## 🏢 Company Sizes
- S = Small
- M = Medium
- L = Large

---

## 🔧 Common Commands

```bash
# Install dependencies
uv sync

# Run model training
uv run python local_pipeline/train_model.py

# Check Python version
uv run python --version

# Run specific file
uv run python fastapi_app/main.py

# Update dependencies
uv pip install <package-name>
```

---

## 📁 Important Files

| File | Purpose |
|------|---------|
| `.env` | Supabase credentials |
| `pyproject.toml` | Dependencies |
| `fastapi_app/main.py` | API endpoints |
| `llm_analyzer/qwen_analyzer.py` | LLM model |
| `streamlit_dashboard/app.py` | Dashboard UI |
| `models/salary_predictor.pkl` | ML model |

---

## 🎯 Predict & Analyze Job Examples

### Example 1: Junior Data Analyst
```json
{
  "experience_level": "EN",
  "employment_type": "FT",
  "job_title": "Data Analyst",
  "company_size": "M"
}
```

### Example 2: Senior ML Engineer at Large Company
```json
{
  "experience_level": "SE",
  "employment_type": "FT",
  "job_title": "ML Engineer",
  "company_size": "L"
}
```

### Example 3: Executive Data Scientist (Freelance)
```json
{
  "experience_level": "EX",
  "employment_type": "FL",
  "job_title": "Data Scientist",
  "company_size": "L"
}
```

---

## 📈 Expected Results

### Typical Salary Ranges by Experience
- **EN:** $50k - $80k
- **MI:** $80k - $120k
- **SE:** $120k - $160k
- **EX:** $160k - $250k+

### Model Accuracy
- **R² Score:** 0.85-0.95
- **Average Error:** ±$15k
- **Confidence:** High on similar roles

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| Port 8000 in use | `uv run uvicorn ... --port 8001` |
| Supabase not found | Check `.env` credentials |
| No dashboard data | Make predictions first, wait 5s |
| GPU not detected | Set `CUDA_VISIBLE_DEVICES=0` |
| Qwen loading slow | First load is 15GB download |

---

## 📊 Dashboard Data Queries

### Filter in Dashboard
- Use sidebar "Data Limit" dropdown
- Auto-refresh every N seconds
- Manual refresh with "🔄" button

### Export Data
Via API (add to FastAPI):
```python
# Add endpoint to export to CSV
@app.get("/export-csv")
async def export():
    df = db.get_all_predictions(limit=1000)
    return df.to_csv()
```

---

## 🔐 Credentials to Setup

### .env File
```env
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJxxx...
```

### Get Credentials
1. Go to supabase.com
2. Create project
3. Copy URL from Settings
4. Copy Anon Key from Settings
5. Add to `.env`

---

## 📱 Mobile Access

### Local Network
```
http://<your-ip>:8000  (API)
http://<your-ip>:8501  (Dashboard)
```

### Production Deployment
- Deploy FastAPI to Render/Railway
- Deploy Dashboard to Streamlit Cloud
- Update `.env` FASTAPI_URL

---

## 🎓 Learning Resources

- **FastAPI:** https://fastapi.tiangolo.com
- **Streamlit:** https://docs.streamlit.io
- **Supabase:** https://supabase.com/docs
- **Qwen Model:** https://huggingface.co/Qwen/Qwen2-VL-7B-Instruct
- **XGBoost:** https://xgboost.readthedocs.io

---

## ⚡ Performance Tips

1. **First LLM call is slow** (model load ~30s)
2. **Subsequent calls are fast** (5-15s depending on hardware)
3. **Use GPU if available** (10x faster)
4. **Dashboard caches data** (refresh manually if needed)
5. **Supabase queries are indexed** (fast responses)

---

## 🎯 Production Checklist

- [ ] Set up Supabase project
- [ ] Update `.env` with real credentials
- [ ] Run `uv sync` to ensure dependencies
- [ ] Test API endpoints in Swagger
- [ ] Make test predictions
- [ ] Verify dashboard displays data
- [ ] Deploy API (Render/Railway)
- [ ] Deploy Dashboard (Streamlit Cloud)
- [ ] Set environment variables in deployment
- [ ] Test end-to-end flow

---

## 📞 Support

**Documentation:**
- README.md - Full overview
- SETUP_GUIDE.md - Detailed setup
- MULTIMODAL_API.md - API documentation
- INTEGRATION_COMPLETE.md - Integration summary

**Common Issues:**
Check SETUP_GUIDE.md troubleshooting section

---

**Keep this card handy! 📌**

*Last Updated: April 2026*
