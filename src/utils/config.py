"""
Configuration file for music generation settings
"""
from dotenv import load_dotenv
import os


class Config:
    """Configuration class for music generation"""
    
    # Load environment variables
    load_dotenv(override=True)

    # .env variables
    APP_NAME = os.getenv('APP_NAME', 'AI Music Generator')
    VERSION = os.getenv('VERSION', '1.0.0')
    SECRET_KEY_TOKEN = os.getenv('SECRET_KEY_TOKEN', 'default-secret-key')
    
    # Paths - DO NOT LOAD FILES HERE, JUST STORE PATHS!
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    MODELS_FOLDER_PATH = os.path.join(BASE_DIR, 'models')
    
    # Model settings - STORE PATHS AS STRINGS, NOT LOADED OBJECTS
    MODEL_PATH = os.path.join(MODELS_FOLDER_PATH, 'final_model.h5')
    MAPPINGS_PATH = os.path.join(MODELS_FOLDER_PATH, 'mappings.pkl')
    DATA_NOTES_PATH = os.path.join(MODELS_FOLDER_PATH, 'data_notes.pkl')
    
    # Generation settings
    SEQUENCE_LENGTH = 100
    DEFAULT_NUM_NOTES = 500
    DEFAULT_TEMPERATURE = 1.0
    
    # Output settings
    OUTPUT_DIR = 'generated_music'
    DEFAULT_INSTRUMENT = 'Piano'
    DEFAULT_BPM = 120
    DEFAULT_NOTE_DURATION = 0.5
    
    # Generation presets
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
        'creative': {
            'temperature': 1.5,
            'num_notes': 500,
            'description': 'Experimental and diverse'
        },
        'long': {
            'temperature': 1.0,
            'num_notes': 1000,
            'description': 'Extended composition'
        }
    }
    
    # Available instruments
    INSTRUMENTS = [
        'Piano', 'Guitar', 'Violin', 'Flute', 
        'Trumpet', 'Cello', 'Harp', 'Organ'
    ]
    
    # File format
    MIDI_EXTENSION = '.mid'
    
    @classmethod
    def get_preset(cls, preset_name):
        """Get generation preset by name"""
        return cls.GENERATION_PRESETS.get(preset_name, cls.GENERATION_PRESETS['balanced'])
    
    @classmethod
    def validate_temperature(cls, temperature):
        """Validate temperature value"""
        return max(0.1, min(2.0, float(temperature)))
    
    @classmethod
    def validate_num_notes(cls, num_notes):
        """Validate number of notes"""
        return max(50, min(5000, int(num_notes)))