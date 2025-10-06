"""
Realtime voice processing example
"""

import os
import sys
import time
import threading
import logging

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from voice_enhancer.realtime.live_processor import LiveProcessor
from voice_enhancer.utils.config import Config

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def realtime_processing_demo():
    """Demonstrate realtime voice processing"""
    print("=== Realtime Voice Processing Demo ===")
    
    # Initialize live processor
    live_processor = LiveProcessor(
        sample_rate=44100,
        chunk_size=1024,
        channels=1
    )
    
    try:
        # Get available devices
        print("Available audio devices:")
        devices = live_processor.get_available_devices()
        
        print("Input devices:")
        for i, device in enumerate(devices['input']):
            print(f"  {i}: {device['name']}")
        
        print("Output devices:")
        for i, device in enumerate(devices['output']):
            print(f"  {i}: {device['name']}")
        
        # Configure enhancement settings
        live_processor.set_enhancement_settings({
            'preserve_character': True,
            'auto_mode': True
        })
        
        print("\nStarting live processing...")
        print("Speak into your microphone to hear enhanced voice")
        print("Press Ctrl+C to stop")
        
        # Start processing
        live_processor.start_processing()
        
        # Monitor performance
        def monitor_performance():
            while live_processor.is_running:
                try:
                    stats = live_processor.get_latency_stats()
                    print(f"Latency - Avg: {stats['avg_latency']:.3f}s, Max: {stats['max_latency']:.3f}s")
                    time.sleep(2)
                except:
                    break
        
        # Start monitoring thread
        monitor_thread = threading.Thread(target=monitor_performance, daemon=True)
        monitor_thread.start()
        
        # Keep running until interrupted
        try:
            while live_processor.is_running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            print("\nStopping live processing...")
            live_processor.stop_processing()
        
    except Exception as e:
        logger.error(f"Error in realtime processing: {e}")
        print(f"Error: {e}")
    
    finally:
        if live_processor:
            live_processor.stop_processing()

def low_latency_demo():
    """Demonstrate low latency configuration"""
    print("\n=== Low Latency Configuration Demo ===")
    
    # Configure for minimal latency
    live_processor = LiveProcessor(
        sample_rate=44100,
        chunk_size=512,  # Smaller chunk for lower latency
        channels=1
    )
    
    # Set aggressive enhancement settings for speed
    live_processor.set_enhancement_settings({
        'preserve_character': False,  # Disable for speed
        'auto_mode': True,
        'manual_settings': {
            'pitch_shift': 0.0,  # No pitch processing
            'eq': {'low': 0.0, 'mid': 0.0, 'high': 0.0},  # No EQ
            'compression': {'threshold': 0.7, 'ratio': 2.0},  # Light compression
            'reverb': {'room_size': 0.1, 'damping': 0.8}  # Minimal reverb
        }
    })
    
    try:
        print("Starting low latency processing...")
        live_processor.start_processing()
        
        # Monitor latency
        start_time = time.time()
        while time.time() - start_time < 10:  # Run for 10 seconds
            stats = live_processor.get_latency_stats()
            if stats['avg_latency'] > 0:
                print(f"Current latency: {stats['avg_latency']:.3f}s")
            time.sleep(0.5)
        
        live_processor.stop_processing()
        print("Low latency demo completed")
        
    except Exception as e:
        logger.error(f"Error in low latency demo: {e}")
        print(f"Error: {e}")

def enhancement_comparison():
    """Compare different enhancement settings"""
    print("\n=== Enhancement Comparison Demo ===")
    
    live_processor = LiveProcessor()
    
    enhancement_presets = [
        {
            'name': 'Natural',
            'settings': {
                'preserve_character': True,
                'auto_mode': True
            }
        },
        {
            'name': 'Vocal Enhancement',
            'settings': {
                'preserve_character': False,
                'auto_mode': False,
                'manual_settings': {
                    'pitch_shift': 0.2,
                    'eq': {'low': 1.0, 'mid': 2.0, 'high': 3.0},
                    'compression': {'threshold': 0.5, 'ratio': 4.0},
                    'reverb': {'room_size': 0.3, 'damping': 0.5}
                }
            }
        },
        {
            'name': 'Minimal Processing',
            'settings': {
                'preserve_character': True,
                'auto_mode': False,
                'manual_settings': {
                    'pitch_shift': 0.0,
                    'eq': {'low': 0.0, 'mid': 0.0, 'high': 0.0},
                    'compression': {'threshold': 0.8, 'ratio': 1.5},
                    'reverb': {'room_size': 0.1, 'damping': 0.9}
                }
            }
        }
    ]
    
    try:
        for preset in enhancement_presets:
            print(f"\nTesting preset: {preset['name']}")
            print("Speak for 5 seconds to test this preset...")
            
            # Apply preset
            live_processor.set_enhancement_settings(preset['settings'])
            live_processor.start_processing()
            
            # Run for 5 seconds
            time.sleep(5)
            
            live_processor.stop_processing()
            print(f"Completed testing {preset['name']}")
            
            # Brief pause between presets
            time.sleep(1)
        
        print("\nEnhancement comparison completed!")
        
    except Exception as e:
        logger.error(f"Error in enhancement comparison: {e}")
        print(f"Error: {e}")

def main():
    """Run realtime examples"""
    print("Voice Enhancer AI - Realtime Processing Examples")
    print("=" * 60)
    
    try:
        # Run examples
        realtime_processing_demo()
        low_latency_demo()
        enhancement_comparison()
        
    except KeyboardInterrupt:
        print("\nExamples interrupted by user")
    
    print("\n" + "=" * 60)
    print("Realtime examples completed!")

if __name__ == "__main__":
    main()
