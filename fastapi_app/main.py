import os
import logging

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
import io
import base64

from fastapi_app.schemas import (
    SalaryPredictionRequest,
    SalaryPredictionResponse,
    SalaryAnalysisRequest,
    SalaryAnalysisResponse,
)
from fastapi_app.database import get_db

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MODEL_PATH = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "models", "salary_predictor.pkl")
)
MODEL_VERSION = "1.0.0"

app = FastAPI(
    title="Salary Oracle API",
    description="A salary prediction oracle using ML and LLMs with multimodal analysis",
    version=MODEL_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model not found at {MODEL_PATH}")

    try:
        model = joblib.load(MODEL_PATH)
    except Exception as exc:
        raise RuntimeError(f"Unable to load model: {exc}") from exc

    return model


model = load_model()
db = get_db()
analyzer = None  # Lazy-loaded on demand


def get_analyzer():
    """Lazy-load the Qwen2.5-VL analyzer"""
    global analyzer
    if analyzer is None:
        try:
            from llm_analyzer.qwen_analyzer import SalaryAnalyzer
            logger.info("Loading Qwen2.5-VL analyzer...")
            analyzer = SalaryAnalyzer()
        except Exception as e:
            logger.error(f"Failed to load analyzer: {e}")
            raise HTTPException(status_code=500, detail=f"Failed to load multimodal analyzer: {e}")
    return analyzer


def build_input_frame(request: SalaryPredictionRequest) -> pd.DataFrame:
    exp_map = {"EN": 0, "MI": 1, "SE": 2, "EX": 3}
    size_map = {"S": 0, "M": 1, "L": 2}

    return pd.DataFrame([
        {
            "exp_encoded": exp_map[request.experience_level],
            "employment_type": request.employment_type,
            "job_title": request.job_title,
            "size_encoded": size_map[request.company_size],
        }
    ])


@app.get("/")
async def root():
    return {"message": "Welcome to Salary Oracle API", "version": MODEL_VERSION}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/predict", response_model=SalaryPredictionResponse)
async def predict(request: SalaryPredictionRequest):
    """Predict salary based on job characteristics"""
    try:
        input_df = build_input_frame(request)
        prediction = model.predict(input_df)[0]
        
        predicted_salary = round(float(prediction), 2)
        
        # Store in Supabase
        db.store_prediction(
            experience_level=request.experience_level,
            employment_type=request.employment_type,
            job_title=request.job_title,
            company_size=request.company_size,
            predicted_salary=predicted_salary,
        )
        
        return SalaryPredictionResponse(
            predicted_salary_usd=predicted_salary,
            currency="USD",
            model_version=MODEL_VERSION,
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/analyze", response_model=SalaryAnalysisResponse)
async def analyze_salary(request: SalaryAnalysisRequest):
    """
    Analyze salary prediction using Qwen2.5-VL multimodal model.
    
    Can optionally include a base64-encoded chart image for visual context.
    """
    try:
        analyzer = get_analyzer()
        
        # Decode image if provided
        image_data = None
        chart_image_base64 = None
        if request.chart_image_base64:
            try:
                image_bytes = base64.b64decode(request.chart_image_base64)
                image_data = Image.open(io.BytesIO(image_bytes))
                chart_image_base64 = request.chart_image_base64
            except Exception as e:
                logger.warning(f"Failed to decode image: {e}")
        
        # Perform analysis
        analysis = analyzer.analyze_salary(
            predicted_salary=request.predicted_salary_usd,
            experience_level=request.experience_level,
            job_title=request.job_title,
            image_data=image_data,
        )
        
        # Store in Supabase
        db.store_prediction(
            experience_level=request.experience_level,
            employment_type="N/A",
            job_title=request.job_title,
            company_size="N/A",
            predicted_salary=request.predicted_salary_usd,
            analysis=analysis,
            chart_image=chart_image_base64,
        )
        
        return SalaryAnalysisResponse(
            predicted_salary_usd=request.predicted_salary_usd,
            analysis=analysis,
            model_used="Qwen2-VL-7B-Instruct",
        )
    except Exception as exc:
        logger.error(f"Analysis error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/predict-and-analyze", response_model=SalaryAnalysisResponse)
async def predict_and_analyze(request: SalaryPredictionRequest):
    """
    Predict salary AND analyze it with Qwen2.5-VL in one call.
    """
    try:
        # Get prediction first
        input_df = build_input_frame(request)
        predicted_salary = float(model.predict(input_df)[0])
        
        # Analyze the prediction
        analyzer = get_analyzer()
        analysis = analyzer.analyze_salary(
            predicted_salary=predicted_salary,
            experience_level=request.experience_level,
            job_title=request.job_title,
            image_data=None,
        )
        
        predicted_salary_rounded = round(predicted_salary, 2)
        
        # Store in Supabase
        db.store_prediction(
            experience_level=request.experience_level,
            employment_type=request.employment_type,
            job_title=request.job_title,
            company_size=request.company_size,
            predicted_salary=predicted_salary_rounded,
            analysis=analysis,
        )
        
        return SalaryAnalysisResponse(
            predicted_salary_usd=predicted_salary_rounded,
            analysis=analysis,
            model_used="Qwen2-VL-7B-Instruct",
        )
    except Exception as exc:
        logger.error(f"Predict and analyze error: {exc}")
        raise HTTPException(status_code=500, detail=str(exc)) from exc
