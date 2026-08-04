# NVIDIA Genai Client Wrapper

A Google GenAI drop-in syntax wrapper for NVIDIA NIM APIs.

## Usage

```python
from nvidia_genai_client import genai

client = genai.Client(api_key = "your_key")
response = client.models.generate_content(
    model = "nvidia/riva-translate-4b-instruct-v2", 
    contents = "Hello"
)
print(response.text)
```