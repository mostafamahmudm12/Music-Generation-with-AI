# ==================== streamlit_app.py ====================
"""
Streamlit Web Application for AI Music Generation
"""

import streamlit as st
import requests
import os
from datetime import datetime
import json

# Page configuration
st.set_page_config(
    page_title="AI Music Generator",
    page_icon="🎵",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #FF4B4B;
        color: white;
        height: 3em;
        border-radius: 10px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #FF6B6B;
        border-color: #FF6B6B;
    }
    .success-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #D4EDDA;
        border: 1px solid #C3E6CB;
        color: #155724;
        margin: 1rem 0;
    }
    .info-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #D1ECF1;
        border: 1px solid #BEE5EB;
        color: #0C5460;
        margin: 1rem 0;
    }
    .preset-card {
        padding: 1.5rem;
        border-radius: 10px;
        background-color: #F8F9FA;
        border: 2px solid #E9ECEF;
        margin: 1rem 0;
        transition: all 0.3s;
    }
    .preset-card:hover {
        border-color: #FF4B4B;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    </style>
""", unsafe_allow_html=True)

# API Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Initialize session state
if 'generated_files' not in st.session_state:
    st.session_state.generated_files = []
if 'api_status' not in st.session_state:
    st.session_state.api_status = None


# ==================== Helper Functions ====================
def check_api_health():
    """Check if API is running"""
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            return True, response.json()
        return False, None
    except:
        return False, None


def get_model_info():
    """Get model information from API"""
    try:
        response = requests.get(f"{API_URL}/model/info")
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def get_presets():
    """Get available presets"""
    try:
        response = requests.get(f"{API_URL}/presets")
        if response.status_code == 200:
            return response.json()["presets"]
        return None
    except:
        return None


def generate_music_api(params):
    """Call API to generate music with longer timeout"""
    try:
        # Increased timeout to 20 minutes
        response = requests.post(
            f"{API_URL}/generate",
            json=params,
            timeout=1200  # 20 minutes
        )
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, {"error": response.text}
    except requests.exceptions.Timeout:
        return False, {"error": "Generation timed out. Try: 1) Reduce num_notes, 2) Use GPU, 3) Check API logs"}
    except requests.exceptions.ConnectionError:
        return False, {"error": "Cannot connect to API. Make sure it's running on http://localhost:8000"}
    except Exception as e:
        return False, {"error": str(e)}


def generate_preset_api(preset_name):
    """Generate music with preset - longer timeout"""
    try:
        response = requests.get(
            f"{API_URL}/generate/{preset_name}",
            timeout=1200  # 20 minutes
        )
        if response.status_code == 200:
            return True, response.json()
        else:
            return False, {"error": response.text}
    except requests.exceptions.Timeout:
        return False, {"error": f"Preset '{preset_name}' timed out. Try a shorter preset or check API."}
    except Exception as e:
        return False, {"error": str(e)}

def download_file(download_url, filename):
    """Download generated file"""
    try:
        response = requests.get(f"{API_URL}{download_url}")
        if response.status_code == 200:
            return response.content
        return None
    except:
        return None


# ==================== Main App ====================
def main():
    # Header
    st.title("🎵 AI Music Generator")
    st.markdown("Generate unique music using artificial intelligence")
    
    # Check API status
    api_healthy, health_data = check_api_health()
    
    if not api_healthy:
        st.error("⚠️ API is not running! Please start the API server first:")
        st.code("python main.py", language="bash")
        st.stop()
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # API Status
        st.success("✅ API Connected")
        
        # Model Info
        with st.expander("📊 Model Information", expanded=False):
            model_info = get_model_info()
            if model_info:
                st.write(f"**Vocabulary Size:** {model_info['vocab_size']:,}")
                st.write(f"**Total Parameters:** {model_info['total_params']:,}")
                st.write(f"**Input Shape:** {model_info['input_shape']}")
        
        st.markdown("---")
        
        # Generation Mode
        st.subheader("🎹 Generation Mode")
        mode = st.radio(
            "Choose mode:",
            ["Preset", "Custom", "Batch Generate"],
            help="Select how you want to generate music"
        )
        
        st.markdown("---")
        
        # About
        with st.expander("ℹ️ About"):
            st.markdown("""
            This AI Music Generator uses deep learning to create 
            original music compositions. Train on MIDI files and 
            generate new melodies in various styles.
            
            **Features:**
            - Multiple presets
            - Custom parameters
            - Various instruments
            - Adjustable creativity
            """)
    
    # Main content based on mode
    if mode == "Preset":
        show_preset_mode()
    elif mode == "Custom":
        show_custom_mode()
    else:
        show_batch_mode()
    
    # History section
    st.markdown("---")
    show_history()


# ==================== Preset Mode ====================
def show_preset_mode():
    st.header("🎼 Quick Generate with Presets")
    st.write("Choose a preset configuration for instant music generation")
    
    presets = get_presets()
    if not presets:
        st.error("Failed to load presets")
        return
    
    # Display presets in columns
    cols = st.columns(2)
    
    for idx, (preset_name, preset_config) in enumerate(presets.items()):
        with cols[idx % 2]:
            with st.container():
                st.markdown(f"""
                <div class="preset-card">
                    <h3>🎵 {preset_name.title()}</h3>
                    <p><strong>Description:</strong> {preset_config['description']}</p>
                    <p><strong>Temperature:</strong> {preset_config['temperature']}</p>
                    <p><strong>Length:</strong> {preset_config['num_notes']} notes</p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"Generate {preset_name.title()}", key=f"preset_{preset_name}"):
                    with st.spinner(f"🎵 Generating {preset_name} music..."):
                        success, result = generate_preset_api(preset_name)
                        
                        if success:
                            st.success(f"✅ {result['message']}")
                            
                            # Store in history
                            st.session_state.generated_files.append({
                                'filename': result['filename'],
                                'download_url': result['download_url'],
                                'settings': result['settings'],
                                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            })
                            
                            # Download button
                            file_content = download_file(result['download_url'], result['filename'])
                            if file_content:
                                st.download_button(
                                    label="⬇️ Download MIDI",
                                    data=file_content,
                                    file_name=result['filename'],
                                    mime="audio/midi"
                                )
                        else:
                            st.error(f"❌ Error: {result.get('error', 'Unknown error')}")


