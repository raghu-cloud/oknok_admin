from fastapi import APIRouter, Depends, HTTPException, status
from app.config import get_settings
import app.db.schemas as schemas
# from app.utils import client
from app.db.models import Post
from datetime import datetime, timezone
import time

# Get application settings from the configuration module
settings = get_settings()

# Create an APIRouter instance
router = APIRouter()

__all__ = (
    'future_one_min'
)

# create a post
@router.post("/post/create")
async def create():
    newpost=Post(text="Hello",mentions="Hi")
    await Post.create(newpost)
    
    return {"message": "Hello World"}