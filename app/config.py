import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
FRETE_API_KEY = os.getenv("FRETE_API_KEY")

if not GOOGLE_MAPS_API_KEY:
    raise RuntimeError(
        "A variável GOOGLE_MAPS_API_KEY não foi configurada."
    )

if not FRETE_API_KEY:
    raise RuntimeError(
        "A variável FRETE_API_KEY não foi configurada."
    )