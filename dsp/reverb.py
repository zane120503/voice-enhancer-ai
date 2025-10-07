"""
Reverb Module - Room simulation and reverb effects
"""

import numpy as np
from scipy import signal
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class ReverbProcessor:
    """Reverb processing with room simulation"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        
        # Room presets
        self.room_presets = {
            'small_room': {'size': 0.2, 'damping': 0.8, 'pre_delay': 0.01},
            'medium_room': {'size': 0.3, 'damping': 0.6, 'pre_delay': 0.02},
            'large_room': {'size': 0.5, 'damping': 0.4, 'pre_delay': 0.05},
            'hall': {'size': 0.7, 'damping': 0.3, 'pre_delay': 0.08},
            'cathedral': {'size': 0.9, 'damping': 0.2, 'pre_delay': 0.12}
        }
    
    def apply_reverb(self, 
                    audio: np.ndarray,
                    room_size: float = 0.3,
                    damping: float = 0.5,
                    pre_delay: float = 0.02,
                    wet_mix: float = 0.3) -> np.ndarray:
        """
        Apply reverb to audio
        Args:
            audio: Input audio signal
            room_size: Room size (0.0 to 1.0)
            damping: High frequency damping (0.0 to 1.0)
            pre_delay: Pre-delay in seconds
            wet_mix: Wet signal mix (0.0 to 1.0)
        Returns:
            Audio with reverb applied
        """
        try:
            if len(audio) == 0:
                return audio
            
            # Generate reverb impulse response
            impulse_response = self._generate_impulse_response(
                room_size, damping, pre_delay
            )
            
            # Apply convolution
            reverb_signal = signal.convolve(audio, impulse_response, mode='same')
            
            # Mix dry and wet signals
            output = (1 - wet_mix) * audio + wet_mix * reverb_signal
            
            # Normalize to prevent clipping
            max_val = np.max(np.abs(output))
            if max_val > 1.0:
                output = output / max_val * 0.95
            
            logger.info(f"Applied reverb: room_size={room_size:.2f}, damping={damping:.2f}")
            return output
            
        except Exception as e:
            logger.error(f"Error applying reverb: {e}")
            return audio
    
    def _generate_impulse_response(self, 
                                  room_size: float, 
                                  damping: float, 
                                  pre_delay: float) -> np.ndarray:
        """Generate reverb impulse response"""
        try:
            # Calculate reverb length based on room size
            reverb_length = int(room_size * self.sample_rate * 2)  # 2 seconds max
            
            # Pre-delay samples
            pre_delay_samples = int(pre_delay * self.sample_rate)
            
            # Generate random noise for reverb tail
            noise = np.random.randn(reverb_length)
            
            # Apply exponential decay
            decay_time = room_size * 1.5  # seconds
            decay_samples = int(decay_time * self.sample_rate)
            
            # Create decay envelope
            t = np.arange(reverb_length) / self.sample_rate
            decay_envelope = np.exp(-t / decay_time)
            
            # Apply decay
            reverb_tail = noise * decay_envelope
            
            # Apply high-frequency damping
            if damping > 0:
                # Simple low-pass filter for damping
                cutoff = 8000 * (1 - damping)  # Hz
                nyquist = self.sample_rate / 2
                normalized_cutoff = cutoff / nyquist
                
                # Design Butterworth filter
                b, a = signal.butter(2, normalized_cutoff, btype='low')
                reverb_tail = signal.lfilter(b, a, reverb_tail)
            
            # Add pre-delay
            impulse_response = np.zeros(pre_delay_samples + reverb_length)
            impulse_response[pre_delay_samples:] = reverb_tail
            
            # Normalize
            impulse_response = impulse_response / np.max(np.abs(impulse_response))
            
            return impulse_response
            
        except Exception as e:
            logger.error(f"Error generating impulse response: {e}")
            # Return simple delay as fallback
            delay_samples = int(0.1 * self.sample_rate)
            return np.zeros(delay_samples)
    
    def apply_room_preset(self, 
                         audio: np.ndarray, 
                         preset_name: str,
                         wet_mix: float = 0.3) -> np.ndarray:
        """
        Apply reverb using a room preset
        Args:
            audio: Input audio signal
            preset_name: Name of room preset
            wet_mix: Wet signal mix
        Returns:
            Audio with reverb applied
        """
        try:
            if preset_name not in self.room_presets:
                logger.warning(f"Unknown room preset: {preset_name}")
                return audio
            
            preset = self.room_presets[preset_name]
            
            return self.apply_reverb(
                audio,
                room_size=preset['size'],
                damping=preset['damping'],
                pre_delay=preset['pre_delay'],
                wet_mix=wet_mix
            )
            
        except Exception as e:
            logger.error(f"Error applying room preset: {e}")
            return audio
    
    def get_available_presets(self) -> list:
        """Get list of available room presets"""
        return list(self.room_presets.keys())
    
    def analyze_room_characteristics(self, audio: np.ndarray) -> Dict[str, float]:
        """
        Analyze audio to suggest room characteristics
        Args:
            audio: Input audio signal
        Returns:
            Suggested room characteristics
        """
        try:
            # Analyze frequency content
            fft = np.fft.fft(audio)
            freqs = np.fft.fftfreq(len(audio), 1/self.sample_rate)
            magnitude = np.abs(fft)
            
            # Analyze different frequency bands
            low_energy = np.mean(magnitude[(freqs >= 20) & (freqs <= 200)])
            mid_energy = np.mean(magnitude[(freqs >= 200) & (freqs <= 2000)])
            high_energy = np.mean(magnitude[(freqs >= 2000) & (freqs <= 8000)])
            
            # Suggest room size based on content
            if low_energy > mid_energy and low_energy > high_energy:
                # Bass-heavy content - suggest larger room
                suggested_size = 0.6
                suggested_damping = 0.4
            elif high_energy > mid_energy:
                # Bright content - suggest smaller room with more damping
                suggested_size = 0.3
                suggested_damping = 0.7
            else:
                # Balanced content - medium room
                suggested_size = 0.4
                suggested_damping = 0.5
            
            return {
                'room_size': suggested_size,
                'damping': suggested_damping,
                'pre_delay': 0.02,
                'wet_mix': 0.3
            }
            
        except Exception as e:
            logger.error(f"Error analyzing room characteristics: {e}")
            return {
                'room_size': 0.3,
                'damping': 0.5,
                'pre_delay': 0.02,
                'wet_mix': 0.3
            }
