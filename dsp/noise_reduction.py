"""
Noise Reduction Module - Spectral noise reduction
"""

import numpy as np
from scipy import signal
from typing import Dict, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class NoiseReducer:
    """Spectral noise reduction for audio processing"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.frame_length = 2048
        self.hop_length = 512
        
        # Noise reduction presets
        self.presets = {
            'light': {'aggressiveness': 0.3, 'sensitivity': 0.5},
            'moderate': {'aggressiveness': 0.5, 'sensitivity': 0.7},
            'heavy': {'aggressiveness': 0.8, 'sensitivity': 0.9},
            'speech': {'aggressiveness': 0.6, 'sensitivity': 0.8},
            'music': {'aggressiveness': 0.4, 'sensitivity': 0.6}
        }
    
    def reduce_noise(self,
                    audio: np.ndarray,
                    aggressiveness: float = 0.5,
                    sensitivity: float = 0.7,
                    noise_profile: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Reduce noise from audio signal
        Args:
            audio: Input audio signal
            aggressiveness: Noise reduction strength (0.0 to 1.0)
            sensitivity: Noise detection sensitivity (0.0 to 1.0)
            noise_profile: Pre-computed noise profile
        Returns:
            Noise-reduced audio signal
        """
        try:
            if len(audio) == 0:
                return audio
            
            # If no noise profile provided, estimate from audio
            if noise_profile is None:
                noise_profile = self._estimate_noise_profile(audio)
            
            # Apply spectral noise reduction
            reduced_audio = self._spectral_subtraction(
                audio, noise_profile, aggressiveness, sensitivity
            )
            
            logger.info(f"Applied noise reduction: aggressiveness={aggressiveness:.2f}")
            return reduced_audio
            
        except Exception as e:
            logger.error(f"Error reducing noise: {e}")
            return audio
    
    def _estimate_noise_profile(self, audio: np.ndarray) -> np.ndarray:
        """Estimate noise profile from audio signal"""
        try:
            # Use first 10% of audio as noise sample
            noise_length = max(1024, len(audio) // 10)
            noise_sample = audio[:noise_length]
            
            # Calculate noise spectrum
            noise_fft = np.fft.fft(noise_sample)
            noise_spectrum = np.abs(noise_fft)
            
            # Smooth the spectrum
            noise_spectrum = self._smooth_spectrum(noise_spectrum)
            
            return noise_spectrum
            
        except Exception as e:
            logger.error(f"Error estimating noise profile: {e}")
            # Return flat spectrum as fallback
            return np.ones(self.frame_length // 2 + 1)
    
    def _smooth_spectrum(self, spectrum: np.ndarray) -> np.ndarray:
        """Smooth spectrum to reduce artifacts"""
        try:
            # Apply moving average filter
            window_size = 5
            smoothed = np.convolve(spectrum, np.ones(window_size)/window_size, mode='same')
            
            return smoothed
            
        except Exception as e:
            logger.error(f"Error smoothing spectrum: {e}")
            return spectrum
    
    def _spectral_subtraction(self,
                            audio: np.ndarray,
                            noise_profile: np.ndarray,
                            aggressiveness: float,
                            sensitivity: float) -> np.ndarray:
        """Apply spectral subtraction noise reduction"""
        try:
            # Initialize output
            output_audio = np.zeros_like(audio)
            
            # Process in overlapping frames
            for start in range(0, len(audio) - self.frame_length, self.hop_length):
                end = start + self.frame_length
                frame = audio[start:end]
                
                # Apply window
                windowed_frame = frame * np.hanning(self.frame_length)
                
                # FFT
                frame_fft = np.fft.fft(windowed_frame)
                magnitude = np.abs(frame_fft)
                phase = np.angle(frame_fft)
                
                # Calculate noise reduction gain
                gain = self._calculate_noise_reduction_gain(
                    magnitude, noise_profile, aggressiveness, sensitivity
                )
                
                # Apply gain
                enhanced_magnitude = magnitude * gain
                
                # Reconstruct signal
                enhanced_fft = enhanced_magnitude * np.exp(1j * phase)
                enhanced_frame = np.real(np.fft.ifft(enhanced_fft))
                
                # Add to output with overlap-add
                output_audio[start:end] += enhanced_frame * np.hanning(self.frame_length)
            
            # Normalize
            max_val = np.max(np.abs(output_audio))
            if max_val > 0:
                output_audio = output_audio / max_val * np.max(np.abs(audio))
            
            return output_audio
            
        except Exception as e:
            logger.error(f"Error in spectral subtraction: {e}")
            return audio
    
    def _calculate_noise_reduction_gain(self,
                                      signal_spectrum: np.ndarray,
                                      noise_spectrum: np.ndarray,
                                      aggressiveness: float,
                                      sensitivity: float) -> np.ndarray:
        """Calculate noise reduction gain for each frequency bin"""
        try:
            # Ensure same length
            min_length = min(len(signal_spectrum), len(noise_spectrum))
            signal_spectrum = signal_spectrum[:min_length]
            noise_spectrum = noise_spectrum[:min_length]
            
            # Calculate signal-to-noise ratio
            snr = signal_spectrum / (noise_spectrum + 1e-10)
            
            # Calculate gain based on SNR
            # Higher SNR = less reduction, Lower SNR = more reduction
            gain = np.ones_like(snr)
            
            # Apply noise reduction
            noise_mask = snr < sensitivity
            gain[noise_mask] = 1.0 - aggressiveness * (1.0 - snr[noise_mask])
            
            # Smooth gain to reduce artifacts
            gain = self._smooth_spectrum(gain)
            
            # Clamp gain
            gain = np.clip(gain, 0.01, 1.0)
            
            return gain
            
        except Exception as e:
            logger.error(f"Error calculating noise reduction gain: {e}")
            return np.ones_like(signal_spectrum)
    
    def apply_preset(self,
                    audio: np.ndarray,
                    preset_name: str,
                    noise_profile: Optional[np.ndarray] = None) -> np.ndarray:
        """
        Apply noise reduction using a preset
        Args:
            audio: Input audio signal
            preset_name: Name of noise reduction preset
            noise_profile: Pre-computed noise profile
        Returns:
            Noise-reduced audio signal
        """
        try:
            if preset_name not in self.presets:
                logger.warning(f"Unknown noise reduction preset: {preset_name}")
                return audio
            
            preset = self.presets[preset_name]
            
            return self.reduce_noise(
                audio,
                aggressiveness=preset['aggressiveness'],
                sensitivity=preset['sensitivity'],
                noise_profile=noise_profile
            )
            
        except Exception as e:
            logger.error(f"Error applying noise reduction preset: {e}")
            return audio
    
    def get_available_presets(self) -> list:
        """Get list of available noise reduction presets"""
        return list(self.presets.keys())
    
    def analyze_noise_level(self, audio: np.ndarray) -> Dict[str, float]:
        """
        Analyze noise level in audio
        Args:
            audio: Input audio signal
        Returns:
            Noise level analysis
        """
        try:
            # Calculate RMS in different frequency bands
            fft = np.fft.fft(audio)
            freqs = np.fft.fftfreq(len(audio), 1/self.sample_rate)
            magnitude = np.abs(fft)
            
            # Analyze different frequency bands
            low_band = magnitude[(freqs >= 20) & (freqs <= 200)]
            mid_band = magnitude[(freqs >= 200) & (freqs <= 2000)]
            high_band = magnitude[(freqs >= 2000) & (freqs <= 8000)]
            
            # Calculate noise floor (lowest 10% of magnitudes)
            all_magnitudes = magnitude[magnitude > 0]
            if len(all_magnitudes) > 0:
                noise_floor = np.percentile(all_magnitudes, 10)
                signal_level = np.percentile(all_magnitudes, 90)
                snr_estimate = 20 * np.log10(signal_level / (noise_floor + 1e-10))
            else:
                noise_floor = 0.0
                signal_level = 0.0
                snr_estimate = 0.0
            
            # Suggest noise reduction settings
            if snr_estimate < 10:
                # Low SNR - suggest heavy reduction
                suggested_aggressiveness = 0.8
                suggested_sensitivity = 0.9
            elif snr_estimate < 20:
                # Medium SNR - suggest moderate reduction
                suggested_aggressiveness = 0.5
                suggested_sensitivity = 0.7
            else:
                # High SNR - suggest light reduction
                suggested_aggressiveness = 0.3
                suggested_sensitivity = 0.5
            
            return {
                'noise_floor': float(noise_floor),
                'signal_level': float(signal_level),
                'snr_estimate_db': float(snr_estimate),
                'low_band_energy': float(np.mean(low_band)) if len(low_band) > 0 else 0.0,
                'mid_band_energy': float(np.mean(mid_band)) if len(mid_band) > 0 else 0.0,
                'high_band_energy': float(np.mean(high_band)) if len(high_band) > 0 else 0.0,
                'suggested_aggressiveness': suggested_aggressiveness,
                'suggested_sensitivity': suggested_sensitivity
            }
            
        except Exception as e:
            logger.error(f"Error analyzing noise level: {e}")
            return {
                'noise_floor': 0.0,
                'signal_level': 0.0,
                'snr_estimate_db': 0.0,
                'low_band_energy': 0.0,
                'mid_band_energy': 0.0,
                'high_band_energy': 0.0,
                'suggested_aggressiveness': 0.5,
                'suggested_sensitivity': 0.7
            }
