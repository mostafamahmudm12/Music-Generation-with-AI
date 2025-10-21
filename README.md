# 🎵 AI Music Generator

Generate unique music compositions using deep learning trained on MIDI files. This project provides both a REST API and a beautiful Streamlit web interface for creating AI-generated music.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.13+-orange.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)

## ✨ Features

- 🎼 **Multiple Generation Modes**
  - Preset Mode: Quick generation with 4 predefined styles
  - Custom Mode: Full control over all parameters
  - Batch Mode: Generate all presets at once

- 🎹 **Rich Customization**
  - Temperature control (creativity level)
  - Variable song length (50-5000 notes)
  - Adjustable tempo (BPM)
  - Multiple instruments (Piano, Guitar, Violin, etc.)
  - Diversity sampling options

- 🚀 **Dual Interface**
  - FastAPI REST API with Swagger docs
  - Beautiful Streamlit web interface
  - Command-line interface (CLI)

- 📦 **Production Ready**
  - Modular architecture
  - Environment configuration
  - Error handling
  - Generation history
  - File management

## 📁 Project Structure

```
Music Generation with AI/
├── main.py                      # FastAPI application
├── streamlit_app.py            # Streamlit web interface
├── run_app.py                  # Run both servers
├── requirements.txt            # Core dependencies
├── requirements_streamlit.txt  # Streamlit dependencies
├── .env                        # Environment variables
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
│
├── .streamlit/
│   └── config.toml            # Streamlit configuration
│
├── pages/                      # Streamlit multi-page (optional)
│   ├── 1_📊_Model_Info.py
│   ├── 2_📖_Documentation.py
│   └── 3_⚙️_Settings.py
│
├── src/
│   ├── __init__.py
│   │
│   ├── models/                # Trained models
│   │   ├── final_model.h5     # Your trained model
│   │   ├── mappings.pkl       # Note mappings
│   │   └── data_notes.pkl     # Training data
│   │
│   ├── Notebooks/
│   │   └── music-test.ipynb   # Jupyter notebooks
│   │
│   └── utils/                 # Core utilities
│       ├── __init__.py
│       ├── config.py          # Configuration
│       ├── data_loader.py     # Model/data loading
│       ├── inference.py       # Music generation
│       └── midi_converter.py  # MIDI file creation
│
└── generated_music/           # Output folder (auto-created)
    └── *.mid                  # Generated MIDI files
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- 4GB+ RAM recommended
- GPU optional (for faster generation)

### Installation

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd "Music Generation with AI"
```

2. **Create virtual environment (recommended):**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies:**
```bash
# Core dependencies
pip install -r requirements.txt

# Streamlit dependencies
pip install -r requirements_streamlit.txt
```

4. **Set up environment variables:**
```bash
# Copy example file
cp .env.example .env

# Edit .env with your settings
```

5. **Verify installation:**
```bash
python diagnostic.py
```

### Running the Application

#### Option 1: All-in-One (Recommended)
```bash
python run_app.py
```
This starts both API and Streamlit automatically!

#### Option 2: Run Separately

**Terminal 1 - Start API:**
```bash
python main.py
```

**Terminal 2 - Start Streamlit:**
```bash
streamlit run streamlit_app.py
```

#### Option 3: API Only
```bash
python main.py
```

### Access the Applications

- **Streamlit Web UI**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **API Base**: http://localhost:8000

## 📖 Usage

### Using the Streamlit Interface

1. **Open your browser:** http://localhost:8501

2. **Choose a generation mode:**

   **Preset Mode** (Fastest):
   - Click on a preset card (Conservative, Balanced, Creative, Long)
   - Wait for generation
   - Download MIDI file

   **Custom Mode** (Full Control):
   - Adjust temperature slider (0.1 - 2.0)
   - Set number of notes (50 - 5000)
   - Choose tempo (60 - 200 BPM)
   - Select instrument
   - Click "Generate Music"

   **Batch Mode** (Generate All):
   - Click "Generate All Presets"
   - Get all 4 presets at once

3. **Download your music:**
   - Click the download button
   - Open in any MIDI player or DAW

### Using the API

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Generate with Preset
```bash
curl -X GET http://localhost:8000/generate/creative
```

#### Generate Custom Music
```bash
curl -X POST http://localhost:8000/generate \
  -H "Content-Type: application/json" \
  -d '{
    "temperature": 1.5,
    "num_notes": 500,
    "bpm": 140,
    "instrument": "Violin",
    "diversity": true
  }'
```

#### Download Generated File
```bash
curl http://localhost:8000/download/{file_id}/{filename} -o music.mid
```

### Using Python API

```python
import requests

# Generate music
response = requests.post(
    "http://localhost:8000/generate",
    json={
        "temperature": 1.2,
        "num_notes": 500,
        "bpm": 130,
        "instrument": "Piano"
    }
)

data = response.json()
print(f"Generated: {data['filename']}")

# Download file
file_url = f"http://localhost:8000{data['download_url']}"
file_response = requests.get(file_url)

with open(data['filename'], 'wb') as f:
    f.write(file_response.content)
```

## 🎛️ Configuration

### Environment Variables (.env)

```env
# Application
APP_NAME=AI Music Generator
VERSION=1.0.0
SECRET_KEY_TOKEN=your-secret-key

# API Settings
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080
```

### Generation Presets

Edit `src/utils/config.py`:

```python
GENERATION_PRESETS = {
    'conservative': {
        'temperature': 0.5,
        'num_notes': 300,
        'description': 'Safe and predictable'
    },
    'balanced': {
        'temperature': 1.0,
        'num_notes': 500,
        'description': 'Balanced creativity'
    },
    # Add your own presets...
}
```

## 🎹 Parameters Guide

