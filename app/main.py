from fastapi import FastAPI
from app.routers import auth, products ,orders

app = FastAPI(title="Marketplace API")

app.include_router(auth.router)

app.include_router(auth.router)
app.include_router(products.router)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(orders.router)