"""
DSP Chain - Pipeline for combining multiple DSP effects
"""

import numpy as np
from typing import List, Dict, Any, Optional, Callable
import logging
from .pitch_correction import PitchCorrector
from .equalizer import Equalizer
from .reverb import ReverbProcessor
from .compressor import Compressor
from .noise_reduction import NoiseReducer

logger = logging.getLogger(__name__)

class DSPChain:
    """Chain multiple DSP effects in sequence"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.effects = []
        self.enabled_effects = set()
        
        # Initialize DSP modules
        self.pitch_corrector = PitchCorrector(sample_rate)
        self.equalizer = Equalizer(sample_rate)
        self.reverb = ReverbProcessor(sample_rate)
        self.compressor = Compressor(sample_rate)
        self.noise_reducer = NoiseReducer(sample_rate)
        
    def add_effect(self, 
                   effect_name: str, 
                   effect_func: Callable,
                   enabled: bool = True,
                   params: Optional[Dict[str, Any]] = None):
        """
        Add an effect to the chain
        Args:
            effect_name: Name of the effect
            effect_func: Function that applies the effect
            enabled: Whether effect is enabled
            params: Parameters for the effect
        """
        effect_info = {
            'name': effect_name,
            'function': effect_func,
            'enabled': enabled,
            'params': params or {}
        }
        
        self.effects.append(effect_info)
        
        if enabled:
            self.enabled_effects.add(effect_name)
        
        logger.info(f"Added effect: {effect_name} (enabled: {enabled})")
    
    def remove_effect(self, effect_name: str):
        """Remove an effect from the chain"""
        self.effects = [e for e in self.effects if e['name'] != effect_name]
        self.enabled_effects.discard(effect_name)
        logger.info(f"Removed effect: {effect_name}")
    
    def enable_effect(self, effect_name: str):
        """Enable an effect"""
        for effect in self.effects:
            if effect['name'] == effect_name:
                effect['enabled'] = True
                self.enabled_effects.add(effect_name)
                logger.info(f"Enabled effect: {effect_name}")
                break
    
    def disable_effect(self, effect_name: str):
        """Disable an effect"""
        for effect in self.effects:
            if effect['name'] == effect_name:
                effect['enabled'] = False
                self.enabled_effects.discard(effect_name)
                logger.info(f"Disabled effect: {effect_name}")
                break
    
    def process(self, audio: np.ndarray, preserve_character: bool = True) -> np.ndarray:
        """
        Process audio through the entire chain
        Args:
            audio: Input audio signal
            preserve_character: Reduce effect strength to preserve voice character
        Returns:
            Processed audio signal
        """
        try:
            if len(audio) == 0:
                return audio
            
            processed_audio = np.copy(audio)
            
            # Apply each enabled effect in sequence
            for effect in self.effects:
                if not effect['enabled']:
                    continue
                
                try:
                    # Apply effect with parameters
                    if effect['name'] == 'pitch_correction':
                        processed_audio = self.pitch_corrector.correct_pitch(
                            processed_audio,
                            **effect['params']
                        )
                    elif effect['name'] == 'equalizer':
                        processed_audio = self.equalizer.apply_eq(
                            processed_audio,
                            effect['params'].get('eq_settings', {}),
                            preserve_character
                        )
                    elif effect['name'] == 'reverb':
                        processed_audio = self.reverb.apply_reverb(
                            processed_audio,
                            **effect['params']
                        )
                    elif effect['name'] == 'compressor':
                        processed_audio = self.compressor.apply_compression(
                            processed_audio,
                            **effect['params']
                        )
                    elif effect['name'] == 'noise_reduction':
                        processed_audio = self.noise_reducer.reduce_noise(
                            processed_audio,
                            **effect['params']
                        )
                    else:
                        # Custom effect function
                        processed_audio = effect['function'](
                            processed_audio,
                            **effect['params']
                        )
                    
                    logger.debug(f"Applied effect: {effect['name']}")
                    
                except Exception as e:
                    logger.error(f"Error applying effect {effect['name']}: {e}")
                    # Continue with other effects
                    continue
            
            return processed_audio
            
        except Exception as e:
            logger.error(f"Error in DSP chain processing: {e}")
            return audio
    
    def create_preset(self, preset_name: str, effects_config: Dict[str, Any]):
        """
        Create a preset configuration
        Args:
            preset_name: Name of the preset
            effects_config: Configuration for effects
        """
        # Clear existing effects
        self.effects = []
        self.enabled_effects = set()
        
        # Add effects from preset
        for effect_name, config in effects_config.items():
            enabled = config.get('enabled', True)
            params = config.get('params', {})
            
            # Get effect function
            effect_func = self._get_effect_function(effect_name)
            
            if effect_func:
                self.add_effect(effect_name, effect_func, enabled, params)
        
        logger.info(f"Created preset: {preset_name}")
    
    def _get_effect_function(self, effect_name: str) -> Optional[Callable]:
        """Get effect function by name"""
        effect_functions = {
            'pitch_correction': self.pitch_corrector.correct_pitch,
            'equalizer': self.equalizer.apply_eq,
            'reverb': self.reverb.apply_reverb,
            'compressor': self.compressor.apply_compression,
            'noise_reduction': self.noise_reducer.reduce_noise
        }
        
        return effect_functions.get(effect_name)
    
    def get_chain_info(self) -> Dict[str, Any]:
        """Get information about the current chain"""
        return {
            'total_effects': len(self.effects),
            'enabled_effects': len(self.enabled_effects),
            'effects': [
                {
                    'name': e['name'],
                    'enabled': e['enabled'],
                    'params': e['params']
                }
                for e in self.effects
            ]
        }
    
    def optimize_for_realtime(self):
        """Optimize chain for realtime processing"""
        # Reorder effects for minimal latency
        # Put low-latency effects first
        low_latency_effects = ['compressor', 'equalizer', 'noise_reduction']
        high_latency_effects = ['pitch_correction', 'reverb']
        
        # Reorder effects
        reordered = []
        
        # Add low latency effects first
        for effect in self.effects:
            if effect['name'] in low_latency_effects:
                reordered.append(effect)
        
        # Add high latency effects last
        for effect in self.effects:
            if effect['name'] in high_latency_effects:
                reordered.append(effect)
        
        # Add any other effects
        for effect in self.effects:
            if effect['name'] not in low_latency_effects and effect['name'] not in high_latency_effects:
                reordered.append(effect)
        
        self.effects = reordered
        logger.info("Optimized DSP chain for realtime processing")
    
    def estimate_latency(self) -> float:
        """Estimate processing latency in milliseconds"""
        latency_ms = 0.0
        
        for effect in self.effects:
            if not effect['enabled']:
                continue
            
            # Estimate latency for each effect
            if effect['name'] == 'pitch_correction':
                latency_ms += 10.0  # FFT-based pitch shifting
            elif effect['name'] == 'reverb':
                latency_ms += 20.0  # Convolution reverb
            elif effect['name'] == 'compressor':
                latency_ms += 2.0   # Look-ahead compression
            elif effect['name'] == 'equalizer':
                latency_ms += 1.0   # Biquad filters
            elif effect['name'] == 'noise_reduction':
                latency_ms += 5.0   # Spectral processing
        
        return latency_ms
