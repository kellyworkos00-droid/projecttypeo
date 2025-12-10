"""Vercel serverless entrypoint for Kelly OS API"""
from backend.main import app

# Export the FastAPI app instance for Vercel
__all__ = ["app"]
