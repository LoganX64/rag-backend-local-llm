# run_server.py

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",  # assuming your FastAPI app is in main.py as `app`
        host="0.0.0.0",
        port=8000,
        reload=True  # turn off in production
    )
