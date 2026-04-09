"""
QWEN2.5-VL MULTIMODAL ANALYZER
Analyzes salary predictions using Qwen2.5-VL for visual and contextual insights.
"""

import torch
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from PIL import Image
import io
import base64
import logging
from typing import Optional, Union

logger = logging.getLogger(__name__)


class SalaryAnalyzer:
    """Wrapper for Qwen2.5-VL multimodal analysis of salary predictions"""

    def __init__(self, model_name: str = "Qwen/Qwen2-VL-7B-Instruct"):
        """
        Initialize the Qwen2.5-VL model for salary analysis.

        Args:
            model_name: Hugging Face model ID
        """
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = None
        self.processor = None
        self._load_model()

    def _load_model(self):
        """Load the model and processor from Hugging Face"""
        try:
            logger.info(f"Loading {self.model_name} on {self.device}...")
            self.processor = AutoProcessor.from_pretrained(self.model_name)
            self.model = Qwen2VLForConditionalGeneration.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                device_map="auto",
                trust_remote_code=True,
            )
            logger.info("✅ Qwen2.5-VL loaded successfully")
        except Exception as e:
            logger.error(f"❌ Error loading Qwen2.5-VL: {e}")
            raise

    def analyze_salary(
        self,
        predicted_salary: float,
        experience_level: str,
        job_title: str,
        image_data: Optional[Union[bytes, Image.Image]] = None,
    ) -> str:
        """
        Analyze a salary prediction using multimodal context.

        Args:
            predicted_salary: Predicted salary in USD
            experience_level: Experience level code (EN, MI, SE, EX)
            job_title: Job title
            image_data: Optional image data (bytes or PIL.Image) for visual analysis

        Returns:
            Analysis text from Qwen2.5-VL
        """
        if self.model is None:
            raise RuntimeError("Model not loaded. Try reinitializing.")

        # Convert bytes to PIL Image if needed
        if isinstance(image_data, bytes):
            image_data = Image.open(io.BytesIO(image_data))

        # Build analysis prompt
        prompt = self._build_prompt(predicted_salary, experience_level, job_title)

        try:
            # Prepare inputs
            if image_data is not None:
                inputs = self.processor(
                    text=prompt,
                    images=image_data,
                    return_tensors="pt",
                ).to(self.device)
            else:
                # Text-only analysis
                inputs = self.processor(
                    text=prompt,
                    return_tensors="pt",
                ).to(self.device)

            # Generate analysis
            with torch.no_grad():
                output_ids = self.model.generate(
                    **inputs,
                    max_new_tokens=512,
                    temperature=0.7,
                )

            # Decode response
            analysis = self.processor.batch_decode(
                output_ids, skip_special_tokens=True
            )[0]
            return analysis

        except Exception as e:
            logger.error(f"Error during analysis: {e}")
            raise

    def _build_prompt(
        self, salary: float, experience: str, job_title: str
    ) -> str:
        """Build a prompt for salary analysis"""
        exp_map = {"EN": "Entry Level", "MI": "Mid-Level", "SE": "Senior", "EX": "Executive"}
        exp_label = exp_map.get(experience, experience)

        prompt = f"""
You are a salary market analyst. Analyze this data science job salary prediction:

**Predicted Salary:** ${salary:,.2f} USD
**Job Title:** {job_title}
**Experience Level:** {exp_label}

Provide a concise analysis covering:
1. Market competitiveness of this salary
2. Whether it aligns with typical market rates for this role and experience level
3. Key factors that might influence this salary
4. Recommendations for salary negotiation

Keep your analysis to 2-3 paragraphs.
"""
        return prompt

    def analyze_salary_with_chart(
        self,
        predicted_salary: float,
        experience_level: str,
        job_title: str,
        chart_image: Union[bytes, Image.Image],
    ) -> str:
        """
        Analyze salary prediction along with a visual chart for context.

        Args:
            predicted_salary: Predicted salary in USD
            experience_level: Experience level code
            job_title: Job title
            chart_image: Chart image (bytes or PIL.Image) showing market data

        Returns:
            Analysis that incorporates visual data
        """
        return self.analyze_salary(
            predicted_salary=predicted_salary,
            experience_level=experience_level,
            job_title=job_title,
            image_data=chart_image,
        )


# Global analyzer instance (lazy loaded)
_analyzer = None


def get_analyzer() -> SalaryAnalyzer:
    """Get or create the global analyzer instance"""
    global _analyzer
    if _analyzer is None:
        _analyzer = SalaryAnalyzer()
    return _analyzer
