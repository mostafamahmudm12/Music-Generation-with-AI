"""
Convert generated notes to MIDI files
"""

from music21 import note, chord, stream, instrument, tempo
import os
from typing import List


class MIDIConverter:
    """Convert note sequences to MIDI files"""
    
    def __init__(self, config):
        self.config = config

    def notes_to_midi(self,
                    notes_list: List[str],
                    filename: str,
                    bpm: int = None,
                    instrument_name: str = None,
                    note_duration: float = None) -> str:
        """
        Convert notes to MIDI file
        
        Args:
            notes_list: List of note strings
            filename: Output filename
            bpm: Beats per minute
            instrument_name: Instrument name
            note_duration: Duration of each note
        
        Returns:
            Path to created MIDI file
        """
        
        bpm = bpm or self.config.DEFAULT_BPM
        instrument_name = instrument_name or self.config.DEFAULT_INSTRUMENT
        note_duration = note_duration or self.config.DEFAULT_NOTE_DURATION
        
        # Create output directory
        output_dir = self.config.OUTPUT_DIR
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Full path
        if output_dir:
            filepath = os.path.join(output_dir, filename)
        else:
            filepath = filename
        
        # Ensure .mid extension
        if not filepath.endswith(self.config.MIDI_EXTENSION):
            filepath += self.config.MIDI_EXTENSION
        
        # Get instrument
        instrument_obj = self._get_instrument(instrument_name)
        
        # Convert notes
        offset = 0
        output_notes = []
        
        for pattern in notes_list:
            # Parse chord
            if ('.' in pattern) or pattern.isdigit():
                notes_in_chord = pattern.split('.')
                notes = []
                for current_note in notes_in_chord:
                    try:
                        new_note = note.Note(int(current_note))
                        new_note.storedInstrument = instrument_obj
                        new_note.quarterLength = note_duration
                        notes.append(new_note)
                    except:
                        continue
                
                if notes:
                    new_chord = chord.Chord(notes)
                    new_chord.offset = offset
                    new_chord.quarterLength = note_duration
                    output_notes.append(new_chord)
            # Parse note
            else:
                try:
                    new_note = note.Note(pattern)
                    new_note.offset = offset
                    new_note.storedInstrument = instrument_obj
                    new_note.quarterLength = note_duration
                    output_notes.append(new_note)
                except:
                    continue
            
            offset += note_duration
        
        # Create stream
        midi_stream = stream.Stream(output_notes)
        midi_stream.insert(0, instrument_obj)
        midi_stream.insert(0, tempo.MetronomeMark(number=bpm))
        
        # Write file
        midi_stream.write('midi', fp=filepath)
        
        return filepath

    def _get_instrument(self, instrument_name: str):
        """Get music21 instrument object"""
        instrument_map = {
            'Piano': instrument.Piano(),
            'Guitar': instrument.Guitar(),
            'Violin': instrument.Violin(),
            'Flute': instrument.Flute(),
            'Trumpet': instrument.Trumpet(),
            'Cello': instrument.Violoncello(),
            'Harp': instrument.Harp(),
            'Organ': instrument.Organ()
        }

        return instrument_map.get(instrument_name, instrument.Piano())