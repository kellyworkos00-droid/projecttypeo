"""Vercel serverless entrypoint for Kelly OS API"""
import sys
from pathlib import Path

# Add parent directory to path so we can import backend
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.main import app

# Vercel will serve this as an ASGI application


