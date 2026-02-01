from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import create_tables
from controllers import category_router, product_router, sale_router, order_router
from config import BACKEND_PORT
import uvicorn

app = FastAPI(title="Board Games ERP API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(category_router)
app.include_router(product_router)
app.include_router(sale_router)
app.include_router(order_router)


@app.on_event("startup")
def startup_event():
    create_tables()
    print("Tables created successfully")


@app.get("/")
def root():
    return {"message": "Board Games ERP API"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=BACKEND_PORT, reload=True)

