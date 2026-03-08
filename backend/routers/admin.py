"""List valid models and get/set pricing. Pricing override is in-memory only."""
from fastapi import APIRouter

from core import DEFAULT_PRICING, VALID_MODELS, set_pricing_override

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/models")
async def get_models():
    return {"models": VALID_MODELS}


@router.post("/pricing")
async def update_pricing(pricing: dict):
    """Update pricing at runtime. Body: model name to config with input_per_1m, output_per_1m, etc."""
    set_pricing_override(pricing)
    return {"status": "ok", "message": "Pricing updated"}


@router.get("/pricing")
async def get_pricing():
    from core import get_pricing_config
    return {"pricing": get_pricing_config()}
