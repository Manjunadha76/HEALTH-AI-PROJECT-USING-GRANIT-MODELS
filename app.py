import uvicorn
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
import logging

# --- Configuration ---
MODEL_NAME = "ibm-granite/granite-3.3-2b-instruct"
app = FastAPI(title="HealthAI")

# --- Setup Logging ---
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# --- Model Loading (Optimized for Low-End Laptops) ---
logger.info("Loading Granite-3.3-2b-instruct... This may take a moment.")

try:
    # Determine device (MPS for Mac, CUDA for Nvidia, CPU for others)
    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    logger.info(f"Running on device: {device}")

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    
    # Load model. torch_dtype=torch.float32 is safest for CPU only machines.
    # If you have a GPU, change to torch.float16 for speed.
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        device_map=device,
        torch_dtype=torch.float32, 
        low_cpu_mem_usage=True
    )
    logger.info("Model loaded successfully.")

except Exception as e:
    logger.error(f"Failed to load model: {e}")
    raise e

# --- Data Models ---
class ChatRequest(BaseModel):
    message: str
    history: list = []

class DiseaseRequest(BaseModel):
    symptoms: str

class TreatmentRequest(BaseModel):
    condition: str
    patient_details: str

# --- Helper Function for Generation ---
def generate_response(prompt_text, max_tokens=256):
    inputs = tokenizer(prompt_text, return_tensors="pt").to(device)
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs, 
            max_new_tokens=max_tokens,
            temperature=0.7,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )
    
    response = tokenizer.decode(outputs[0], skip_special_tokens=True)
    # Simple post-processing to remove the input prompt from the output
    return response.replace(prompt_text, "").strip()

# --- Routes ---

# Mount static files (CSS, JS)
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    # Granite Instruct format
    prompt = f"<|system|>\nYou are a helpful medical assistant. Provide clear, concise health advice. Always advise consulting a doctor for serious issues.\n<|user|>\n{request.message}\n<|assistant|>\n"
    response = generate_response(prompt)
    return {"response": response}

@app.post("/api/predict")
async def predict_disease(request: DiseaseRequest):
    prompt = f"<|system|>\nYou are a diagnostic assistant. Analyze the symptoms and suggest potential conditions with probabilities.\n<|user|>\nPatient Symptoms: {request.symptoms}\nProvide a list of potential conditions and advice.\n<|assistant|>\n"
    response = generate_response(prompt, max_tokens=300)
    return {"prediction": response}

@app.post("/api/treatment")
async def generate_treatment(request: TreatmentRequest):
    prompt = f"<|system|>\nYou are a medical planner. Create a treatment plan including medication (generic), lifestyle changes, and diet.\n<|user|>\nCondition: {request.condition}\nPatient Details: {request.patient_details}\n<|assistant|>\n"
    response = generate_response(prompt, max_tokens=400)
    return {"plan": response}

@app.get("/api/analytics")
async def get_analytics():
    # Mock data for the dashboard (since we don't have a real database yet)
    return {
        "heart_rate": [72, 75, 71, 78, 80, 74, 72],
        "bp_systolic": [120, 118, 122, 125, 120, 119, 121],
        "dates": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "insight": "Your heart rate and blood pressure are within healthy ranges this week."
    }

if __name__ == "__main__":
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)