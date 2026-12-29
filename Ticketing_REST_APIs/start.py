import threading
import webbrowser

import uvicorn

from backend.main import app


if __name__ == "__main__":
    dashboard_url = "http://127.0.0.1:8000/"

    threading.Timer(
        2,
        lambda: webbrowser.open(dashboard_url)
    ).start()

    print("Starting Craftechco Support Desk...")
    print(f"Dashboard: {dashboard_url}")

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000,
        reload=False
    )