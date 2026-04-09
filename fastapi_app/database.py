"""
SUPABASE DATABASE INTEGRATION
Stores salary predictions and LLM analyses for dashboard visualization.
"""

import os
import logging
from datetime import datetime
from typing import Optional, Dict, Any

from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


class SupabaseDB:
    """Supabase database client for storing salary predictions"""

    def __init__(self):
        if not SUPABASE_URL or not SUPABASE_KEY:
            logger.warning("Supabase credentials not configured")
            self.client = None
            return

        try:
            self.client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
            logger.info("✅ Connected to Supabase")
        except Exception as e:
            logger.error(f"❌ Failed to connect to Supabase: {e}")
            self.client = None

    def store_prediction(
        self,
        experience_level: str,
        employment_type: str,
        job_title: str,
        company_size: str,
        predicted_salary: float,
        analysis: Optional[str] = None,
        chart_image: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """
        Store a salary prediction and analysis in Supabase.

        Args:
            experience_level: Job experience level
            employment_type: Type of employment
            job_title: Job title
            company_size: Company size category
            predicted_salary: Predicted salary in USD
            analysis: Optional LLM analysis text
            chart_image: Optional base64-encoded chart image

        Returns:
            Inserted record or None if failed
        """
        if self.client is None:
            logger.warning("Supabase not configured, skipping storage")
            return None

        try:
            record = {
                "experience_level": experience_level,
                "employment_type": employment_type,
                "job_title": job_title,
                "company_size": company_size,
                "predicted_salary": predicted_salary,
                "analysis": analysis,
                "chart_image": chart_image,
                "created_at": datetime.utcnow().isoformat(),
            }

            response = self.client.table("predictions").insert(record).execute()
            logger.info(f"✅ Prediction stored: {record}")
            return response.data[0] if response.data else None

        except Exception as e:
            logger.error(f"❌ Error storing prediction: {e}")
            return None

    def get_all_predictions(self, limit: int = 100) -> list:
        """Retrieve all stored predictions"""
        if self.client is None:
            return []

        try:
            response = self.client.table("predictions").select("*").limit(limit).order(
                "created_at", desc=True
            ).execute()
            return response.data or []
        except Exception as e:
            logger.error(f"Error retrieving predictions: {e}")
            return []

    def get_predictions_by_job(self, job_title: str, limit: int = 50) -> list:
        """Get predictions filtered by job title"""
        if self.client is None:
            return []

        try:
            response = (
                self.client.table("predictions")
                .select("*")
                .eq("job_title", job_title)
                .limit(limit)
                .order("created_at", desc=True)
                .execute()
            )
            return response.data or []
        except Exception as e:
            logger.error(f"Error retrieving job predictions: {e}")
            return []

    def get_salary_statistics(self) -> Dict[str, Any]:
        """Get salary statistics from stored predictions"""
        predictions = self.get_all_predictions(limit=1000)

        if not predictions:
            return {}

        salaries = [p["predicted_salary"] for p in predictions]
        
        return {
            "count": len(salaries),
            "average": sum(salaries) / len(salaries),
            "min": min(salaries),
            "max": max(salaries),
            "median": sorted(salaries)[len(salaries) // 2],
        }


# Global database instance
db = SupabaseDB()


def get_db() -> SupabaseDB:
    """Get the database instance"""
    return db
