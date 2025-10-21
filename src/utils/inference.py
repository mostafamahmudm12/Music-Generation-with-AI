"""
Music generation inference engine
"""

import numpy as np
from typing import List, Dict


class MusicGenerator:
    """Generate music using trained model"""
    
    def __init__(self, model, int_to_note: Dict, n_vocab: int, config):
        self.model = model
        self.int_to_note = int_to_note
        self.n_vocab = n_vocab
        self.config = config
        
        # Warm up the model for faster first prediction
        print("Warming up model...")
        dummy_input = np.zeros((1, config.SEQUENCE_LENGTH, 1))
        self.model.predict(dummy_input, verbose=0)
        print("✓ Model ready")

    def generate(self, 
                num_notes: int = None,
                temperature: float = None,
                seed_sequence: List[int] = None,
                diversity: bool = True,
                verbose: bool = True) -> List[str]:
        """
        Generate music sequence
        
        Args:
            num_notes: Number of notes to generate
            temperature: Creativity level (0.5-2.0)
            seed_sequence: Optional starting sequence
            diversity: Use probabilistic sampling
            verbose: Print progress
        
        Returns:
            List of note strings
        """
        
        num_notes = num_notes or self.config.DEFAULT_NUM_NOTES
        temperature = temperature or self.config.DEFAULT_TEMPERATURE
        
        # Validate parameters
        num_notes = self.config.validate_num_notes(num_notes)
        temperature = self.config.validate_temperature(temperature)
        sequence_length = self.config.SEQUENCE_LENGTH

        # Initialize pattern
        if seed_sequence is None:
            pattern = [np.random.randint(0, self.n_vocab) for _ in range(sequence_length)]
        else:
            pattern = seed_sequence[-sequence_length:]
        
        prediction_output = []
        
        if verbose:
            print(f"Generating {num_notes} notes (temperature={temperature})...")
            import time
            start_time = time.time()
        
        for i in range(num_notes):
            # Prepare input
            prediction_input = np.reshape(pattern, (1, sequence_length, 1))
            prediction_input = prediction_input / float(self.n_vocab)
            
            # Predict
            prediction = self.model.predict(prediction_input, verbose=0)[0]
            
            # Apply temperature
            prediction = np.log(prediction + 1e-10) / temperature
            exp_preds = np.exp(prediction)
            prediction = exp_preds / np.sum(exp_preds)
            
            # Sample next note
            if diversity:
                # Probabilistic sampling
                index = np.random.choice(len(prediction), p=prediction)
            else:
                # Top-k sampling
                top_k = 5
                top_indices = np.argsort(prediction)[-top_k:]
                top_probs = prediction[top_indices]
                top_probs = top_probs / np.sum(top_probs)
                index = np.random.choice(top_indices, p=top_probs)
            
            result = self.int_to_note[index]
            prediction_output.append(result)
            
            # Update pattern
            pattern.append(index)
            pattern = pattern[1:]
            
            # Progress - more frequent updates
            if verbose and (i + 1) % 10 == 0:
                elapsed = time.time() - start_time
                notes_per_sec = (i + 1) / elapsed
                remaining = (num_notes - i - 1) / notes_per_sec if notes_per_sec > 0 else 0
                print(f"  Progress: {i + 1}/{num_notes} ({(i+1)/num_notes*100:.1f}%) | "
                    f"Speed: {notes_per_sec:.2f} notes/sec | ETA: {remaining:.0f}s")
        
        if verbose:
            total_time = time.time() - start_time
            print(f"✓ Generation complete in {total_time:.1f}s!")
        
        return prediction_output

    def generate_with_preset(self, preset_name: str, verbose: bool = True) -> List[str]:
        """
        Generate music using a preset configuration
        
        Args:
            preset_name: Name of the preset (conservative, balanced, creative, long)
            verbose: Print progress
        
        Returns:
            List of note strings
        """
        preset = self.config.get_preset(preset_name)
        
        if verbose:
            print(f"\nGenerating with preset '{preset_name}':")
            print(f"  {preset['description']}")
        
        return self.generate(
            num_notes=preset['num_notes'],
            temperature=preset['temperature'],
            verbose=verbose
        )