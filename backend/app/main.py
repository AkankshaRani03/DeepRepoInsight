from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from app.routes.analyze import router as analyze_router

app = FastAPI(
    title="DeepRepoInsight",
    description="Repository Intelligence & Risk Analysis Platform",
    version="1.0"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# IMPORTANT: Correct templates path (since index.html is in root)
templates = Jinja2Templates(directory="../")   # Points to DeepRepoInsight/ folder


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",      # Directly looking for index.html in root
        context={}
    )


app.include_router(analyze_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting DeepRepoInsight...")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)