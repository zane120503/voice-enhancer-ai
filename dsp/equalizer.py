"""
Equalizer Module - Multi-band EQ processing
"""

import numpy as np
from scipy import signal
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class Equalizer:
    """Multi-band equalizer for audio processing"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.bands = {
            'low': {'freq': 200, 'q': 0.7},
            'mid': {'freq': 2000, 'q': 0.7}, 
            'high': {'freq': 8000, 'q': 0.7}
        }
        
    def apply_eq(self, 
                audio: np.ndarray, 
                eq_settings: Dict[str, float],
                preserve_character: bool = True) -> np.ndarray:
        """
        Apply equalization to audio
        Args:
            audio: Input audio signal
            eq_settings: EQ settings {'low': gain, 'mid': gain, 'high': gain}
            preserve_character: Reduce EQ strength to preserve voice character
        Returns:
            Equalized audio signal
        """
        try:
            if len(audio) == 0:
                return audio
            
            # Reduce EQ strength if preserving character
            if preserve_character:
                eq_settings = {k: v * 0.5 for k, v in eq_settings.items()}
            
            # Apply EQ for each band
            processed_audio = np.copy(audio)
            
            for band, gain_db in eq_settings.items():
                if abs(gain_db) > 0.1:  # Only apply if significant gain
                    processed_audio = self._apply_band_eq(
                        processed_audio, 
                        band, 
                        gain_db
                    )
                    logger.info(f"Applied {band} EQ: {gain_db:.1f} dB")
            
            return processed_audio
            
        except Exception as e:
            logger.error(f"Error applying EQ: {e}")
            return audio
    
    def _apply_band_eq(self, audio: np.ndarray, band: str, gain_db: float) -> np.ndarray:
        """Apply EQ to specific frequency band"""
        try:
            if band not in self.bands:
                logger.warning(f"Unknown EQ band: {band}")
                return audio
            
            band_info = self.bands[band]
            freq = band_info['freq']
            q = band_info['q']
            
            # Convert gain from dB to linear
            gain_linear = 10 ** (gain_db / 20.0)
            
            # Design biquad filter
            if gain_db > 0:
                # Boost filter
                b, a = self._design_boost_filter(freq, gain_linear, q)
            else:
                # Cut filter
                b, a = self._design_cut_filter(freq, gain_linear, q)
            
            # Apply filter
            filtered_audio = signal.lfilter(b, a, audio)
            
            return filtered_audio
            
        except Exception as e:
            logger.error(f"Error applying band EQ: {e}")
            return audio
    
    def _design_boost_filter(self, freq: float, gain: float, q: float) -> Tuple[np.ndarray, np.ndarray]:
        """Design boost filter"""
        try:
            # Normalize frequency
            w = 2 * np.pi * freq / self.sample_rate
            
            # Calculate filter coefficients
            alpha = np.sin(w) / (2 * q)
            cos_w = np.cos(w)
            
            # Boost filter coefficients
            b0 = 1 + alpha * gain
            b1 = -2 * cos_w
            b2 = 1 - alpha * gain
            a0 = 1 + alpha / gain
            a1 = -2 * cos_w
            a2 = 1 - alpha / gain
            
            # Normalize
            b = np.array([b0, b1, b2]) / a0
            a = np.array([a0, a1, a2]) / a0
            
            return b, a
            
        except Exception as e:
            logger.error(f"Error designing boost filter: {e}")
            # Return identity filter
            return np.array([1.0]), np.array([1.0])
    
    def _design_cut_filter(self, freq: float, gain: float, q: float) -> Tuple[np.ndarray, np.ndarray]:
        """Design cut filter"""
        try:
            # Normalize frequency
            w = 2 * np.pi * freq / self.sample_rate
            
            # Calculate filter coefficients
            alpha = np.sin(w) / (2 * q)
            cos_w = np.cos(w)
            
            # Cut filter coefficients
            b0 = 1 + alpha
            b1 = -2 * cos_w
            b2 = 1 - alpha
            a0 = 1 + alpha * gain
            a1 = -2 * cos_w
            a2 = 1 - alpha * gain
            
            # Normalize
            b = np.array([b0, b1, b2]) / a0
            a = np.array([a0, a1, a2]) / a0
            
            return b, a
            
        except Exception as e:
            logger.error(f"Error designing cut filter: {e}")
            # Return identity filter
            return np.array([1.0]), np.array([1.0])
    
    def get_frequency_response(self, 
                             eq_settings: Dict[str, float],
                             frequencies: Optional[np.ndarray] = None) -> Tuple[np.ndarray, np.ndarray]:
        """
        Get frequency response of EQ settings
        Args:
            eq_settings: EQ settings
            frequencies: Frequency array (if None, use default)
        Returns:
            frequencies, magnitude_response
        """
        try:
            if frequencies is None:
                frequencies = np.logspace(1, 4, 1000)  # 10 Hz to 10 kHz
            
            # Initialize response
            total_response = np.ones_like(frequencies)
            
            # Calculate response for each band
            for band, gain_db in eq_settings.items():
                if band in self.bands and abs(gain_db) > 0.1:
                    band_info = self.bands[band]
                    freq = band_info['freq']
                    q = band_info['q']
                    
                    # Calculate band response
                    band_response = self._calculate_band_response(
                        frequencies, freq, gain_db, q
                    )
                    total_response *= band_response
            
            return frequencies, total_response
            
        except Exception as e:
            logger.error(f"Error calculating frequency response: {e}")
            return frequencies, np.ones_like(frequencies)
    
    def _calculate_band_response(self, 
                               frequencies: np.ndarray, 
                               center_freq: float, 
                               gain_db: float, 
                               q: float) -> np.ndarray:
        """Calculate frequency response for a single band"""
        try:
            # Convert to linear gain
            gain_linear = 10 ** (gain_db / 20.0)
            
            # Calculate response
            w = 2 * np.pi * frequencies / self.sample_rate
            wc = 2 * np.pi * center_freq / self.sample_rate
            
            # Band response formula
            response = np.sqrt(
                1 + (gain_linear - 1) * (1 / (1 + ((w - wc) / (wc / (2 * q))) ** 2))
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error calculating band response: {e}")
            return np.ones_like(frequencies)
    
    def suggest_eq_settings(self, 
                          audio: np.ndarray, 
                          voice_type: str = "unknown") -> Dict[str, float]:
        """
        Suggest EQ settings based on audio analysis
        Args:
            audio: Input audio signal
            voice_type: Type of voice (soprano, alto, tenor, baritone, bass)
        Returns:
            Suggested EQ settings
        """
        try:
            # Analyze audio spectrum
            spectrum = self._analyze_spectrum(audio)
            
            # Get voice-specific suggestions
            voice_suggestions = self._get_voice_suggestions(voice_type)
            
            # Combine analysis with voice type
            suggested_eq = {}
            
            for band in ['low', 'mid', 'high']:
                # Start with voice type suggestion
                base_gain = voice_suggestions.get(band, 0.0)
                
                # Adjust based on spectrum analysis
                if band == 'low':
                    # Boost low if lacking bass
                    if spectrum['low_energy'] < 0.3:
                        base_gain += 1.0
                elif band == 'mid':
                    # Adjust mid based on clarity
                    if spectrum['mid_clarity'] < 0.5:
                        base_gain += 0.5
                elif band == 'high':
                    # Boost high if lacking brightness
                    if spectrum['high_energy'] < 0.4:
                        base_gain += 1.5
                
                suggested_eq[band] = np.clip(base_gain, -6.0, 6.0)
            
            logger.info(f"Suggested EQ for {voice_type}: {suggested_eq}")
            return suggested_eq
            
        except Exception as e:
            logger.error(f"Error suggesting EQ settings: {e}")
            return {'low': 0.0, 'mid': 0.0, 'high': 0.0}
    
    def _analyze_spectrum(self, audio: np.ndarray) -> Dict[str, float]:
        """Analyze audio spectrum for EQ suggestions"""
        try:
            # Calculate FFT
            fft = np.fft.fft(audio)
            freqs = np.fft.fftfreq(len(audio), 1/self.sample_rate)
            magnitude = np.abs(fft)
            
            # Analyze different frequency bands
            low_mask = (freqs >= 20) & (freqs <= 200)
            mid_mask = (freqs >= 200) & (freqs <= 2000)
            high_mask = (freqs >= 2000) & (freqs <= 8000)
            
            low_energy = np.mean(magnitude[low_mask]) if np.any(low_mask) else 0
            mid_energy = np.mean(magnitude[mid_mask]) if np.any(mid_mask) else 0
            high_energy = np.mean(magnitude[high_mask]) if np.any(high_mask) else 0
            
            # Normalize
            total_energy = low_energy + mid_energy + high_energy
            if total_energy > 0:
                low_energy /= total_energy
                mid_energy /= total_energy
                high_energy /= total_energy
            
            return {
                'low_energy': float(low_energy),
                'mid_energy': float(mid_energy),
                'high_energy': float(high_energy),
                'mid_clarity': float(mid_energy / (low_energy + high_energy + 1e-6))
            }
            
        except Exception as e:
            logger.error(f"Error analyzing spectrum: {e}")
            return {
                'low_energy': 0.33,
                'mid_energy': 0.33,
                'high_energy': 0.33,
                'mid_clarity': 0.5
            }
    
    def _get_voice_suggestions(self, voice_type: str) -> Dict[str, float]:
        """Get EQ suggestions based on voice type"""
        suggestions = {
            'soprano': {'low': 0.0, 'mid': 1.0, 'high': 2.0},
            'alto': {'low': 1.0, 'mid': 0.0, 'high': 1.0},
            'tenor': {'low': 0.0, 'mid': 1.0, 'high': 0.0},
            'baritone': {'low': 2.0, 'mid': 1.0, 'high': 0.0},
            'bass': {'low': 3.0, 'mid': 0.0, 'high': -1.0}
        }
        
        return suggestions.get(voice_type, {'low': 0.0, 'mid': 0.0, 'high': 0.0})
