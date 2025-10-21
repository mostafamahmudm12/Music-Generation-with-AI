"""
Data loading and preprocessing utilities
"""

import pickle
import os
from typing import Tuple, Dict
from tensorflow.keras.models import load_model


class DataLoader:
    """Handle loading of model and mappings"""

    def __init__(self, config):
        self.config = config
        self.model = None
        self.int_to_note = None
        self.note_to_int = None
        self.n_vocab = None

    def load_model(self, model_path: str = None):
        """Load the trained model"""
        model_path = model_path or self.config.MODEL_PATH

        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        print(f"Loading model from {model_path}...")
        self.model = load_model(model_path)
        print("✓ Model loaded successfully")

        return self.model

    def load_mappings(self, mappings_path: str = None) -> Tuple[Dict, int]:
        """Load note mappings from pickle file"""
        mappings_path = mappings_path or self.config.MAPPINGS_PATH

        if not os.path.exists(mappings_path):
            raise FileNotFoundError(f"Mappings not found: {mappings_path}")
        
        print(f"Loading mappings from {mappings_path}...")
        with open(mappings_path, 'rb') as f:
            mappings = pickle.load(f)

        self.int_to_note = mappings['int_to_note']
        self.note_to_int = mappings.get('note_to_int', None)
        self.n_vocab = mappings['n_vocab']

        print(f"✓ Loaded vocabulary size: {self.n_vocab}")

        return self.int_to_note, self.n_vocab

    def recreate_mappings_from_notes(self, notes_path: str = None) -> Tuple[Dict, int]:
        """Recreate mappings from original notes data"""
        notes_path = notes_path or self.config.DATA_NOTES_PATH
        print(f"Recreating mappings from {notes_path}...")

        # Try different file names
        notes = None
        for path in [notes_path, 'data_notes.pkl', 'data_notes']:
            if os.path.exists(path):
                with open(path, 'rb') as f:
                    notes = pickle.load(f)
                break
        
        if notes is None:
            raise FileNotFoundError("No notes data file found")

        # Create mappings
        pitchnames = sorted(set(notes))
        self.n_vocab = len(pitchnames)
        self.int_to_note = dict((number, note) for number, note in enumerate(pitchnames))
        self.note_to_int = dict((note, number) for number, note in enumerate(pitchnames))

        print(f"✓ Recreated vocabulary size: {self.n_vocab}")

        return self.int_to_note, self.n_vocab

    def load_all(self, model_path: str = None, mappings_path: str = None):
        """Load model and mappings"""
        # Load model
        self.load_model(model_path)

        # Try to load mappings, fall back to recreating
        try:
            self.load_mappings(mappings_path)
        except FileNotFoundError:
            print("! Mappings not found, recreating from original data...")
            self.recreate_mappings_from_notes()

        return self.model, self.int_to_note, self.n_vocab

    def get_model_info(self) -> Dict:
        """Get information about loaded model"""
        if self.model is None:
            return {}

        return {
            'input_shape': self.model.input_shape,
            'output_shape': self.model.output_shape,
            'vocab_size': self.n_vocab,
            'total_params': self.model.count_params()
        }
