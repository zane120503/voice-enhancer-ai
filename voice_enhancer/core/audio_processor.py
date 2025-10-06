"""
Audio processing core module
Xử lý các tác vụ cơ bản với audio: pitch, EQ, reverb, compression
"""

import numpy as np
import librosa
import soundfile as sf
from scipy import signal
from typing import Tuple, Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class AudioProcessor:
    """Core audio processing class"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.frame_length = 2048
        self.hop_length = 512
        
    def load_audio(self, file_path: str) -> Tuple[np.ndarray, int]:
        """Load audio file"""
        try:
            audio, sr = librosa.load(file_path, sr=self.sample_rate)
            return audio, sr
        except Exception as e:
            logger.error(f"Error loading audio: {e}")
            raise
    
    def save_audio(self, audio: np.ndarray, file_path: str, sample_rate: int = None):
        """Save audio to file"""
        try:
            sr = sample_rate or self.sample_rate
            sf.write(file_path, audio, sr)
        except Exception as e:
            logger.error(f"Error saving audio: {e}")
            raise
    
    def pitch_shift(self, audio: np.ndarray, semitones: float) -> np.ndarray:
        """Pitch shifting with librosa"""
        try:
            return librosa.effects.pitch_shift(
                audio, 
                sr=self.sample_rate, 
                n_steps=semitones
            )
        except Exception as e:
            logger.error(f"Error in pitch shifting: {e}")
            return audio
    
    def apply_eq(self, audio: np.ndarray, eq_params: Dict[str, float]) -> np.ndarray:
        """Apply equalization"""
        try:
            # Simple EQ implementation
            # eq_params: {'low': gain, 'mid': gain, 'high': gain}
            low_gain = eq_params.get('low', 0.0)
            mid_gain = eq_params.get('mid', 0.0)
            high_gain = eq_params.get('high', 0.0)
            
            # Apply frequency domain filtering
            stft = librosa.stft(audio, n_fft=self.frame_length, hop_length=self.hop_length)
            magnitude = np.abs(stft)
            phase = np.angle(stft)
            
            # Simple frequency bands
            freqs = librosa.fft_frequencies(sr=self.sample_rate, n_fft=self.frame_length)
            
            # Apply gains to different frequency bands
            for i, freq in enumerate(freqs):
                if freq < 1000:  # Low frequencies
                    magnitude[i] *= (1 + low_gain/20)
                elif freq < 4000:  # Mid frequencies
                    magnitude[i] *= (1 + mid_gain/20)
                else:  # High frequencies
                    magnitude[i] *= (1 + high_gain/20)
            
            # Reconstruct audio
            stft_modified = magnitude * np.exp(1j * phase)
            return librosa.istft(stft_modified, hop_length=self.hop_length)
            
        except Exception as e:
            logger.error(f"Error in EQ: {e}")
            return audio
    
    def apply_reverb(self, audio: np.ndarray, room_size: float = 0.3, damping: float = 0.5) -> np.ndarray:
        """Apply reverb effect"""
        try:
            # Simple reverb using convolution
            reverb_length = int(self.sample_rate * room_size)
            reverb = np.random.randn(reverb_length) * np.exp(-np.arange(reverb_length) * damping / reverb_length)
            reverb = reverb / np.max(np.abs(reverb))
            
            return signal.convolve(audio, reverb, mode='same')
        except Exception as e:
            logger.error(f"Error in reverb: {e}")
            return audio
    
    def apply_compression(self, audio: np.ndarray, threshold: float = 0.5, ratio: float = 4.0, attack: float = 0.01, release: float = 0.1) -> np.ndarray:
        """Apply dynamic range compression"""
        try:
            # Simple compression algorithm
            attack_samples = int(attack * self.sample_rate)
            release_samples = int(release * self.sample_rate)
            
            compressed = np.copy(audio)
            envelope = np.zeros_like(audio)
            
            for i in range(1, len(audio)):
                input_level = abs(audio[i])
                
                if input_level > envelope[i-1]:
                    # Attack phase
                    envelope[i] = envelope[i-1] + (input_level - envelope[i-1]) / attack_samples
                else:
                    # Release phase
                    envelope[i] = envelope[i-1] + (input_level - envelope[i-1]) / release_samples
                
                if envelope[i] > threshold:
                    # Apply compression
                    gain_reduction = 1.0 - (1.0 - 1.0/ratio) * (envelope[i] - threshold) / (1.0 - threshold)
                    compressed[i] *= gain_reduction
            
            return compressed
        except Exception as e:
            logger.error(f"Error in compression: {e}")
            return audio
    
    def normalize_audio(self, audio: np.ndarray, target_db: float = -3.0) -> np.ndarray:
        """Normalize audio to target dB level"""
        try:
            rms = np.sqrt(np.mean(audio**2))
            if rms > 0:
                target_rms = 10**(target_db/20)
                return audio * (target_rms / rms)
            return audio
        except Exception as e:
            logger.error(f"Error in normalization: {e}")
            return audio
