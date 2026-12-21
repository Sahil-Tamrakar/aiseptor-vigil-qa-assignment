import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

BASE_URL = "https://vigil-sandbox.vigil-qa-sandbox.workers.dev"
CANDIDATE_KEY = os.getenv("VIGIL_CANDIDATE_KEY")
EXAM_ID = "MOCK-101"
CLIENT_VERSION = "4.2.0"
DEVICE_ID = "laptop-A"
