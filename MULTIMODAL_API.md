# Salary Oracle API - Multimodal Integration

## Overview

Salary Oracle now integrates **Qwen2.5-VL**, a powerful multimodal vision-language model from Hugging Face, for advanced salary analysis.

## Architecture

```
┌─────────────────────────┐
│  FastAPI Endpoints      │
├─────────────────────────┤
│ /predict                │ ─► ML Model (Decision Tree)
│ /analyze                │ ─► Qwen2.5-VL Analysis
│ /predict-and-analyze    │ ─► Both ML + LLM
└─────────────────────────┘
         ↓
┌─────────────────────────┐
│   Backend Services      │
├─────────────────────────┤
│ Salary Predictor (ML)   │
│ Qwen Analyzer (LLM)     │
└─────────────────────────┘
```

## Endpoints

### 1. **POST /predict**
Predicts salary based on job characteristics using the ML model.

**Request:**
```json
{
  "experience_level": "SE",
  "employment_type": "FT",
  "job_title": "Data Scientist",
  "company_size": "M"
}
```

**Response:**
```json
{
  "predicted_salary_usd": 125000.50,
  "currency": "USD",
  "model_version": "1.0.0"
}
```

---

### 2. **POST /analyze**
Analyzes a salary prediction using Qwen2.5-VL multimodal model. Can optionally include a chart image for visual context.

**Request:**
```json
{
  "predicted_salary_usd": 125000.50,
  "experience_level": "SE",
  "job_title": "Data Scientist",
  "chart_image_base64": null
}
```

**Response:**
```json
{
  "predicted_salary_usd": 125000.50,
  "analysis": "This salary is competitive for a Senior Data Scientist...",
  "model_used": "Qwen2-VL-7B-Instruct"
}
```

---

### 3. **POST /predict-and-analyze**
Combined endpoint: predicts salary then analyzes it with Qwen2.5-VL in a single call.

**Request:**
```json
{
  "experience_level": "SE",
  "employment_type": "FT",
  "job_title": "Data Scientist",
  "company_size": "M"
}
```

**Response:**
```json
{
  "predicted_salary_usd": 125000.50,
  "analysis": "This salary is competitive for a Senior Data Scientist...",
  "model_used": "Qwen2-VL-7B-Instruct"
}
```

---

## Multimodal Analysis Features

### Text-Only Analysis
The API can analyze salaries using natural language understanding and market knowledge.

### Chart/Image Analysis
Include a base64-encoded image (PNG/JPG) of:
- Salary benchmarking charts
- Market comparison tables
- Industry-specific data visualizations

Qwen2.5-VL will analyze both the salary data and the visual context to provide insight.

**Example with chart:**
```python
import base64
import requests

# Read and encode your chart image
with open('salary_chart.png', 'rb') as f:
    image_base64 = base64.b64encode(f.read()).decode('utf-8')

# Send analysis request with chart
response = requests.post('http://localhost:8000/analyze', json={
    "predicted_salary_usd": 125000,
    "experience_level": "SE",
    "job_title": "Data Scientist",
    "chart_image_base64": image_base64
})

print(response.json()['analysis'])
```

---

## Models Used

1. **Salary Prediction**: XGBoost/Decision Tree trained on Kaggle Data Science Job Salaries dataset
2. **Multimodal Analysis**: `Qwen/Qwen2-VL-7B-Instruct` from Hugging Face

---

## GPU Acceleration

If CUDA is available, Qwen2.5-VL will automatically use GPU for faster analysis. Otherwise, it falls back to CPU.

---

## Error Handling

- If Qwen model fails to load, the `/analyze` endpoint will return a 500 error with details
- Image decode errors are logged but don't prevent analysis (falls back to text-only)
- All errors include descriptive messages for debugging

---

## Next Steps

- [ ] Deploy to a cloud service (AWS/GCP/Azure)
- [ ] Add authentication/API keys
- [ ] Implement salary history tracking
- [ ] Add batch prediction endpoint
- [ ] Create web dashboard for visualization
