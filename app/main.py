from fastapi import FastAPI
from app.routes.repository_routes import router
from app.routes.chat_routes import router as chat_router


app = FastAPI(
    title="Repository GraphRAG",
)

app.include_router(router)
app.include_router(
    chat_router,
)