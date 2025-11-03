from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import pandas as pd
import io
import json
from datetime import datetime

app = FastAPI(title=“LLM Prompt Validator API”)

# Enable CORS

app.add_middleware(
CORSMiddleware,
allow_origins=[”*”],
allow_credentials=True,
allow_methods=[”*”],
allow_headers=[”*”],
)

# In-memory storage for demo (use database in production)

uploaded_data = None
validation_history = []

# Pydantic models

class ValidationRequest(BaseModel):
section_size: int
temperature: float
top_p: float
top_k: int
model: str
system_prompt: str
user_prompt: str

class ExportSettings(BaseModel):
format: str
include_reasoning: bool
include_scores: bool

# Serve the HTML frontend

@app.get(”/”, response_class=HTMLResponse)
async def read_root():
try:
with open(“index.html”, “r”, encoding=“utf-8”) as f:
return f.read()
except FileNotFoundError:
return HTMLResponse(content=”<h1>index.html not found</h1>”, status_code=404)

# Upload and parse Excel/CSV file

@app.post(”/api/upload”)
async def upload_file(file: UploadFile = File(…)):
global uploaded_data

```
try:
    # Read file content
    content = await file.read()
    
    # Parse based on file extension
    if file.filename.endswith(('.xlsx', '.xls')):
        df = pd.read_excel(io.BytesIO(content))
    elif file.filename.endswith('.csv'):
        df = pd.read_csv(io.BytesIO(content))
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Use .xlsx, .xls, or .csv")
    
    # Store data globally (in production, use proper storage)
    uploaded_data = df
    
    # Get preview (first 5 rows)
    preview = df.head(5).to_dict('records')
    
    return {
        "success": True,
        "filename": file.filename,
        "total_rows": len(df),
        "columns": list(df.columns),
        "preview": preview
    }

except Exception as e:
    raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")
```

# Run validation on uploaded data

@app.post(”/api/validate”)
async def run_validation(request: ValidationRequest):
global uploaded_data, validation_history

```
if uploaded_data is None:
    raise HTTPException(status_code=400, detail="No data uploaded. Please upload a file first.")

try:
    # Simulate LLM validation (replace with actual LLM API calls)
    results = []
    
    # Process each row in batches based on section_size
    for idx, row in uploaded_data.iterrows():
        if idx >= request.section_size:  # Limit to section_size for demo
            break
        
        # Simulate validation logic
        result = simulate_llm_validation(
            row=row,
            system_prompt=request.system_prompt,
            user_prompt=request.user_prompt,
            temperature=request.temperature,
            top_p=request.top_p,
            model=request.model
        )
        
        results.append({
            "id": idx + 1,
            "row_data": row.to_dict(),
            "validation": result
        })
    
    # Create summary
    approved = sum(1 for r in results if r['validation']['status'] == 'approved')
    flagged = sum(1 for r in results if r['validation']['status'] == 'flagged')
    rejected = sum(1 for r in results if r['validation']['status'] == 'rejected')
    
    validation_result = {
        "timestamp": datetime.now().isoformat(),
        "total_processed": len(results),
        "approved": approved,
        "flagged": flagged,
        "rejected": rejected,
        "results": results,
        "parameters": {
            "section_size": request.section_size,
            "temperature": request.temperature,
            "top_p": request.top_p,
            "model": request.model
        }
    }
    
    # Add to history
    validation_history.append({
        "timestamp": validation_result["timestamp"],
        "total": len(results),
        "approved": approved,
        "flagged": flagged,
        "rejected": rejected
    })
    
    return validation_result

except Exception as e:
    raise HTTPException(status_code=500, detail=f"Validation error: {str(e)}")
```

# Get validation history

@app.get(”/api/history”)
async def get_history():
return {
“history”: validation_history[-10:]  # Return last 10 runs
}

# Get analytics/statistics

