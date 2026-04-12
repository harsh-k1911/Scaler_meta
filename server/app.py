"""
FastAPI server for Cancer Detective Environment.
Provides REST API endpoints for environment interaction.
"""
print("🚀 FASTAPI APP STARTED")
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Dict, Any, Optional
import uvicorn

from src.environment import CancerDetectionEnv
from src.models import Action


# Request/Response models
class StepRequest(BaseModel):
    """Request model for /step endpoint."""
    action: int
    
    class Config:
        schema_extra = {
            "example": {
                "action": 0
            }
        }


class ResetResponse(BaseModel):
    """Response model for /reset endpoint."""
    observation: Dict[str, Any]
    message: str


class StepResponse(BaseModel):
    """Response model for /step endpoint."""
    observation: Dict[str, Any]
    reward: float
    done: bool
    info: Dict[str, Any]


# Initialize FastAPI app
app = FastAPI(
    title="Early Cancer Detective API",
    description="OpenEnv-compliant API for cancer detection agent environment",
    version="1.0.0"
)

import os

# Robust static directory resolution
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")

# Mount static files for CSS/JS access at /static/*
if os.path.exists(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
async def ui_root():
    """Serve the web UI for the application."""
    index_path = os.path.join(STATIC_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    # Fallback if index.html is missing
    return JSONResponse(
        content={"error": "UI index.html not found in static directory"}, 
        status_code=404
    )

# Global environment instance
env: Optional[CancerDetectionEnv] = None


def get_env() -> CancerDetectionEnv:
    """Get or create environment instance."""
    global env
    if env is None:
        env = CancerDetectionEnv(
            difficulty='medium',
            max_patients=100,
            random_seed=42
        )
    return env


@app.get("/api/info")
async def api_info():
    """Endpoint with API information."""
    return {
        "name": "Early Cancer Detective API",
        "version": "1.0.0",
        "description": "OpenEnv-compliant cancer detection environment",
        "endpoints": {
            "/health": "Health check",
            "/reset": "Reset environment and get initial observation",
            "/step": "Take action and get next state",
            "/state": "Get current environment state",
            "/info": "Get environment information"
        }
    }


@app.get("/health")
async def health():
    """
    Health check endpoint.
    Returns status and environment information.
    """
    try:
        current_env = get_env()
        return {
            "status": "ok",
            "environment": "CancerDetectionEnv",
            "difficulty": current_env.difficulty,
            "max_patients": current_env.max_patients,
            "episode_active": current_env.episode_active
        }
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "message": str(e)
            }
        )


@app.get("/reset")
async def reset_get(difficulty: str = "medium", seed: int = 42):
    """
    Reset environment and return initial observation (GET).
    
    Args:
        difficulty: Difficulty level ('easy', 'medium', 'hard')
        seed: Random seed for reproducibility
        
    Returns:
        Initial patient observation
    """
    global env
    
    try:
        # Create new environment with specified parameters
        env = CancerDetectionEnv(
            difficulty=difficulty,
            max_patients=100,
            random_seed=seed
        )
        
        observation = env.reset()
        
        return ResetResponse(
            observation=observation,
            message=f"Environment reset with difficulty={difficulty}, seed={seed}"
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reset failed: {str(e)}")


class ResetRequest(BaseModel):
    """Optional request body for POST /reset endpoint."""
    difficulty: str = "medium"
    seed: int = 42

    class Config:
        schema_extra = {
            "example": {
                "difficulty": "medium",
                "seed": 42
            }
        }


@app.post("/reset")
async def reset(request: Optional[ResetRequest] = None):
    """
    Reset environment and return initial observation (POST).
    Required by OpenEnv automated checks.
    
    Args:
        request: Optional JSON body with difficulty and seed fields
        
    Returns:
        Initial patient observation
    """
    global env

    difficulty = request.difficulty if request else "medium"
    seed = request.seed if request else 42

    try:
        # Create new environment with specified parameters
        env = CancerDetectionEnv(
            difficulty=difficulty,
            max_patients=100,
            random_seed=seed
        )

        observation = env.reset()

        return ResetResponse(
            observation=observation,
            message=f"Environment reset with difficulty={difficulty}, seed={seed}"
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reset failed: {str(e)}")


@app.post("/step")
async def step(request: StepRequest):
    """
    Take an action and return the next state.
    
    Args:
        request: StepRequest with action field
        
    Returns:
        Next observation, reward, done flag, and info
    """
    current_env = get_env()
    
    try:
        # Validate action
        if request.action not in [0, 1, 2]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid action: {request.action}. Must be 0, 1, or 2."
            )
        
        # Check if episode is active
        if not current_env.episode_active:
            raise HTTPException(
                status_code=400,
                detail="Episode not active. Call /reset first."
            )
        
        # Execute step
        observation, reward, done, info = current_env.step(request.action)
        
        return StepResponse(
            observation=observation,
            reward=float(reward),
            done=bool(done),
            info=info
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Step failed: {str(e)}")


@app.get("/state")
async def get_state():
    """
    Get current environment state.
    
    Returns:
        Current state dictionary
    """
    current_env = get_env()
    
    try:
        state = current_env.state()
        return state
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get state: {str(e)}")


@app.get("/info")
async def get_info():
    """
    Get environment information and configuration.
    
    Returns:
        Environment metadata
    """
    current_env = get_env()
    
    return {
        "environment": "CancerDetectionEnv",
        "difficulty": current_env.difficulty,
        "max_patients": current_env.max_patients,
        "cancer_prevalence": current_env.cancer_prevalence,
        "random_seed": current_env.random_seed,
        "observation_space": {
            "patient_id": "string",
            "risk_score": "float [0, 1]",
            "image_features": "array[10] float",
            "symptoms": "array[5] int",
            "age": "int [18, 90]",
            "has_family_history": "bool"
        },
        "action_space": {
            "0": "ORDER_BIOPSY",
            "1": "FOLLOW_UP_6_MONTHS",
            "2": "CLEAR_PATIENT"
        },
        "reward_range": [-1000, 500]
    }


@app.get("/actions")
async def get_actions():
    """
    Get available actions.
    
    Returns:
        Dictionary of actions
    """
    return {
        "actions": [
            {
                "id": 0,
                "name": "ORDER_BIOPSY",
                "description": "Order immediate biopsy for diagnosis"
            },
            {
                "id": 1,
                "name": "FOLLOW_UP_6_MONTHS",
                "description": "Schedule follow-up imaging in 6 months"
            },
            {
                "id": 2,
                "name": "CLEAR_PATIENT",
                "description": "Clear patient as low-risk"
            }
        ]
    }


# For local development
if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )



def main():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=7860)

if __name__ == "__main__":
    main()