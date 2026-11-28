from fastapi import APIRouter
from app.core.config import settings


mock_status_router = APIRouter()


@mock_status_router.get("/mock-status")
async def get_mock_status():
    """Tell the frontend which paid third-party APIs are replaced by mock data,
    so it can show users a demo notice."""
    return {
        "gemini": settings.USE_MOCK_AI,
        # /products/search always serves products.json for now
        # (the real Amazon Search API code is commented out in services/products.py)
        "amazon_search": True,
    }
