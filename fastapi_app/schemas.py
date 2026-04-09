"""
DATA VALIDATION SCHEMAS
These define exactly what data our API accepts and returns.
Like a "contract" between the API and anyone using it.
"""

from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Literal, Optional

class SalaryPredictionRequest(BaseModel):
    """
    What the API expects to receive
    All fields are required and validated
    """
    experience_level: Literal['EN', 'MI', 'SE', 'EX'] = Field(
        ..., 
        description="Experience level: EN=Entry, MI=Mid, SE=Senior, EX=Executive"
    )
    employment_type: Literal['FT', 'PT', 'CT', 'FL'] = Field(
        ...,
        description="Employment type: FT=Full-time, PT=Part-time, CT=Contract, FL=Freelance"
    )
    job_title: Literal['Data Scientist', 'ML Engineer', 'Data Analyst', 'Data Engineer'] = Field(
        ...,
        description="Job title"
    )
    company_size: Literal['S', 'M', 'L'] = Field(
        ...,
        description="Company size: S=Small (1-50), M=Medium (51-500), L=Large (500+)"
    )
    
    @field_validator('job_title')
    @classmethod
    def job_title_must_be_valid(cls, v):
        """Custom validation to ensure job title is recognized"""
        valid_titles = ['Data Scientist', 'ML Engineer', 'Data Analyst', 'Data Engineer']
        if v not in valid_titles:
            raise ValueError(f'Job title must be one of: {", ".join(valid_titles)}')
        return v
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "experience_level": "SE",
                "employment_type": "FT",
                "job_title": "Data Scientist",
                "company_size": "M"
            }
        }
    )

class SalaryPredictionResponse(BaseModel):
    """
    What the API returns
    """
    predicted_salary_usd: float = Field(..., description="Predicted annual salary in USD")
    currency: str = Field(default="USD", description="Currency code")
    model_version: str = Field(default="1.0.0", description="Model version used")
    
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "predicted_salary_usd": 125000.00,
                "currency": "USD",
                "model_version": "1.0.0"
            }
        }
    )


class SalaryAnalysisRequest(BaseModel):
    """Request for multimodal salary analysis with Qwen2.5-VL"""
    
    predicted_salary_usd: float = Field(
        ..., 
        description="Salary prediction in USD",
        gt=0
    )
    experience_level: Literal['EN', 'MI', 'SE', 'EX'] = Field(
        ..., 
        description="Experience level"
    )
    job_title: Literal['Data Scientist', 'ML Engineer', 'Data Analyst', 'Data Engineer'] = Field(
        ...,
        description="Job title"
    )
    chart_image_base64: Optional[str] = Field(
        None,
        description="Optional base64-encoded image for visual analysis (PNG/JPG)"
    )
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "predicted_salary_usd": 125000.00,
                "experience_level": "SE",
                "job_title": "Data Scientist",
                "chart_image_base64": None
            }
        }
    )


class SalaryAnalysisResponse(BaseModel):
    """Response from Qwen2.5-VL multimodal analysis"""
    
    predicted_salary_usd: float = Field(..., description="Original salary prediction")
    analysis: str = Field(..., description="Multimodal analysis from Qwen2.5-VL")
    model_used: str = Field(default="Qwen2-VL-7B-Instruct", description="LLM model used for analysis")
    
    model_config = ConfigDict(
        protected_namespaces=(),
        json_schema_extra={
            "example": {
                "predicted_salary_usd": 125000.00,
                "analysis": "This salary is competitive for a Senior Data Scientist...",
                "model_used": "Qwen2-VL-7B-Instruct"
            }
        }
    )
