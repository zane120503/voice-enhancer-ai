"""
Pitch Correction Module - AutoTune functionality
"""

import numpy as np
import librosa
from typing import Tuple, Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class PitchCorrector:
    """Pitch correction with AutoTune-like functionality"""
    
    def __init__(self, 
                 sample_rate: int = 44100,
                 max_shift_semitones: float = 2.0,
                 sensitivity: float = 0.5):
        self.sample_rate = sample_rate
        self.max_shift_semitones = max_shift_semitones
        self.sensitivity = sensitivity
        
        # Pitch detection parameters
        self.f0_min = 50.0
        self.f0_max = 400.0
        self.hop_length = 512
        
    def detect_pitch(self, audio: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Detect pitch (F0) in audio signal
        Returns:
            f0: Fundamental frequency
            voiced: Boolean array indicating voiced regions
        """
        try:
            # Use librosa for pitch detection
            f0, voiced_flag, voiced_probs = librosa.pyin(
                audio,
                fmin=self.f0_min,
                fmax=self.f0_max,
                sr=self.sample_rate,
                hop_length=self.hop_length
            )
            
            # Convert to boolean array
            voiced = voiced_flag.astype(bool)
            
            return f0, voiced
            
        except Exception as e:
            logger.error(f"Error in pitch detection: {e}")
            # Return empty arrays on error
            return np.array([]), np.array([])
    
    def correct_pitch(self, 
                     audio: np.ndarray, 
                     target_pitch: Optional[float] = None,
                     correction_strength: float = 1.0) -> np.ndarray:
        """
        Correct pitch of audio signal
        Args:
            audio: Input audio signal
            target_pitch: Target pitch in Hz (if None, auto-correct)
            correction_strength: Strength of correction (0.0 to 1.0)
        Returns:
            Corrected audio signal
        """
        try:
            if len(audio) == 0:
                return audio
            
            # Detect current pitch
            f0, voiced = self.detect_pitch(audio)
            
            if len(f0) == 0 or not np.any(voiced):
                logger.warning("No pitch detected, returning original audio")
                return audio
            
            # Calculate pitch correction
            if target_pitch is None:
                # Auto-correct: stabilize pitch around median
                median_pitch = np.median(f0[voiced])
                target_pitch = median_pitch
            
            # Calculate semitone shift needed
            pitch_shift = self._calculate_pitch_shift(f0, target_pitch)
            
            # Apply correction strength
            pitch_shift *= correction_strength
            
            # Limit maximum shift
            pitch_shift = np.clip(pitch_shift, -self.max_shift_semitones, self.max_shift_semitones)
            
            # Apply pitch shifting
            if abs(pitch_shift) > 0.1:  # Only shift if significant
                corrected_audio = librosa.effects.pitch_shift(
                    audio,
                    sr=self.sample_rate,
                    n_steps=pitch_shift
                )
                logger.info(f"Applied pitch correction: {pitch_shift:.2f} semitones")
                return corrected_audio
            else:
                logger.info("No pitch correction needed")
                return audio
                
        except Exception as e:
            logger.error(f"Error in pitch correction: {e}")
            return audio
    
    def _calculate_pitch_shift(self, f0: np.ndarray, target_pitch: float) -> float:
        """Calculate semitone shift needed to reach target pitch"""
        try:
            # Use median of voiced regions
            voiced_f0 = f0[f0 > 0]
            if len(voiced_f0) == 0:
                return 0.0
            
            current_pitch = np.median(voiced_f0)
            
            # Calculate semitone difference
            semitone_shift = 12 * np.log2(target_pitch / current_pitch)
            
            return semitone_shift
            
        except Exception as e:
            logger.error(f"Error calculating pitch shift: {e}")
            return 0.0
    
    def auto_tune(self, audio: np.ndarray, scale: str = "C_major") -> np.ndarray:
        """
        Auto-tune audio to musical scale
        Args:
            audio: Input audio signal
            scale: Musical scale to tune to
        Returns:
            Auto-tuned audio signal
        """
        try:
            # Detect pitch
            f0, voiced = self.detect_pitch(audio)
            
            if len(f0) == 0 or not np.any(voiced):
                return audio
            
            # Get scale notes
            scale_notes = self._get_scale_notes(scale)
            
            # Correct each frame to nearest scale note
            corrected_audio = np.copy(audio)
            frame_length = self.hop_length
            
            for i, (freq, is_voiced) in enumerate(zip(f0, voiced)):
                if not is_voiced or freq <= 0:
                    continue
                
                # Find nearest scale note
                target_freq = self._find_nearest_scale_note(freq, scale_notes)
                
                # Calculate shift needed
                shift = 12 * np.log2(target_freq / freq)
                
                # Apply shift to this frame
                start_idx = i * frame_length
                end_idx = min((i + 1) * frame_length, len(audio))
                
                if end_idx > start_idx:
                    frame = audio[start_idx:end_idx]
                    if abs(shift) > 0.1:  # Only shift if significant
                        shifted_frame = librosa.effects.pitch_shift(
                            frame,
                            sr=self.sample_rate,
                            n_steps=shift
                        )
                        corrected_audio[start_idx:end_idx] = shifted_frame
            
            logger.info(f"Applied auto-tune to scale: {scale}")
            return corrected_audio
            
        except Exception as e:
            logger.error(f"Error in auto-tune: {e}")
            return audio
    
    def _get_scale_notes(self, scale: str) -> list:
        """Get frequencies for scale notes"""
        # A4 = 440 Hz
        a4 = 440.0
        scale_notes = []
        
        # Define scale intervals (in semitones from root)
        scale_intervals = {
            "C_major": [0, 2, 4, 5, 7, 9, 11],
            "C_minor": [0, 2, 3, 5, 7, 8, 10],
            "pentatonic": [0, 2, 4, 7, 9]
        }
        
        if scale not in scale_intervals:
            scale = "C_major"
        
        intervals = scale_intervals[scale]
        
        # Generate frequencies for multiple octaves
        for octave in range(2, 6):  # C2 to C6
            for interval in intervals:
                note_freq = a4 * (2 ** ((interval - 9 + (octave - 4) * 12) / 12))
                scale_notes.append(note_freq)
        
        return sorted(scale_notes)
    
    def _find_nearest_scale_note(self, freq: float, scale_notes: list) -> float:
        """Find nearest scale note to given frequency"""
        if not scale_notes:
            return freq
        
        # Find closest note
        distances = [abs(freq - note) for note in scale_notes]
        closest_idx = np.argmin(distances)
        
        return scale_notes[closest_idx]
    
    def get_pitch_statistics(self, audio: np.ndarray) -> Dict[str, float]:
        """Get pitch statistics for audio"""
        try:
            f0, voiced = self.detect_pitch(audio)
            
            if len(f0) == 0 or not np.any(voiced):
                return {
                    "mean_pitch": 0.0,
                    "pitch_std": 0.0,
                    "pitch_range": 0.0,
                    "voiced_ratio": 0.0
                }
            
            voiced_f0 = f0[voiced]
            
            return {
                "mean_pitch": float(np.mean(voiced_f0)),
                "pitch_std": float(np.std(voiced_f0)),
                "pitch_range": float(np.max(voiced_f0) - np.min(voiced_f0)),
                "voiced_ratio": float(np.sum(voiced) / len(voiced))
            }
            
        except Exception as e:
            logger.error(f"Error getting pitch statistics: {e}")
            return {
                "mean_pitch": 0.0,
                "pitch_std": 0.0,
                "pitch_range": 0.0,
                "voiced_ratio": 0.0
            }
