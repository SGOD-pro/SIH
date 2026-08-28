"""
lambda_handler.py

AWS Lambda entrypoint — wraps FastAPI app with Mangum.
This file is at the backend root so Lambda can find it directly.
"""
from mangum import Mangum

from app.main import app

handler = Mangum(app, lifespan="off")
