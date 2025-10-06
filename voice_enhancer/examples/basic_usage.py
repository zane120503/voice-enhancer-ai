"""
Basic usage example for voice enhancement
"""

import os
import sys
import logging

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from voice_enhancer.core.audio_processor import AudioProcessor
from voice_enhancer.ai.auto_enhancer import AutoEnhancer
from voice_enhancer.utils.config import Config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def basic_file_processing():
    """Example of basic file processing"""
    print("=== Basic File Processing Example ===")
    
    # Initialize components
    config = Config()
    audio_processor = AudioProcessor()
    auto_enhancer = AutoEnhancer()
    
    # Example audio file path (replace with your file)
    input_file = "input_audio.wav"
    output_file = "enhanced_audio.wav"
    
    try:
        # Check if input file exists
        if not os.path.exists(input_file):
            print(f"Please place an audio file named '{input_file}' in the current directory")
            return
        
        print(f"Processing: {input_file}")
        
        # Load audio
        audio, sr = audio_processor.load_audio(input_file)
        print(f"Loaded audio: {len(audio)} samples at {sr} Hz")
        
        # Auto enhance
        print("Applying AI enhancement...")
        enhanced_audio, enhancement_info = auto_enhancer.auto_enhance(
            audio, 
            preserve_character=True
        )
        
        # Print enhancement details
        if 'error' not in enhancement_info:
            print("Enhancement applied:")
            for key, value in enhancement_info['applied_enhancements'].items():
                print(f"  {key}: {value}")
        else:
            print(f"Enhancement error: {enhancement_info['error']}")
        
        # Save enhanced audio
        audio_processor.save_audio(enhanced_audio, output_file, sr)
        print(f"Enhanced audio saved to: {output_file}")
        
    except Exception as e:
        logger.error(f"Error in basic processing: {e}")
        print(f"Error: {e}")

def batch_processing_example():
    """Example of batch processing multiple files"""
    print("\n=== Batch Processing Example ===")
    
    auto_enhancer = AutoEnhancer()
    
    # List of audio files to process
    audio_files = [
        "song1.wav",
        "song2.wav", 
        "speech1.wav"
    ]
    
    # Filter existing files
    existing_files = [f for f in audio_files if os.path.exists(f)]
    
    if not existing_files:
        print("No audio files found for batch processing")
        return
    
    print(f"Processing {len(existing_files)} files...")
    
    # Batch enhance
    results = auto_enhancer.batch_enhance(existing_files, "enhanced_output")
    
    # Print results
    for file_path, result in results.items():
        if 'error' in result:
            print(f"Error processing {file_path}: {result['error']}")
        else:
            print(f"Successfully processed {file_path} -> {result['output_path']}")

def voice_analysis_example():
    """Example of voice analysis"""
    print("\n=== Voice Analysis Example ===")
    
    from voice_enhancer.ai.voice_analyzer import VoiceAnalyzer
    
    analyzer = VoiceAnalyzer()
    audio_processor = AudioProcessor()
    
    input_file = "voice_sample.wav"
    
    if not os.path.exists(input_file):
        print(f"Please place a voice sample named '{input_file}' in the current directory")
        return
    
    try:
        # Load audio
        audio, sr = audio_processor.load_audio(input_file)
        
        # Analyze voice
        analysis = analyzer.analyze_voice_characteristics(audio, sr)
        
        if 'error' not in analysis:
            print("Voice Analysis Results:")
            print(f"  Voice Type: {analysis['voice_type']}")
            print(f"  Pitch Range: {analysis['pitch_range']}")
            print(f"  Spectral Characteristics:")
            for key, value in analysis['spectral_characteristics'].items():
                print(f"    {key}: {value:.2f}")
            
            print("  Enhancement Suggestions:")
            suggestions = analysis['enhancement_suggestions']
            for key, value in suggestions.items():
                print(f"    {key}: {value}")
        else:
            print(f"Analysis error: {analysis['error']}")
            
    except Exception as e:
        logger.error(f"Error in voice analysis: {e}")
        print(f"Error: {e}")

def manual_enhancement_example():
    """Example of manual enhancement with specific settings"""
    print("\n=== Manual Enhancement Example ===")
    
    audio_processor = AudioProcessor()
    
    input_file = "raw_voice.wav"
    output_file = "manually_enhanced.wav"
    
    if not os.path.exists(input_file):
        print(f"Please place an audio file named '{input_file}' in the current directory")
        return
    
    try:
        # Load audio
        audio, sr = audio_processor.load_audio(input_file)
        
        # Apply manual enhancements
        print("Applying manual enhancements...")
        
        # 1. Pitch correction (slight pitch up)
        enhanced = audio_processor.pitch_shift(audio, 0.5)
        
        # 2. EQ adjustment
        eq_params = {'low': 1.0, 'mid': 0.0, 'high': 2.0}
        enhanced = audio_processor.apply_eq(enhanced, eq_params)
        
        # 3. Compression
        enhanced = audio_processor.apply_compression(
            enhanced, 
            threshold=0.4, 
            ratio=3.0, 
            attack=0.01, 
            release=0.1
        )
        
        # 4. Light reverb
        enhanced = audio_processor.apply_reverb(enhanced, room_size=0.2, damping=0.6)
        
        # 5. Normalize
        enhanced = audio_processor.normalize_audio(enhanced, target_db=-3.0)
        
        # Save result
        audio_processor.save_audio(enhanced, output_file, sr)
        print(f"Manually enhanced audio saved to: {output_file}")
        
    except Exception as e:
        logger.error(f"Error in manual enhancement: {e}")
        print(f"Error: {e}")

def main():
    """Run all examples"""
    print("Voice Enhancer AI - Usage Examples")
    print("=" * 50)
    
    # Run examples
    basic_file_processing()
    batch_processing_example()
    voice_analysis_example()
    manual_enhancement_example()
    
    print("\n" + "=" * 50)
    print("Examples completed!")

if __name__ == "__main__":
    main()
