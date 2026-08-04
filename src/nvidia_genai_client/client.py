import os
import requests

import json
from typing import Any, Union, Type


URL = "https://integrate.api.nvidia.com/v1/chat/completions"

# Check if Pydantic is installed to support passing model classes safely
try:
    from pydantic import BaseModel
    HAS_PYDANTIC = True
except ImportError:
    BaseModel = Any
    HAS_PYDANTIC = False


class ResponseWrapper:
    def __init__(self, text):
        self.text = text

class ModelsWrapper:
    def __init__(self, api_key, url = URL):
        self.api_key = api_key
        self.url = url

    def generate_content(self, model, contents, response_schema: Union[Type[BaseModel], dict, None] = None, **kwargs):
        headers = {
            "accept": "application/json",
            "content-type": "application/json",
            "authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": model,
            "messages": [{"role": "user", "content": contents}],
        }
        payload.update(kwargs)

        # Handle Structured Output Schema Conversion
        if response_schema:
            json_schema = None
            
            # Case A: User passed a Pydantic class
            if HAS_PYDANTIC and isinstance(response_schema, type) and issubclass(response_schema, BaseModel):
                json_schema = response_schema.model_json_schema()
            # Case B: User passed a raw JSON schema dictionary
            elif isinstance(response_schema, dict):
                json_schema = response_schema
            else:
                raise TypeError("response_schema must be a Pydantic BaseModel class or a dictionary.")

            # NVIDIA NIM API uses 'guided_json' for structural tracking
            if json_schema:
                payload["guided_json"] = json_schema

        response = requests.post(self.url, json = payload, headers = headers)
        response.raise_for_status()
        response_json = response.json()

        try:
            generated_text = response_json["choices"][0]["message"]["content"]
            return ResponseWrapper(generated_text)
        except (KeyError, IndexError):
            raise ValueError(f"Unexpected API response structure: {response_json}")

class Client:
    def __init__(self, api_key = ""):
        self.api_key = (
            api_key or 
            os.environ.get("NVIDIA_NIM_API_KEY") or 
            os.environ.get("NVIDIA_API_KEY")
        )

        if not self.api_key:
            raise ValueError("API key must be provided.")

        self.models = ModelsWrapper(self.api_key)