# ==================== Custom Mode ====================
def show_custom_mode():
    st.header("🎨 Custom Music Generation")
    st.write("Fine-tune every aspect of your music")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🎛️ Generation Parameters")
        
        temperature = st.slider(
            "🌡️ Temperature (Creativity)",
            min_value=0.1,
            max_value=2.0,
            value=1.0,
            step=0.1,
            help="Lower = more predictable, Higher = more creative"
        )
        
        num_notes = st.slider(
            "📏 Length (Number of Notes)",
            min_value=50,
            max_value=2000,
            value=500,
            step=50,
            help="More notes = longer composition"
        )
        
        bpm = st.slider(
            "⏱️ Tempo (BPM)",
            min_value=60,
            max_value=200,
            value=120,
            step=10,
            help="Beats per minute"
        )
    
    with col2:
        st.subheader("🎸 Instrument & Output")
        
        model_info = get_model_info()
        instruments = model_info['available_instruments'] if model_info else ['Piano']
        
        instrument = st.selectbox(
            "🎹 Instrument",
            options=instruments,
            help="Choose the instrument sound"
        )
        
        diversity = st.checkbox(
            "🎲 Enable Diversity",
            value=True,
            help="Use probabilistic sampling for more varied output"
        )
        
        filename = st.text_input(
            "📝 Custom Filename (optional)",
            placeholder="my_music",
            help="Leave empty for auto-generated name"
        )
    
    # Temperature guide
    with st.expander("📖 Temperature Guide"):
        st.markdown("""
        - **0.1 - 0.5**: Very conservative and predictable
        - **0.6 - 1.0**: Balanced and natural sounding
        - **1.1 - 1.5**: Creative and experimental
        - **1.6 - 2.0**: Very random and chaotic
        """)
    
    st.markdown("---")
    
    # Generate button
    if st.button("🎵 Generate Music", type="primary", use_container_width=True):
        params = {
            "temperature": temperature,
            "num_notes": num_notes,
            "bpm": bpm,
            "instrument": instrument,
            "diversity": diversity,
        }
        
        if filename:
            params["filename"] = filename
        
        with st.spinner("🎵 Creating your music... This may take a minute..."):
            progress_bar = st.progress(0)
            for i in range(100):
                progress_bar.progress(i + 1)
            
            success, result = generate_music_api(params)
            
            if success:
                st.balloons()
                st.success(f"✅ {result['message']}")
                
                # Display settings
                st.json(result['settings'])
                
                # Store in history
                st.session_state.generated_files.append({
                    'filename': result['filename'],
                    'download_url': result['download_url'],
                    'settings': result['settings'],
                    'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                
                # Download button
                file_content = download_file(result['download_url'], result['filename'])
                if file_content:
                    st.download_button(
                        label="⬇️ Download MIDI File",
                        data=file_content,
                        file_name=result['filename'],
                        mime="audio/midi",
                        use_container_width=True
                    )
            else:
                st.error(f"❌ Generation failed: {result.get('error', 'Unknown error')}")


# ==================== Batch Mode ====================
def show_batch_mode():
    st.header("📦 Batch Generation")
    st.write("Generate multiple music files at once")
    
    st.info("This will generate music for all available presets")
    
    presets = get_presets()
    if presets:
        st.write("**Presets to generate:**")
        for name, config in presets.items():
            st.write(f"• **{name.title()}**: {config['description']}")
    
    if st.button("🚀 Generate All Presets", type="primary", use_container_width=True):
        try:
            with st.spinner("🎵 Generating all presets... This will take a few minutes..."):
                response = requests.post(f"{API_URL}/generate/all", timeout=600)
                
                if response.status_code == 200:
                    result = response.json()
                    st.success(f"✅ {result['message']}")
                    
                    # Display all generated files
                    st.subheader("📁 Generated Files")
                    
                    for file_info in result['files']:
                        with st.expander(f"🎵 {file_info['preset'].title()}"):
                            st.write(f"**Filename:** {file_info['filename']}")
                            st.json(file_info['settings'])
                            
                            # Download button
                            file_content = download_file(
                                file_info['download_url'],
                                file_info['filename']
                            )
                            if file_content:
                                st.download_button(
                                    label="⬇️ Download",
                                    data=file_content,
                                    file_name=file_info['filename'],
                                    mime="audio/midi",
                                    key=f"batch_{file_info['filename']}"
                                )
                            
                            # Add to history
                            st.session_state.generated_files.append({
                                'filename': file_info['filename'],
                                'download_url': file_info['download_url'],
                                'settings': file_info['settings'],
                                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            })
                else:
                    st.error("Failed to generate batch")
        except Exception as e:
            st.error(f"Error: {str(e)}")


# ==================== History ====================
def show_history():
    st.header("📜 Generation History")
    
    if not st.session_state.generated_files:
        st.info("No music generated yet. Create your first composition!")
        return
    
    # Show recent files
    for idx, file_info in enumerate(reversed(st.session_state.generated_files[-10:])):
        with st.expander(f"🎵 {file_info['filename']} - {file_info['timestamp']}"):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.json(file_info['settings'])
            
            with col2:
                file_content = download_file(
                    file_info['download_url'],
                    file_info['filename']
                )
                if file_content:
                    st.download_button(
                        label="⬇️ Download",
                        data=file_content,
                        file_name=file_info['filename'],
                        mime="audio/midi",
                        key=f"history_{idx}"
                    )
    
    # Clear history button
    if st.button("🗑️ Clear History"):
        st.session_state.generated_files = []
        st.experimental_rerun()


# ==================== Run App ====================
if __name__ == "__main__":
    main()