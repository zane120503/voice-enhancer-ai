"""
AI Voice Analyzer - Phân tích và đánh giá giọng hát
"""

import numpy as np
import librosa
from typing import Dict, Tuple, List
import logging
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import joblib
import os

logger = logging.getLogger(__name__)

class VoiceAnalyzer:
    """AI class for analyzing voice characteristics"""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path
        self.scaler = StandardScaler()
        self.voice_model = None
        self.feature_names = [
            'pitch_mean', 'pitch_std', 'pitch_range',
            'spectral_centroid_mean', 'spectral_centroid_std',
            'spectral_rolloff_mean', 'spectral_rolloff_std',
            'zero_crossing_rate_mean', 'zero_crossing_rate_std',
            'mfcc_1_mean', 'mfcc_1_std', 'mfcc_2_mean', 'mfcc_2_std',
            'spectral_bandwidth_mean', 'spectral_bandwidth_std'
        ]
    
    def extract_features(self, audio: np.ndarray, sr: int = 44100) -> np.ndarray:
        """Extract comprehensive voice features"""
        try:
            features = []
            
            # Pitch features
            pitches, magnitudes = librosa.piptrack(y=audio, sr=sr)
            pitch_values = []
            for t in range(pitches.shape[1]):
                index = magnitudes[:, t].argmax()
                pitch = pitches[index, t]
                if pitch > 0:
                    pitch_values.append(pitch)
            
            if pitch_values:
                pitch_values = np.array(pitch_values)
                features.extend([
                    np.mean(pitch_values),
                    np.std(pitch_values),
                    np.max(pitch_values) - np.min(pitch_values)
                ])
            else:
                features.extend([0, 0, 0])
            
            # Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=sr)[0]
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)[0]
            zcr = librosa.feature.zero_crossing_rate(audio)[0]
            spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio, sr=sr)[0]
            
            features.extend([
                np.mean(spectral_centroids), np.std(spectral_centroids),
                np.mean(spectral_rolloff), np.std(spectral_rolloff),
                np.mean(zcr), np.std(zcr),
                np.mean(spectral_bandwidth), np.std(spectral_bandwidth)
            ])
            
            # MFCC features
            mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
            features.extend([
                np.mean(mfccs[0]), np.std(mfccs[0]),
                np.mean(mfccs[1]), np.std(mfccs[1])
            ])
            
            return np.array(features)
            
        except Exception as e:
            logger.error(f"Error extracting features: {e}")
            return np.zeros(len(self.feature_names))
    
    def analyze_voice_characteristics(self, audio: np.ndarray, sr: int = 44100) -> Dict[str, any]:
        """Analyze voice characteristics and return enhancement suggestions"""
        try:
            features = self.extract_features(audio, sr)
            
            # Voice type classification (simplified)
            pitch_mean = features[0] if len(features) > 0 else 0
            spectral_centroid = features[3] if len(features) > 3 else 0
            
            # Determine voice characteristics
            voice_type = "unknown"
            if pitch_mean > 200:  # High pitch
                voice_type = "soprano" if spectral_centroid > 2000 else "tenor"
            elif pitch_mean > 100:  # Medium pitch
                voice_type = "alto" if spectral_centroid > 1500 else "baritone"
            else:  # Low pitch
                voice_type = "bass"
            
            # Generate enhancement suggestions
            suggestions = self._generate_enhancement_suggestions(features, voice_type)
            
            return {
                'voice_type': voice_type,
                'pitch_range': (pitch_mean - features[1], pitch_mean + features[1]),
                'spectral_characteristics': {
                    'brightness': spectral_centroid,
                    'clarity': features[6],  # spectral rolloff std
                    'stability': 1.0 - features[8]  # inverse of zcr std
                },
                'enhancement_suggestions': suggestions,
                'features': features
            }
            
        except Exception as e:
            logger.error(f"Error analyzing voice: {e}")
            return {'error': str(e)}
    
    def _generate_enhancement_suggestions(self, features: np.ndarray, voice_type: str) -> Dict[str, any]:
        """Generate AI-powered enhancement suggestions"""
        suggestions = {
            'pitch_correction': 0.0,
            'eq_settings': {'low': 0.0, 'mid': 0.0, 'high': 0.0},
            'reverb_settings': {'room_size': 0.2, 'damping': 0.5},
            'compression_settings': {'threshold': 0.5, 'ratio': 3.0},
            'autotune_strength': 0.0
        }
        
        try:
            # AI logic for enhancement suggestions
            pitch_std = features[1] if len(features) > 1 else 0
            spectral_centroid = features[3] if len(features) > 3 else 0
            zcr_std = features[8] if len(features) > 8 else 0
            
            # Pitch correction based on stability
            if pitch_std > 50:  # Unstable pitch
                suggestions['pitch_correction'] = min(0.3, pitch_std / 200)
                suggestions['autotune_strength'] = min(0.2, pitch_std / 300)
            
            # EQ based on spectral characteristics
            if spectral_centroid < 1000:  # Dark voice
                suggestions['eq_settings']['high'] = 2.0
                suggestions['eq_settings']['mid'] = 1.0
            elif spectral_centroid > 3000:  # Bright voice
                suggestions['eq_settings']['low'] = 1.0
                suggestions['eq_settings']['mid'] = -1.0
            
            # Compression based on dynamic range
            if zcr_std > 0.1:  # High dynamic range
                suggestions['compression_settings']['ratio'] = 4.0
                suggestions['compression_settings']['threshold'] = 0.4
            
            # Reverb based on voice type
            if voice_type in ['soprano', 'tenor']:
                suggestions['reverb_settings']['room_size'] = 0.3
            elif voice_type in ['alto', 'baritone']:
                suggestions['reverb_settings']['room_size'] = 0.25
            else:  # bass
                suggestions['reverb_settings']['room_size'] = 0.2
            
        except Exception as e:
            logger.error(f"Error generating suggestions: {e}")
        
        return suggestions
    
    def save_model(self, file_path: str):
        """Save trained model"""
        try:
            model_data = {
                'scaler': self.scaler,
                'voice_model': self.voice_model,
                'feature_names': self.feature_names
            }
            joblib.dump(model_data, file_path)
        except Exception as e:
            logger.error(f"Error saving model: {e}")
    
    def load_model(self, file_path: str):
        """Load trained model"""
        try:
            if os.path.exists(file_path):
                model_data = joblib.load(file_path)
                self.scaler = model_data['scaler']
                self.voice_model = model_data['voice_model']
                self.feature_names = model_data['feature_names']
        except Exception as e:
            logger.error(f"Error loading model: {e}")
