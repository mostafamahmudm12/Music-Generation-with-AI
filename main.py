# ==================== main.py (FastAPI Version) ====================
"""
FastAPI application for AI Music Generation
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List
import uvicorn
import os
import uuid
from datetime import datetime

from src.utils.config import Config
from src.utils.data_loader import DataLoader
from src.utils.inference import MusicGenerator
from src.utils.midi_converter import MIDIConverter

# Initialize FastAPI app
app = FastAPI(
    title="AI Music Generator API",
    description="Generate music using AI trained on MIDI files",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for model (loaded once at startup)
config = None
data_loader = None
generator = None
converter = None

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
import asyncio
import json

# Add this new endpoint for streaming progress
@app.get("/generate/stream/{preset_name}")
async def generate_with_progress(preset_name: str):
    """Generate music with streaming progress updates"""
    
    async def generate():
        if generator is None:
            yield f"data: {json.dumps({'error': 'Model not loaded'})}\n\n"
            return
        
        if preset_name not in config.GENERATION_PRESETS:
            yield f"data: {json.dumps({'error': 'Invalid preset'})}\n\n"
            return
        
        try:
            # Send start message
            yield f"data: {json.dumps({'status': 'started', 'preset': preset_name})}\n\n"
            
            # Generate notes
            preset_config = config.get_preset(preset_name)
            notes = []
            
            # Mock progress for now - in real implementation, modify generator
            for i in range(0, preset_config['num_notes'], 10):
                await asyncio.sleep(0.1)  # Simulate work
                progress = min((i + 10) / preset_config['num_notes'] * 100, 100)
                yield f"data: {json.dumps({'status': 'generating', 'progress': progress})}\n\n"
            
            # Actual generation
            notes = generator.generate_with_preset(preset_name, verbose=True)
            
            # Convert to MIDI
            file_id = str(uuid.uuid4())
            filename = f"music_{preset_name}_{file_id[:8]}.mid"
            filepath = converter.notes_to_midi(notes, filename)
            
            # Send completion
            result = {
                'status': 'complete',
                'filename': filename,
                'download_url': f"/download/{file_id}/{filename}"
            }
            yield f"data: {json.dumps(result)}\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'status': 'error', 'message': str(e)})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")

# ==================== Pydantic Models ====================
class GenerationRequest(BaseModel):
    """Request model for music generation"""
    preset: Optional[str] = Field(None, description="Preset name (conservative, balanced, creative, long)")
    temperature: float = Field(1.0, ge=0.1, le=2.0, description="Creativity level")
    num_notes: int = Field(500, ge=50, le=5000, description="Number of notes to generate")
    bpm: int = Field(120, ge=60, le=200, description="Tempo (beats per minute)")
    instrument: str = Field("Piano", description="Instrument name")
    diversity: bool = Field(True, description="Use diverse sampling")
    filename: Optional[str] = Field(None, description="Custom output filename")


class GenerationResponse(BaseModel):
    """Response model for music generation"""
    success: bool
    message: str
    file_id: str
    filename: str
    download_url: str
    settings: dict


class ModelInfoResponse(BaseModel):
    """Response model for model information"""
    model_name: str
    input_shape: tuple
    output_shape: tuple
    vocab_size: int
    total_params: int
    available_presets: List[str]
    available_instruments: List[str]


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    timestamp: str
    model_loaded: bool


# ==================== Startup Event ====================
@app.on_event("startup")
async def startup_event():
    """Initialize model and resources on startup"""
    global config, data_loader, generator, converter
    
    print("\n" + "="*70)
    print("🎵  AI MUSIC GENERATOR API - STARTING UP  🎵")
    print("="*70)
    
    try:
        # Initialize configuration
        config = Config()
        
        # Create output directory
        os.makedirs(config.OUTPUT_DIR, exist_ok=True)
        
        # Load model and data
        print("\n📦 Loading model and data...")
        data_loader = DataLoader(config)
        model, int_to_note, n_vocab = data_loader.load_all()
        
        # Initialize generator and converter
        generator = MusicGenerator(model, int_to_note, n_vocab, config)
        converter = MIDIConverter(config)
        
        # Print model info
        info = data_loader.get_model_info()
        print("\n📊 Model Information:")
        print(f"  • Input shape: {info.get('input_shape')}")
        print(f"  • Output shape: {info.get('output_shape')}")
        print(f"  • Vocabulary size: {info.get('vocab_size')}")
        print(f"  • Total parameters: {info.get('total_params'):,}")
        
        print("\n✅ API Ready!")
        print("="*70 + "\n")
        
    except Exception as e:
        print(f"\n❌ Startup Error: {str(e)}")
        raise


# ==================== API Endpoints ====================

@app.get("/", response_model=dict)
async def root():
    """Root endpoint - API information"""
    return {
        "name": "AI Music Generator API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "generate": "/generate",
            "generate_preset": "/generate/{preset_name}",
            "generate_all": "/generate/all",
            "model_info": "/model/info",
            "download": "/download/{file_id}",
            "presets": "/presets"
        }
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        model_loaded=generator is not None
    )


@app.get("/model/info", response_model=ModelInfoResponse)
async def get_model_info():
    """Get model information"""
    if generator is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    info = data_loader.get_model_info()
    
    return ModelInfoResponse(
        model_name="AI Music Generator",
        input_shape=info.get('input_shape'),
        output_shape=info.get('output_shape'),
        vocab_size=info.get('vocab_size'),
        total_params=info.get('total_params'),
        available_presets=list(config.GENERATION_PRESETS.keys()),
        available_instruments=config.INSTRUMENTS
    )


@app.get("/presets", response_model=dict)
async def get_presets():
    """Get available presets"""
    return {
        "presets": config.GENERATION_PRESETS
    }


@app.post("/generate", response_model=GenerationResponse)
async def generate_music(request: GenerationRequest, background_tasks: BackgroundTasks):
    """
    Generate music with custom parameters
    
    - **preset**: Optional preset name (overrides other parameters)
    - **temperature**: Creativity level (0.1-2.0)
    - **num_notes**: Number of notes (50-5000)
    - **bpm**: Tempo (60-200)
    - **instrument**: Instrument name
    - **diversity**: Use diverse sampling
    - **filename**: Custom output filename
    """
    
    if generator is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        
        # Determine filename
        if request.filename:
            filename = request.filename
            if not filename.endswith('.mid'):
                filename += '.mid'
        else:
            filename = f"music_{file_id[:8]}.mid"
        
        # Generate music
        if request.preset:
            print(f"🎼 Generating preset: {request.preset}")
            notes = generator.generate_with_preset(request.preset, verbose=False)
            preset_config = config.get_preset(request.preset)
            settings = {
                "preset": request.preset,
                "temperature": preset_config['temperature'],
                "num_notes": preset_config['num_notes'],
                "bpm": request.bpm,
                "instrument": request.instrument
            }
        else:
            print(f"🎼 Generating custom music...")
            notes = generator.generate(
                num_notes=request.num_notes,
                temperature=request.temperature,
                diversity=request.diversity,
                verbose=False
            )
            settings = {
                "temperature": request.temperature,
                "num_notes": request.num_notes,
                "bpm": request.bpm,
                "instrument": request.instrument,
                "diversity": request.diversity
            }
        
        # Convert to MIDI
        filepath = converter.notes_to_midi(
            notes,
            filename,
            bpm=request.bpm,
            instrument_name=request.instrument
        )
        
        print(f"✓ Generated: {filepath}")
        
        # Schedule cleanup after 1 hour
        # background_tasks.add_task(cleanup_file, filepath, delay=3600)
        
        return GenerationResponse(
            success=True,
            message="Music generated successfully",
            file_id=file_id,
            filename=filename,
            download_url=f"/download/{file_id}/{filename}",
            settings=settings
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@app.get("/generate/{preset_name}", response_model=GenerationResponse)
async def generate_with_preset(preset_name: str, background_tasks: BackgroundTasks):
    """
    Generate music using a preset
    
    Available presets: conservative, balanced, creative, long
    """
    
    if generator is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    if preset_name not in config.GENERATION_PRESETS:
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid preset. Available: {list(config.GENERATION_PRESETS.keys())}"
        )
    
    try:
        # Generate unique file ID
        file_id = str(uuid.uuid4())
        filename = f"music_{preset_name}_{file_id[:8]}.mid"
        
        # Generate music
        print(f"🎼 Generating preset: {preset_name}")
        notes = generator.generate_with_preset(preset_name, verbose=False)
        
        # Convert to MIDI
        preset_config = config.get_preset(preset_name)
        filepath = converter.notes_to_midi(notes, filename)
        
        print(f"✓ Generated: {filepath}")
        
        return GenerationResponse(
            success=True,
            message=f"Music generated with preset '{preset_name}'",
            file_id=file_id,
            filename=filename,
            download_url=f"/download/{file_id}/{filename}",
            settings={
                "preset": preset_name,
                "temperature": preset_config['temperature'],
                "num_notes": preset_config['num_notes'],
                "description": preset_config['description']
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@app.post("/generate/all", response_model=dict)
async def generate_all_presets(background_tasks: BackgroundTasks):
    """Generate music for all available presets"""
    
    if generator is None:
        raise HTTPException(status_code=503, detail="Model not loaded")
    
    try:
        results = []
        
        for preset_name in config.GENERATION_PRESETS.keys():
            file_id = str(uuid.uuid4())
            filename = f"music_{preset_name}_{file_id[:8]}.mid"
            
            print(f"🎼 Generating preset: {preset_name}")
            notes = generator.generate_with_preset(preset_name, verbose=False)
            
            filepath = converter.notes_to_midi(notes, filename)
            
            preset_config = config.get_preset(preset_name)
            results.append({
                "preset": preset_name,
                "file_id": file_id,
                "filename": filename,
                "download_url": f"/download/{file_id}/{filename}",
                "settings": preset_config
            })
            
            print(f"✓ Generated: {filepath}")
        
        return {
            "success": True,
            "message": f"Generated {len(results)} music files",
            "files": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


@app.get("/download/{file_id}/{filename}")
async def download_file(file_id: str, filename: str):
    """Download generated MIDI file"""
    
    filepath = os.path.join(config.OUTPUT_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        filepath,
        media_type="audio/midi",
        filename=filename
    )


@app.delete("/delete/{filename}")
async def delete_file(filename: str):
    """Delete a generated file"""
    
    filepath = os.path.join(config.OUTPUT_DIR, filename)
    
    if not os.path.exists(filepath):
        raise HTTPException(status_code=404, detail="File not found")
    
    try:
        os.remove(filepath)
        return {"success": True, "message": f"Deleted {filename}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Deletion failed: {str(e)}")


# ==================== Helper Functions ====================
async def cleanup_file(filepath: str, delay: int = 3600):
    """Delete file after delay (for background cleanup)"""
    import asyncio
    await asyncio.sleep(delay)
    if os.path.exists(filepath):
        os.remove(filepath)
        print(f"🗑️  Cleaned up: {filepath}")


# ==================== Run Server ====================
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )


# ==================== requirements.txt (Updated) ====================
"""
tensorflow>=2.13.0
music21>=9.1.0
numpy>=1.24.0
python-dotenv>=1.0.0
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
pydantic>=2.0.0
python-multipart>=0.0.6
"""


# ==================== API Usage Examples ====================
"""
# 1. Health Check
curl http://localhost:8000/health

# 2. Get Model Info
curl http://localhost:8000/model/info

# 3. Generate with Preset
curl -X POST http://localhost:8000/generate/creative

# 4. Generate Custom Music
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "temperature": 1.5,
    "num_notes": 800,
    "bpm": 140,
    "instrument": "Violin",
    "diversity": true
  }'

# 5. Generate All Presets
curl -X POST http://localhost:8000/generate/all

# 6. Download File
curl http://localhost:8000/download/{file_id}/{filename} -O

# 7. List Available Presets
curl http://localhost:8000/presets
"""