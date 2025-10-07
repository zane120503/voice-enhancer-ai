"""
DSP (Digital Signal Processing) modules for voice enhancement
"""

from .pitch_correction import PitchCorrector
from .equalizer import Equalizer
from .reverb import ReverbProcessor
from .compressor import Compressor
from .noise_reduction import NoiseReducer
from .chain import DSPChain

__all__ = [
    'PitchCorrector',
    'Equalizer', 
    'ReverbProcessor',
    'Compressor',
    'NoiseReducer',
    'DSPChain'
]