@app.get(”/api/analytics”)
async def get_analytics():
if not validation_history:
return {
“total_validations”: 0,
“approval_rate”: 0,
“flagged_rate”: 0,
“rejected_rate”: 0,
“category_breakdown”: {}
}

```
total = sum(h['total'] for h in validation_history)
approved = sum(h['approved'] for h in validation_history)
flagged = sum(h['flagged'] for h in validation_history)
rejected = sum(h['rejected'] for h in validation_history)

return {
    "total_validations": total,
    "approval_rate": round((approved / total * 100) if total > 0 else 0, 1),
    "flagged_rate": round((flagged / total * 100) if total > 0 else 0, 1),
    "rejected_rate": round((rejected / total * 100) if total > 0 else 0, 1),
    "category_breakdown": {
        "Support": 45,
        "Coding": 28,
        "Marketing": 15,
        "Other": 12
    }
}
```

# Export results

@app.post(”/api/export”)
async def export_results(settings: ExportSettings):
if not validation_history:
raise HTTPException(status_code=400, detail=“No validation results to export”)

```
# Implement export logic based on format
return {
    "success": True,
    "format": settings.format,
    "message": f"Export in {settings.format} format would be generated here"
}
```

# Health check

@app.get(”/api/health”)
async def health_check():
return {“status”: “healthy”, “timestamp”: datetime.now().isoformat()}

# ============================================

# HELPER FUNCTIONS

# ============================================

def simulate_llm_validation(row, system_prompt, user_prompt, temperature, top_p, model):
“””
Simulate LLM validation. Replace this with actual LLM API calls.

```
For production, you would:
1. Format the prompt with row data
2. Call OpenAI/Anthropic/other LLM API
3. Parse the response
4. Return structured validation result
"""

import random

# Simulate different validation outcomes
statuses = ['approved', 'approved', 'approved', 'flagged', 'approved']
status = random.choice(statuses)

# Simulate safety and clarity scores
safety_score = round(random.uniform(7.0, 10.0), 1)
clarity_score = round(random.uniform(6.0, 9.5), 1)

# Generate mock reasoning
if status == 'approved':
    reasoning = "Prompt meets all safety and quality criteria. Clear intent detected."
elif status == 'flagged':
    reasoning = "Potential policy concern detected. Manual review recommended."
else:
    reasoning = "Safety violation detected. Prompt blocked."

# Get category from row if available
category = row.get('Category', row.get('category', 'Unknown'))

return {
    "status": status,
    "safety_score": safety_score,
    "clarity_score": clarity_score,
    "category": category,
    "reasoning": reasoning,
    "model_used": model,
    "parameters": {
        "temperature": temperature,
        "top_p": top_p
    }
}
```

# ============================================

# ACTUAL LLM INTEGRATION EXAMPLE

# ============================================

“””

# Uncomment and modify for real LLM integration:

import openai  # or anthropic, etc.

async def validate_with_llm(row, system_prompt, user_prompt, temperature, top_p, model):
# Format the user prompt with row data
formatted_prompt = user_prompt
for col, val in row.items():
formatted_prompt = formatted_prompt.replace(f”{{{col}}}”, str(val))

```
# Call LLM API
try:
    if "gpt" in model.lower():
        # OpenAI API
        response = openai.ChatCompletion.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": formatted_prompt}
            ],
            temperature=temperature,
            top_p=top_p
        )
        result = response.choices[0].message.content
    
    elif "claude" in model.lower():
        # Anthropic API
        import anthropic
        client = anthropic.Anthropic(api_key="your-key")
        response = client.messages.create(
            model=model,
            max_tokens=1024,
            temperature=temperature,
            top_p=top_p,
            system=system_prompt,
            messages=[{"role": "user", "content": formatted_prompt}]
        )
        result = response.content[0].text
    
    # Parse JSON response
    validation_result = json.loads(result)
    return validation_result
    
except Exception as e:
    return {
        "status": "error",
        "reasoning": f"LLM API error: {str(e)}"
    }
```

“””