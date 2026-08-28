from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import create_tables
from app.routers import auth, users, books, categories, bookmarks, favorites, progress, reviews, history, statistics, recommendations, notifications, admin, goals, achievements, highlights, cart, orders
import json

app = FastAPI(title="ReadSphere API", version="1.0.0")

try:
    origins = json.loads(settings.CORS_ORIGINS)
except (json.JSONDecodeError, TypeError):
    origins = ["http://localhost:5500", "http://127.0.0.1:5500"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/api/users", tags=["Users"])
app.include_router(books.router, prefix="/api/books", tags=["Books"])
app.include_router(categories.router, prefix="/api/categories", tags=["Categories"])
app.include_router(bookmarks.router, prefix="/api/bookmarks", tags=["Bookmarks"])
app.include_router(favorites.router, prefix="/api/favorites", tags=["Favorites"])
app.include_router(progress.router, prefix="/api/progress", tags=["Reading Progress"])
app.include_router(reviews.router, prefix="/api", tags=["Reviews"])
app.include_router(history.router, prefix="/api/history", tags=["Reading History"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["Statistics"])
app.include_router(recommendations.router, prefix="/api/recommendations", tags=["Recommendations"])
app.include_router(notifications.router, prefix="/api/notifications", tags=["Notifications"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(goals.router, prefix="/api/goals", tags=["Goals"])
app.include_router(achievements.router, prefix="/api/achievements", tags=["Achievements"])
app.include_router(highlights.router, prefix="/api/highlights", tags=["Highlights"])
app.include_router(cart.router, prefix="/api/cart", tags=["Cart"])
app.include_router(orders.router, prefix="/api/orders", tags=["Orders"])


@app.on_event("startup")
def startup():
    create_tables()


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "application": "ReadSphere API"}
