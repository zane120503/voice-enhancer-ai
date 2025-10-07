"""
Voice Enhancer AI - Main entry point (Updated Structure)
"""

import sys
import os
import logging
from pathlib import Path

# Add current directory to Python path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

# Import new structure modules
from config.settings import ensure_directories, AUDIO_CONFIG
from interface.cli import CLIInterface
from interface.gui import GUIInterface

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """Main entry point for Voice Enhancer AI"""
    try:
        print("Voice Enhancer AI - New Structure")
        print("=" * 50)
        
        # Ensure directories exist
        ensure_directories()
        print("✅ Directories initialized")
        
        # Check if GUI is available
        try:
            import tkinter as tk
            gui_available = True
        except ImportError:
            gui_available = False
            print("⚠️ GUI not available (tkinter not found)")
        
        if len(sys.argv) == 1:
            # Show menu
            show_menu(gui_available)
        else:
            # Handle command line arguments
            handle_commands(sys.argv[1:], gui_available)
                
    except KeyboardInterrupt:
        print("\nExiting...")
    except Exception as e:
        logger.error(f"Error in main: {e}")
        print(f"Error: {e}")

def show_menu(gui_available: bool):
    """Show main menu"""
    print("\nAvailable options:")
    print("1. CLI Interface (Recommended)")
    print("2. GUI Interface (if available)")
    print("3. DSP Chain Demo")
    print("4. Help")
    print("5. Exit")
    
    choice = input("\nEnter your choice (1-5): ").strip()
    
    if choice == "1":
        start_cli()
    elif choice == "2" and gui_available:
        start_gui()
    elif choice == "2" and not gui_available:
        print("GUI not available, starting CLI instead...")
        start_cli()
    elif choice == "3":
        demo_dsp_chain()
    elif choice == "4":
        show_help()
    elif choice == "5":
        print("Goodbye!")
    else:
        print("Invalid choice")

def handle_commands(args: list, gui_available: bool):
    """Handle command line arguments"""
    command = args[0].lower()
    
    if command == "cli":
        start_cli()
    elif command == "gui":
        if gui_available:
            start_gui()
        else:
            print("GUI not available, starting CLI instead...")
            start_cli()
    elif command == "demo":
        demo_dsp_chain()
    elif command == "help":
        show_help()
    else:
        print(f"Unknown command: {command}")
        show_help()

def start_cli():
    """Start CLI interface"""
    try:
        print("Starting CLI interface...")
        cli = CLIInterface()
        cli.run()
    except Exception as e:
        logger.error(f"Error starting CLI: {e}")
        print(f"CLI Error: {e}")

def start_gui():
    """Start GUI interface"""
    try:
        print("Starting GUI interface...")
        gui = GUIInterface()
        gui.run()
    except Exception as e:
        logger.error(f"Error starting GUI: {e}")
        print(f"GUI Error: {e}")

def demo_dsp_chain():
    """Demonstrate DSP chain functionality"""
    try:
        print("\n=== DSP Chain Demo ===")
        
        from dsp.chain import DSPChain
        
        # Create DSP chain
        chain = DSPChain(sample_rate=AUDIO_CONFIG['sample_rate'])
        
        # Add effects
        chain.add_effect('equalizer', None, True, {
            'eq_settings': {'low': 1.0, 'mid': 0.0, 'high': 2.0}
        })
        chain.add_effect('compressor', None, True, {
            'threshold': 0.5, 'ratio': 3.0
        })
        chain.add_effect('reverb', None, True, {
            'room_size': 0.3, 'damping': 0.5
        })
        
        print("✅ DSP Chain created with effects:")
        for effect in chain.effects:
            print(f"  - {effect['name']} (enabled: {effect['enabled']})")
        
        print(f"\nEstimated latency: {chain.estimate_latency():.1f} ms")
        
        # Optimize for realtime
        chain.optimize_for_realtime()
        print("✅ Chain optimized for realtime processing")
        
    except Exception as e:
        logger.error(f"Error in DSP demo: {e}")
        print(f"Demo Error: {e}")

def show_help():
    """Show help information"""
    print("\nVoice Enhancer AI - Help")
    print("=" * 30)
    print("Usage: python main.py [command]")
    print("\nCommands:")
    print("  cli       - Start CLI interface")
    print("  gui       - Start GUI interface (if available)")
    print("  demo      - Run DSP chain demo")
    print("  help      - Show this help")
    print("\nExamples:")
    print("  python main.py cli")
    print("  python main.py demo")
    print("\nFor more information, see README.md")

if __name__ == "__main__":
    main()
