import uvicorn
import os
from presentation.app_factory import create_app

app = create_app()

if __name__ == "__main__":
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    reload = os.getenv("API_RELOAD", "true").lower() == "true"
    
    uvicorn.run("presentation.main:app", host=host, port=port, reload=reload)
