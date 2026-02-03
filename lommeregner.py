from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import math
import os

app = FastAPI()

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)

app.mount("/static", StaticFiles(directory=static_dir), name="static")


class CalcRequest(BaseModel):
    expression: str


class CalcResponse(BaseModel):
    result: float
    expression: str


def safe_eval(expression: str) -> float:
    """Safely evaluate mathematical expressions"""
    # Remove spaces
    expression = expression.replace(" ", "")
    
    # Allowed characters and functions
    allowed_chars = set("0123456789+-*/.()^")
    if not all(c in allowed_chars or expression[i:i+3] in ["sin", "cos", "tan", "log", "sqrt"] 
               for i, c in enumerate(expression) if c.isalpha()):
        raise ValueError("Ugyldigt tegn i udtryk")
    
    # Replace ^ with **
    expression = expression.replace("^", "**")
    
    # Replace trigonometric and math functions
    expression = expression.replace("sqrt", "math.sqrt")
    expression = expression.replace("sin", "math.sin")
    expression = expression.replace("cos", "math.cos")
    expression = expression.replace("tan", "math.tan")
    expression = expression.replace("log", "math.log10")
    
    try:
        result = eval(expression, {"__builtins__": {}}, {"math": math})
        if isinstance(result, (int, float)):
            return float(result)
        else:
            raise ValueError("Resultatet er ikke et tal")
    except ZeroDivisionError:
        raise ValueError("Division med nul er ikke tilladt")
    except Exception as e:
        raise ValueError(f"Fejl: {str(e)}")


@app.get("/")
async def get_index():
    """Serve the main HTML file"""
    return FileResponse(os.path.join(static_dir, "index.html"))


@app.post("/api/calc")
async def calculate(request: CalcRequest):
    """Calculate the given mathematical expression"""
    try:
        if not request.expression.strip():
            raise ValueError("Tomt udtryk")
        
        result = safe_eval(request.expression)
        return CalcResponse(result=result, expression=request.expression)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Intern serverfejl")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
