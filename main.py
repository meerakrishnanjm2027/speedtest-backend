from fastapi import FastAPI, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import secrets
import time

app = FastAPI(title="Personal Speed Test API")

# --- CORS Configuration ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Helper: Fast Random Data Generation ---
def generate_random_data(size: int):
    chunk_size = 65536
    generated = 0
    while generated < size:
        to_generate = min(chunk_size, size - generated)
        yield secrets.token_bytes(to_generate)
        generated += to_generate

# --- 1. Ping Test ---
@app.get("/ping")
async def ping():
    return {"status": "ok", "timestamp": time.time()}

# --- 2. Download Test (Multi-Thread Ready) ---
@app.get("/download")
async def download(
    size: int = Query(default=25000000), 
    connections: int = Query(default=1)
):
    return StreamingResponse(
        generate_random_data(size), 
        media_type="application/octet-stream",
        headers={"Content-Length": str(size)}
    )

# --- 3. Upload Test ---
@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    return {"received_bytes": len(content)}

# --- 4. Test Configuration ---
@app.get("/config")
async def get_config():
    return {
        "download": {
            "sizes": [1000000, 5000000, 25000000],
            "threads": 4,
            "warmup_time": 2
        },
        "upload": {
            "sizes": [1000000, 5000000, 10000000],
            "threads": 3,
            "warmup_time": 2
        }
    }
