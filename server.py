import uvicorn
from src.app.app import app


if __name__ == "__main__":
    uvicorn.run(app="server:app", host="localhost", port=8000, log_level="info", reload=True)