### Temperature (Creativity)
- **0.1 - 0.5**: Very conservative, predictable
- **0.6 - 1.0**: Balanced, natural sounding
- **1.1 - 1.5**: Creative, experimental
- **1.6 - 2.0**: Very random, chaotic

### Number of Notes (Length)
- **50 - 200**: Short phrase (~15-60 seconds)
- **300 - 500**: Standard song (~90-150 seconds)
- **600 - 1000**: Long composition (~3-5 minutes)
- **1000+**: Extended piece (5+ minutes)

### BPM (Tempo)
- **60 - 80**: Slow, relaxed (ballad)
- **90 - 120**: Moderate (pop, rock)
- **130 - 160**: Fast, energetic (dance)
- **160+**: Very fast (electronic, metal)

### Available Instruments
- Piano
- Guitar
- Violin
- Flute
- Trumpet
- Cello
- Harp
- Organ

## 🐛 Troubleshooting

### Timeout Errors

**Problem:** `Read timed out` error

**Solutions:**
1. Reduce `num_notes` to 100-200
2. Use preset mode (faster)
3. Check if you have GPU available
4. Increase timeout in code

```bash
# Test your generation speed
python test_generation.py
```

### Model Not Loading

**Problem:** `Model not found` error

**Solutions:**
1. Check `src/models/final_model.h5` exists
2. Check `src/models/mappings.pkl` exists
3. Verify file permissions
4. Re-train if files are corrupted

### API Not Starting

**Problem:** `Port already in use`

**Solutions:**
```bash
# Find process using port 8000
lsof -i :8000  # Mac/Linux
netstat -ano | findstr :8000  # Windows

# Kill the process and restart
```

### Slow Generation

**Expected times (CPU):**
- 100 notes: ~30-60 seconds
- 300 notes: ~90-120 seconds
- 500 notes: ~150-200 seconds

**Speed up:**
1. Use GPU (10x faster)
2. Reduce note count
3. Use smaller model
4. Optimize inference code

### Common Fixes

```bash
# Restart everything
pkill -f "python main.py"
pkill -f "streamlit"
python run_app.py

# Clear cache
rm -rf __pycache__ src/__pycache__ src/utils/__pycache__

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## 📊 Performance

### Generation Speed

| Hardware | Notes/Second | 500 Notes Time |
|----------|--------------|----------------|
| RTX 3090 GPU | ~15-20 | ~25-35 sec |
| RTX 3060 GPU | ~8-12 | ~40-60 sec |
| Intel i7 CPU | ~2-4 | ~120-250 sec |
| Intel i5 CPU | ~1-2 | ~250-500 sec |

### Optimization Tips

1. **Use GPU:**
```bash
pip install tensorflow[and-cuda]
```

2. **Reduce model size:**
- Use smaller LSTM layers
- Shorter sequence length
- Fewer parameters

3. **Batch processing:**
```python
# Generate multiple songs overnight
python batch_generate.py
```

## 🔧 Development

### Training Your Own Model

1. **Prepare MIDI data:**
```bash
mkdir data/classical
# Add MIDI files to data/classical/
```

2. **Train model:**
```bash
python train_model.py --genre classical --epochs 100
```

3. **Update config:**
```python
# In config.py
MODEL_PATH = 'src/models/your_model.h5'
```

### Running Tests

```bash
# Run diagnostic
python diagnostic.py

# Test API
python test_api.py

# Test generation speed
python test_generation.py
```

### API Documentation

Full API docs available at: http://localhost:8000/docs

## 📝 API Reference

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/model/info` | Model information |
| GET | `/presets` | Available presets |
| POST | `/generate` | Generate custom music |
| GET | `/generate/{preset}` | Generate with preset |
| POST | `/generate/all` | Generate all presets |
| GET | `/download/{file_id}/{filename}` | Download file |
| DELETE | `/delete/{filename}` | Delete file |

See [API Documentation](http://localhost:8000/docs) for details.

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **TensorFlow** for deep learning framework
- **music21** for MIDI processing
- **FastAPI** for the REST API
- **Streamlit** for the web interface
- **Keras** for model building

## 📧 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/music-generator/issues)
- **Email**: your.email@example.com
- **Documentation**: http://localhost:8000/docs

## 🗺️ Roadmap

- [ ] Support for more instruments
- [ ] Real-time generation progress
- [ ] Audio preview (MIDI to WAV)
- [ ] Style transfer between genres
- [ ] Multi-track generation
- [ ] Cloud deployment guide
- [ ] Docker containerization
- [ ] Model fine-tuning interface

## 💡 Tips for Best Results

1. **Start with presets** to understand capabilities
2. **Experiment with temperature** - it has the biggest impact
3. **Use diversity** for more interesting variations
4. **Try different instruments** to change character
5. **Generate multiple versions** and pick the best
6. **Combine outputs** in a DAW for complex compositions

## 🎓 How It Works

1. **Training Phase:**
   - LSTM neural network learns patterns from MIDI files
   - Captures note sequences, rhythms, and harmonies
   - Creates note-to-integer mappings

2. **Generation Phase:**
   - Starts with random seed sequence
   - Predicts next note based on previous notes
   - Applies temperature for creativity control
   - Converts predictions to MIDI format

3. **Technical Stack:**
   - **Model**: LSTM (Long Short-Term Memory)
   - **Framework**: TensorFlow/Keras
   - **Backend**: FastAPI
   - **Frontend**: Streamlit
   - **Format**: MIDI files

## 📚 Resources

- [TensorFlow Documentation](https://www.tensorflow.org/api_docs)
- [music21 Documentation](https://web.mit.edu/music21/doc/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [MIDI Specification](https://www.midi.org/specifications)

## 🌟 Star History

If you find this project useful, please give it a ⭐!

---

**Made with ❤️ and 🎵**

Last updated: 2024