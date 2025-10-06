"""
Voice Enhancer AI - Main entry point
"""

import sys
import os
import logging
from pathlib import Path

# Add current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main entry point for Voice Enhancer AI"""
    try:
        print("Voice Enhancer AI - Starting...")
        print("=" * 50)
        
        # Check if GUI is available
        try:
            import tkinter as tk
            gui_available = True
        except ImportError:
            gui_available = False
            print("GUI not available (tkinter not found)")
        
        if gui_available and len(sys.argv) == 1:
            # Start GUI by default
            print("Starting GUI interface...")
            from voice_enhancer.gui.main_window import main as gui_main
            gui_main()
        else:
            # Command line interface
            print("Available options:")
            print("1. GUI Interface: python main.py gui")
            print("2. Basic Example: python main.py example")
            print("3. Realtime Example: python main.py realtime")
            print("4. Help: python main.py help")
            
            if len(sys.argv) > 1:
                command = sys.argv[1].lower()
                
                if command == "gui":
                    if gui_available:
                        from voice_enhancer.gui.main_window import main as gui_main
                        gui_main()
                    else:
                        print("GUI not available")
                        
                elif command == "example":
                    from voice_enhancer.examples.basic_usage import main as example_main
                    example_main()
                    
                elif command == "realtime":
                    from voice_enhancer.examples.realtime_example import main as realtime_main
                    realtime_main()
                    
                elif command == "help":
                    print_help()
                    
                else:
                    print(f"Unknown command: {command}")
                    print_help()
            else:
                print_help()
                
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        logger.error(f"Error in main: {e}")
        print(f"Error: {e}")

def print_help():
    """Print help information"""
    print("\nVoice Enhancer AI - Help")
    print("=" * 30)
    print("Usage: python main.py [command]")
    print("\nCommands:")
    print("  gui       - Start GUI interface")
    print("  example   - Run basic usage example")
    print("  realtime  - Run realtime processing example")
    print("  help      - Show this help")
    print("\nExamples:")
    print("  python main.py gui")
    print("  python main.py example")
    print("  python main.py realtime")
    print("\nFor more information, see README.md")

if __name__ == "__main__":
    main()
