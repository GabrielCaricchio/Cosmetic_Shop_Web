from fastapi import APIRouter

from app.api.routes import (
    admin,
    auth,
    cart,
    checkout,
    health,
    orders,
    payments,
    products,
)

api_router = APIRouter()

for tag, route_module in (
    ("auth", auth),
    ("products", products),
    ("cart", cart),
    ("checkout", checkout),
    ("orders", orders),
    ("payments", payments),
    ("admin", admin),
    ("health", health),
):
    api_router.include_router(route_module.router, tags=[tag])
