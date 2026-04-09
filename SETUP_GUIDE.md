# Salary Oracle - Complete Setup Guide

## 🚀 Quick Start

### 1. Setup Supabase Database

#### Create Supabase Project
1. Go to [supabase.com](https://supabase.com)
2. Sign up or log in
3. Create a new project
4. Copy your **Project URL** and **Anon Key**

#### Create `predictions` Table
In Supabase SQL Editor, run:

```sql
CREATE TABLE predictions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  experience_level VARCHAR(50),
  employment_type VARCHAR(50),
  job_title VARCHAR(255),
  company_size VARCHAR(50),
  predicted_salary DECIMAL(10, 2),
  analysis TEXT,
  chart_image TEXT,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Create indexes for faster queries
CREATE INDEX idx_job_title ON predictions(job_title);
CREATE INDEX idx_created_at ON predictions(created_at DESC);
CREATE INDEX idx_salary ON predictions(predicted_salary);
```

#### Update `.env` File

Replace the placeholder values in `.env`:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key-here
FASTAPI_URL=http://localhost:8000
```

---

### 2. Run the Complete Stack

#### Terminal 1: FastAPI Server
```bash
cd salary-oracle
uv run uvicorn fastapi_app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health

#### Terminal 2: Streamlit Dashboard
```bash
cd salary-oracle
uv run streamlit run streamlit_dashboard/app.py
```

The dashboard will open at: http://localhost:8501

---

### 3. Make Test Predictions

#### Using Python
```python
import requests

response = requests.post('http://localhost:8000/predict-and-analyze', json={
    "experience_level": "SE",
    "employment_type": "FT",
    "job_title": "Data Scientist",
    "company_size": "M"
})

print(response.json())
```

#### Using cURL
```bash
curl -X POST http://localhost:8000/predict-and-analyze \
  -H "Content-Type: application/json" \
  -d '{
    "experience_level": "SE",
    "employment_type": "FT",
    "job_title": "Data Scientist",
    "company_size": "M"
  }'
```

#### Via API Documentation
1. Go to http://localhost:8000/docs
2. Find the `/predict-and-analyze` endpoint
3. Click "Try it out"
4. Fill in the parameters
5. Execute

---

## 📊 Dashboard Features

### Key Sections

1. **📊 Distribution Tab**
   - Latest prediction gauge chart
   - Salary distribution histogram
   - Visual comparison with average

2. **💼 By Job Title Tab**
   - Average salary by job title
   - Color-coded salary ranges
   - Breakdown table with count/min/max

3. **📍 By Experience Tab**
   - Box plots showing salary ranges
   - Entry → Executive progression
   - Quartile analysis

4. **📈 Timeline Tab**
   - Salary trends over time
   - Day-by-day average tracking
   - Historical growth patterns

5. **📋 Data Tab**
   - Raw data table with filters
   - LLM analysis samples
   - Expandable analysis cards

---

## 🔌 API Endpoints

### POST /predict
Predict salary from job characteristics.

**Request:**
```json
{
  "experience_level": "SE",
  "employment_type": "FT",
  "job_title": "Data Scientist",
  "company_size": "M"
}
```

**Response:** `SalaryPredictionResponse`
```json
{
  "predicted_salary_usd": 125000.50,
  "currency": "USD",
  "model_version": "1.0.0"
}
```

---

### POST /predict-and-analyze
Predict salary AND get multimodal LLM analysis.

**Same request as `/predict`**

**Response:** `SalaryAnalysisResponse`
```json
{
  "predicted_salary_usd": 125000.50,
  "analysis": "This salary is competitive for a Senior Data Scientist...",
  "model_used": "Qwen2-VL-7B-Instruct"
}
```

---

### POST /analyze
Analyze a salary prediction using multimodal LLM (with optional images).

**Request:**
```json
{
  "predicted_salary_usd": 125000,
  "experience_level": "SE",
  "job_title": "Data Scientist",
  "chart_image_base64": null
}
```

**Response:** `SalaryAnalysisResponse`

---

## 🗄️ Database Schema

### `predictions` Table

| Column | Type | Description |
|--------|------|-------------|
| id | UUID | Primary key |
| experience_level | VARCHAR | EN, MI, SE, EX |
| employment_type | VARCHAR | FT, PT, CT, FL |
| job_title | VARCHAR | Job title |
| company_size | VARCHAR | S, M, L |
| predicted_salary | DECIMAL | Salary in USD |
| analysis | TEXT | LLM multimodal analysis |
| chart_image | TEXT | Base64-encoded chart image |
| created_at | TIMESTAMP | Record creation time |

---

## 💾 Data Flow

```
┌─────────────────────────────────────────────────────────────┐
│                      User Makes Request                      │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │  FastAPI Server │
                    └────────┬────────┘
                             │
                    ┌────────┴────────┐
                    ▼                 ▼
                 ML Model        Qwen2.5-VL
              (Prediction)      (Analysis)
                    │                 │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │    Supabase      │  ◄── Stored Here
                    │   Database       │
                    └────────┬────────┘
                             │
                             ▼
                    ┌──────────────────┐
                    │  Streamlit       │  ◄── Visualized Here
                    │  Dashboard       │
                    └──────────────────┘
```

---

## 🚀 Deployment

### Deploy FastAPI (Render.com / Railway)
1. Push code to GitHub
2. Connect repository to Render/Railway
3. Set environment variables (SUPABASE_URL, SUPABASE_KEY)
4. Deploy

### Deploy Streamlit (Streamlit Cloud)
1. Push code to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Deploy from repository
4. Set secrets: SUPABASE_URL, SUPABASE_KEY

---

## 🆘 Troubleshooting

### "No module named 'streamlit'"
```bash
uv sync  # Reinstall dependencies
```

### "Failed to connect to Supabase"
- Check `.env` has correct SUPABASE_URL and SUPABASE_KEY
- Ensure Supabase project is active
- Check internet connection

### "No predictions found"
- Make API requests to populate database
- Check Supabase table has data
- Wait 5-10 seconds for data to sync

### Qwen model not loading
- Ensure you have 8GB+ VRAM
- GPU highly recommended (CUDA)
- Model downloads ~15GB on first use

---

## 📞 Support

For issues or questions:
1. Check the [FastAPI docs](http://localhost:8000/docs)
2. Review [Supabase documentation](https://supabase.com/docs)
3. Check [Streamlit docs](https://docs.streamlit.io)

---

**Happy predicting! 🎉**
