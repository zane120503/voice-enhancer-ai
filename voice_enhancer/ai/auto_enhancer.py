"""
AI Auto Enhancer - Tự động tinh chỉnh giọng hát dựa trên AI
"""

import numpy as np
from typing import Dict, Tuple, Optional
import logging
from .voice_analyzer import VoiceAnalyzer
from ..core.audio_processor import AudioProcessor

logger = logging.getLogger(__name__)

class AutoEnhancer:
    """AI-powered automatic voice enhancement"""
    
    def __init__(self, sample_rate: int = 44100):
        self.sample_rate = sample_rate
        self.audio_processor = AudioProcessor(sample_rate)
        self.voice_analyzer = VoiceAnalyzer()
        self.enhancement_history = []
        
    def auto_enhance(self, audio: np.ndarray, preserve_character: bool = True) -> Tuple[np.ndarray, Dict]:
        """
        Tự động cải thiện giọng hát dựa trên AI analysis
        Args:
            audio: Input audio signal
            preserve_character: Có giữ nguyên đặc trưng giọng hay không
        Returns:
            enhanced_audio: Audio đã được cải thiện
            enhancement_info: Thông tin về các thay đổi đã áp dụng
        """
        try:
            # Phân tích giọng hát
            analysis = self.voice_analyzer.analyze_voice_characteristics(audio, self.sample_rate)
            
            if 'error' in analysis:
                logger.error(f"Voice analysis failed: {analysis['error']}")
                return audio, {'error': analysis['error']}
            
            # Lấy gợi ý cải thiện từ AI
            suggestions = analysis['enhancement_suggestions']
            
            # Áp dụng các cải thiện với mức độ phù hợp
            enhanced_audio = np.copy(audio)
            enhancement_info = {
                'original_analysis': analysis,
                'applied_enhancements': {},
                'preserve_character': preserve_character
            }
            
            # 1. Pitch correction (nếu cần)
            if suggestions['pitch_correction'] > 0.05:
                pitch_shift = self._calculate_optimal_pitch_shift(analysis, suggestions)
                if abs(pitch_shift) > 0.1:
                    enhanced_audio = self.audio_processor.pitch_shift(enhanced_audio, pitch_shift)
                    enhancement_info['applied_enhancements']['pitch_shift'] = pitch_shift
            
            # 2. EQ adjustment
            if any(abs(v) > 0.5 for v in suggestions['eq_settings'].values()):
                eq_params = self._adjust_eq_for_character(suggestions['eq_settings'], preserve_character)
                enhanced_audio = self.audio_processor.apply_eq(enhanced_audio, eq_params)
                enhancement_info['applied_enhancements']['eq'] = eq_params
            
            # 3. Compression
            if suggestions['compression_settings']['ratio'] > 2.0:
                comp_params = self._adjust_compression_for_character(suggestions['compression_settings'], preserve_character)
                enhanced_audio = self.audio_processor.apply_compression(enhanced_audio, **comp_params)
                enhancement_info['applied_enhancements']['compression'] = comp_params
            
            # 4. Reverb (nhẹ nhàng)
            if suggestions['reverb_settings']['room_size'] > 0.1:
                reverb_params = self._adjust_reverb_for_character(suggestions['reverb_settings'], preserve_character)
                enhanced_audio = self.audio_processor.apply_reverb(enhanced_audio, **reverb_params)
                enhancement_info['applied_enhancements']['reverb'] = reverb_params
            
            # 5. Normalize final output
            enhanced_audio = self.audio_processor.normalize_audio(enhanced_audio)
            
            # Lưu lịch sử cải thiện
            self.enhancement_history.append(enhancement_info)
            
            return enhanced_audio, enhancement_info
            
        except Exception as e:
            logger.error(f"Error in auto enhancement: {e}")
            return audio, {'error': str(e)}
    
    def _calculate_optimal_pitch_shift(self, analysis: Dict, suggestions: Dict) -> float:
        """Tính toán pitch shift tối ưu"""
        try:
            voice_type = analysis.get('voice_type', 'unknown')
            pitch_range = analysis.get('pitch_range', (0, 0))
            current_pitch = (pitch_range[0] + pitch_range[1]) / 2
            
            # Điều chỉnh pitch dựa trên loại giọng
            target_pitches = {
                'soprano': 400,
                'alto': 300,
                'tenor': 250,
                'baritone': 150,
                'bass': 100
            }
            
            target_pitch = target_pitches.get(voice_type, current_pitch)
            pitch_shift = (target_pitch - current_pitch) / 100  # Convert to semitones
            
            # Giới hạn mức độ điều chỉnh
            return np.clip(pitch_shift, -2.0, 2.0)
            
        except Exception as e:
            logger.error(f"Error calculating pitch shift: {e}")
            return 0.0
    
    def _adjust_eq_for_character(self, eq_settings: Dict, preserve_character: bool) -> Dict:
        """Điều chỉnh EQ để giữ đặc trưng giọng"""
        adjusted = eq_settings.copy()
        
        if preserve_character:
            # Giảm cường độ điều chỉnh
            for key in adjusted:
                adjusted[key] *= 0.5
        
        return adjusted
    
    def _adjust_compression_for_character(self, comp_settings: Dict, preserve_character: bool) -> Dict:
        """Điều chỉnh compression để giữ đặc trưng giọng"""
        adjusted = comp_settings.copy()
        
        if preserve_character:
            # Giảm ratio và tăng threshold
            adjusted['ratio'] = min(adjusted['ratio'], 3.0)
            adjusted['threshold'] = max(adjusted['threshold'], 0.6)
        
        return adjusted
    
    def _adjust_reverb_for_character(self, reverb_settings: Dict, preserve_character: bool) -> Dict:
        """Điều chỉnh reverb để giữ đặc trưng giọng"""
        adjusted = reverb_settings.copy()
        
        if preserve_character:
            # Giảm room size
            adjusted['room_size'] *= 0.7
        
        return adjusted
    
    def batch_enhance(self, audio_files: list, output_dir: str = "enhanced_output") -> Dict:
        """Xử lý hàng loạt file audio"""
        import os
        
        results = {}
        os.makedirs(output_dir, exist_ok=True)
        
        for i, file_path in enumerate(audio_files):
            try:
                # Load audio
                audio, sr = self.audio_processor.load_audio(file_path)
                
                # Enhance
                enhanced_audio, info = self.auto_enhance(audio)
                
                # Save
                output_path = os.path.join(output_dir, f"enhanced_{i+1}.wav")
                self.audio_processor.save_audio(enhanced_audio, output_path, sr)
                
                results[file_path] = {
                    'output_path': output_path,
                    'enhancement_info': info
                }
                
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                results[file_path] = {'error': str(e)}
        
        return results
    
    def get_enhancement_summary(self) -> Dict:
        """Lấy tóm tắt về các cải thiện đã thực hiện"""
        if not self.enhancement_history:
            return {'message': 'No enhancements performed yet'}
        
        total_enhancements = len(self.enhancement_history)
        successful_enhancements = sum(1 for h in self.enhancement_history if 'error' not in h)
        
        return {
            'total_processed': total_enhancements,
            'successful': successful_enhancements,
            'failed': total_enhancements - successful_enhancements,
            'success_rate': successful_enhancements / total_enhancements if total_enhancements > 0 else 0
        }
