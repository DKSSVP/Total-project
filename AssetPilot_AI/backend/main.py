import uvicorn

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from itambox_client import get_all_assets


app = FastAPI(
    title="AssetPilot - IT Asset Management",
    description="IT asset inventory dashboard powered by ITAMbox",
    version="1.0.0"
)


# Allow frontend Live Server to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "AssetPilot backend is running",
        "platform": "ITAMbox",
        "status": "connected"
    }


@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "platform": "ITAMbox"
    }


@app.get("/api/assets")
def list_assets():
    try:
        assets = get_all_assets()

        return {
            "total": len(assets),
            "assets": assets
        }

    except Exception as error:
        print(f"ITAMbox API error: {error}")

        raise HTTPException(
            status_code=502,
            detail="Unable to retrieve inventory from ITAMbox."
        )


if __name__ == "__main__":
    print("\nStarting AssetPilot Backend...")
    print("Dashboard: http://127.0.0.1:5500")
    print("Backend: http://127.0.0.1:8000")
    print("API Documentation: http://127.0.0.1:8000/docs\n")

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        app_dir="backend"
    )