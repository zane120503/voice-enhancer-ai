"""
Compressor Module - Dynamic range compression
"""

import numpy as np
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class Compressor:
    """Dynamic range compressor for audio processing"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        
        # Compressor presets
        self.presets = {
            'vocal': {'threshold': 0.5, 'ratio': 3.0, 'attack': 0.01, 'release': 0.1},
            'music': {'threshold': 0.6, 'ratio': 2.0, 'attack': 0.02, 'release': 0.15},
            'speech': {'threshold': 0.4, 'ratio': 4.0, 'attack': 0.005, 'release': 0.08},
            'gentle': {'threshold': 0.7, 'ratio': 1.5, 'attack': 0.03, 'release': 0.2},
            'aggressive': {'threshold': 0.3, 'ratio': 6.0, 'attack': 0.001, 'release': 0.05}
        }
    
    def apply_compression(self,
                         audio: np.ndarray,
                         threshold: float = 0.5,
                         ratio: float = 3.0,
                         attack: float = 0.01,
                         release: float = 0.1,
                         makeup_gain: float = 0.0) -> np.ndarray:
        """
        Apply dynamic range compression
        Args:
            audio: Input audio signal
            threshold: Compression threshold (0.0 to 1.0)
            ratio: Compression ratio (1.0 = no compression)
            attack: Attack time in seconds
            release: Release time in seconds
            makeup_gain: Makeup gain in dB
        Returns:
            Compressed audio signal
        """
        try:
            if len(audio) == 0:
                return audio
            
            # Convert parameters
            attack_samples = int(attack * self.sample_rate)
            release_samples = int(release * self.sample_rate)
            
            # Initialize
            compressed_audio = np.zeros_like(audio)
            envelope = np.zeros_like(audio)
            
            # Process each sample
            for i in range(len(audio)):
                # Calculate input level
                input_level = abs(audio[i])
                
                # Update envelope
                if i == 0:
                    envelope[i] = input_level
                else:
                    if input_level > envelope[i-1]:
                        # Attack phase
                        envelope[i] = envelope[i-1] + (input_level - envelope[i-1]) / max(attack_samples, 1)
                    else:
                        # Release phase
                        envelope[i] = envelope[i-1] + (input_level - envelope[i-1]) / max(release_samples, 1)
                
                # Apply compression
                if envelope[i] > threshold:
                    # Calculate compression
                    over_threshold = envelope[i] - threshold
                    compressed_over = over_threshold / ratio
                    compressed_level = threshold + compressed_over
                    
                    # Calculate gain reduction
                    gain_reduction = compressed_level / envelope[i]
                else:
                    # No compression needed
                    gain_reduction = 1.0
                
                # Apply gain reduction
                compressed_audio[i] = audio[i] * gain_reduction
            
            # Apply makeup gain
            if makeup_gain != 0:
                makeup_linear = 10 ** (makeup_gain / 20.0)
                compressed_audio *= makeup_linear
            
            # Normalize to prevent clipping
            max_val = np.max(np.abs(compressed_audio))
            if max_val > 1.0:
                compressed_audio = compressed_audio / max_val * 0.95
            
            logger.info(f"Applied compression: threshold={threshold:.2f}, ratio={ratio:.1f}")
            return compressed_audio
            
        except Exception as e:
            logger.error(f"Error applying compression: {e}")
            return audio
    
    def apply_preset(self, 
                    audio: np.ndarray, 
                    preset_name: str,
                    makeup_gain: float = 0.0) -> np.ndarray:
        """
        Apply compression using a preset
        Args:
            audio: Input audio signal
            preset_name: Name of compression preset
            makeup_gain: Makeup gain in dB
        Returns:
            Compressed audio signal
        """
        try:
            if preset_name not in self.presets:
                logger.warning(f"Unknown compression preset: {preset_name}")
                return audio
            
            preset = self.presets[preset_name]
            
            return self.apply_compression(
                audio,
                threshold=preset['threshold'],
                ratio=preset['ratio'],
                attack=preset['attack'],
                release=preset['release'],
                makeup_gain=makeup_gain
            )
            
        except Exception as e:
            logger.error(f"Error applying compression preset: {e}")
            return audio
    
    def get_available_presets(self) -> list:
        """Get list of available compression presets"""
        return list(self.presets.keys())
    
    def analyze_dynamic_range(self, audio: np.ndarray) -> Dict[str, float]:
        """
        Analyze audio dynamic range
        Args:
            audio: Input audio signal
        Returns:
            Dynamic range analysis
        """
        try:
            # Calculate RMS and peak levels
            rms = np.sqrt(np.mean(audio ** 2))
            peak = np.max(np.abs(audio))
            
            # Calculate dynamic range
            dynamic_range = 20 * np.log10(peak / (rms + 1e-10))
            
            # Analyze level distribution
            levels = np.abs(audio)
            percentile_95 = np.percentile(levels, 95)
            percentile_5 = np.percentile(levels, 5)
            
            # Suggest compression settings
            if dynamic_range > 20:
                # High dynamic range - suggest moderate compression
                suggested_threshold = 0.6
                suggested_ratio = 2.0
            elif dynamic_range > 10:
                # Medium dynamic range - suggest light compression
                suggested_threshold = 0.7
                suggested_ratio = 1.5
            else:
                # Low dynamic range - suggest gentle compression
                suggested_threshold = 0.8
                suggested_ratio = 1.2
            
            return {
                'rms_level': float(rms),
                'peak_level': float(peak),
                'dynamic_range_db': float(dynamic_range),
                'percentile_95': float(percentile_95),
                'percentile_5': float(percentile_5),
                'suggested_threshold': suggested_threshold,
                'suggested_ratio': suggested_ratio
            }
            
        except Exception as e:
            logger.error(f"Error analyzing dynamic range: {e}")
            return {
                'rms_level': 0.0,
                'peak_level': 0.0,
                'dynamic_range_db': 0.0,
                'percentile_95': 0.0,
                'percentile_5': 0.0,
                'suggested_threshold': 0.5,
                'suggested_ratio': 3.0
            }
    
    def sidechain_compression(self,
                             audio: np.ndarray,
                             sidechain_signal: np.ndarray,
                             threshold: float = 0.5,
                             ratio: float = 3.0,
                             attack: float = 0.01,
                             release: float = 0.1) -> np.ndarray:
        """
        Apply sidechain compression
        Args:
            audio: Audio to compress
            sidechain_signal: Signal to trigger compression
            threshold: Compression threshold
            ratio: Compression ratio
            attack: Attack time
            release: Release time
        Returns:
            Sidechain compressed audio
        """
        try:
            if len(audio) != len(sidechain_signal):
                logger.error("Audio and sidechain signals must have same length")
                return audio
            
            # Use sidechain signal to control compression
            # This is a simplified implementation
            compressed_audio = np.zeros_like(audio)
            
            # Calculate sidechain envelope
            sidechain_envelope = np.abs(sidechain_signal)
            
            # Apply compression based on sidechain
            for i in range(len(audio)):
                if sidechain_envelope[i] > threshold:
                    # Calculate compression amount
                    over_threshold = sidechain_envelope[i] - threshold
                    compressed_over = over_threshold / ratio
                    compressed_level = threshold + compressed_over
                    
                    # Calculate gain reduction
                    gain_reduction = compressed_level / sidechain_envelope[i]
                else:
                    gain_reduction = 1.0
                
                # Apply to audio
                compressed_audio[i] = audio[i] * gain_reduction
            
            logger.info("Applied sidechain compression")
            return compressed_audio
            
        except Exception as e:
            logger.error(f"Error applying sidechain compression: {e}")
            return audio
