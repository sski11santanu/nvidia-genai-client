# Allows users of the library to instantiate the client in two distinct ways from the same import:
#   - Direct Style: from nvidia_genai_client import Client → client = Client()
#   - Namespace Style: from nvidia_genai_client import genai → client = genai.Client()

from .client import Client

__all__ = ["Client", "genai"]
genai = type('genai', (), {'Client': Client})
