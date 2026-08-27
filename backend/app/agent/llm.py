import os
import json
import logging
from typing import Dict, Any, Optional, Type
from pydantic import BaseModel
from groq import AsyncGroq
from app.core.config import settings

logger = logging.getLogger("growthos.agent.llm")

class LLMProvider:
    """
    Multi-model Groq Provider abstraction layer.
    Supports structured output validation, tool calling, and fallback model handling.
    If GROQ_API_KEY is absent or API fails, uses deterministic structured fallback reasoning.
    """
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY or os.environ.get("GROQ_API_KEY")
        self.client = AsyncGroq(api_key=self.api_key) if self.api_key else None
        self.default_model = settings.DEFAULT_LLM_MODEL
        self.fallback_model = settings.FALLBACK_LLM_MODEL

    async def generate_structured_output(
        self,
        prompt: str,
        system_prompt: str,
        response_schema: Type[BaseModel],
        fallback_data: Optional[Dict[str, Any]] = None
    ) -> BaseModel:
        if not self.client:
            logger.info("No Groq API key configured. Using deterministic structured fallback response.")
            if fallback_data:
                return response_schema.model_validate(fallback_data)
            raise ValueError("No API key and no fallback data provided.")

        for model in [self.default_model, self.fallback_model, "llama-3.3-70b-versatile"]:
            try:
                logger.info(f"Invoking Groq API model {model}...")
                completion = await self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": f"{system_prompt}\nReturn valid JSON matching this schema: {json.dumps(response_schema.model_json_schema())}"},
                        {"role": "user", "content": prompt}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.1
                )
                raw_json = json.loads(completion.choices[0].message.content)
                validated = response_schema.model_validate(raw_json)
                logger.info(f"Successfully generated structured output with model {model}.")
                return validated
            except Exception as e:
                logger.warning(f"Groq API call failed with model {model}: {e}. Retrying fallback model...")

        if fallback_data:
            logger.warning("All Groq API model calls failed. Returning structured fallback.")
            return response_schema.model_validate(fallback_data)
        
        raise RuntimeError("All LLM providers and models failed.")
