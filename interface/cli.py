"""
CLI Interface for Voice Enhancer AI
"""

import os
import sys
import logging
from pathlib import Path
from typing import Optional

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import AUDIO_CONFIG, FILE_PATHS
from dsp.chain import DSPChain
from utils.file_utils import load_audio, save_audio, save_audio_mp3, compare_audio_info

logger = logging.getLogger(__name__)

class CLIInterface:
    """Command Line Interface for Voice Enhancer AI"""
    
    def __init__(self):
        self.dsp_chain = DSPChain(sample_rate=AUDIO_CONFIG['sample_rate'])
        self.current_file = None
        self.enhanced_audio = None
        
    def run(self):
        """Run CLI interface"""
        print("Voice Enhancer AI - CLI Interface")
        print("=" * 40)
        
        while True:
            try:
                self.show_menu()
                choice = input("\nEnter your choice: ").strip()
                
                if choice == "1":
                    self.load_file()
                elif choice == "2":
                    self.process_audio()
                elif choice == "3":
                    self.save_audio()
                elif choice == "4":
                    self.configure_effects()
                elif choice == "5":
                    self.show_chain_info()
                elif choice == "6":
                    self.demo_presets()
                elif choice == "7":
                    self.show_help()
                elif choice == "8":
                    self.compare_audio()
                elif choice == "9":
                    print("Goodbye!")
                    break
                else:
                    print("Invalid choice. Please try again.")
                
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                logger.error(f"Error in CLI: {e}")
                print(f"Error: {e}")
    
    def show_menu(self):
        """Show main menu"""
        print("\n" + "=" * 40)
        print("Voice Enhancer AI - CLI Menu")
        print("=" * 40)
        print("1. Load Audio File")
        print("2. Process Audio")
        print("3. Save Enhanced Audio")
        print("4. Configure Effects")
        print("5. Show Chain Info")
        print("6. Demo Presets")
        print("7. Help")
        print("8. Compare Original vs Processed Audio")
        print("9. Exit")
        
        if self.current_file:
            print(f"\nCurrent file: {os.path.basename(self.current_file)}")
        if self.enhanced_audio is not None:
            print("✅ Audio processed and ready to save")
    
    def load_file(self):
        """Load audio file"""
        print("\n--- Load Audio File ---")
        
        # Get file path
        file_path = input("Enter audio file path: ").strip()
        
        if not file_path:
            print("No file path provided")
            return
        
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return
        
        try:
            # Load audio fsdfsdfdf
            audio, sr = load_audio(file_path, AUDIO_CONFIG['sample_rate'])
            
            if audio is None:
                print("Failed to load audio file")
                return
            
            self.current_file = file_path
            self.enhanced_audio = None
            
            print(f"✅ Loaded: {os.path.basename(file_path)}")
            print(f"   Duration: {len(audio)/sr:.2f} seconds")
            print(f"   Sample rate: {sr} Hz")
            print(f"   Channels: {1 if len(audio.shape) == 1 else audio.shape[1]}")
            
        except Exception as e:
            logger.error(f"Error loading file: {e}")
            print(f"Error loading file: {e}")
    
    def process_audio(self):
        """Process audio with DSP chain"""
        print("\n--- Process Audio ---")
        
        if self.current_file is None:
            print("No file loaded. Please load a file first.")
            return
        
        try:
            # Load audio again for processing
            audio, sr = load_audio(self.current_file, AUDIO_CONFIG['sample_rate'])
            
            if audio is None:
                print("Failed to load audio for processing")
                return
            
            print("Processing audio...")
            
            # Process with DSP chain
            enhanced_audio = self.dsp_chain.process(audio, preserve_character=True)
            
            self.enhanced_audio = enhanced_audio
            
            print("✅ Audio processed successfully!")
            print(f"   Original length: {len(audio)} samples")
            print(f"   Enhanced length: {len(enhanced_audio)} samples")
            
        except Exception as e:
            logger.error(f"Error processing audio: {e}")
            print(f"Error processing audio: {e}")
    
    def save_audio(self):
        """Save enhanced audio"""
        print("\n--- Save Enhanced Audio ---")
        
        if self.enhanced_audio is None:
            print("No processed audio to save. Please process audio first.")
            return
        
        # Get output path
        output_path = input("Enter output file path (or press Enter for default): ").strip()
        
        if not output_path:
            # Generate default output path
            base_name = os.path.splitext(os.path.basename(self.current_file))[0]
            output_path = os.path.join(FILE_PATHS['processed_audio'], f"{base_name}_enhanced.wav")
        
        try:
            # Save audio
            ext = os.path.splitext(output_path)[1].lower()
            if ext == '.mp3':
                save_audio_mp3(self.enhanced_audio, output_path, AUDIO_CONFIG['sample_rate'])
            else:
                save_audio(self.enhanced_audio, output_path, AUDIO_CONFIG['sample_rate'])
            print(f"✅ Enhanced audio saved to: {output_path}")
        except Exception as e:
            logger.error(f"Error saving audio: {e}")
            print(f"Error saving audio: {e}")
    
    def configure_effects(self):
        """Configure DSP effects"""
        print("\n--- Configure Effects ---")
        
        # Show current effects
        print("Current effects:")
        for i, effect in enumerate(self.dsp_chain.effects):
            status = "enabled" if effect['enabled'] else "disabled"
            print(f"  {i+1}. {effect['name']} ({status})")
        
        print("\nOptions:")
        print("1. Add effect")
        print("2. Remove effect")
        print("3. Enable/disable effect")
        print("4. Configure effect parameters")
        print("5. Load preset")
        print("6. Back to main menu")
        
        choice = input("Enter your choice: ").strip()
        
        if choice == "1":
            self.add_effect()
        elif choice == "2":
            self.remove_effect()
        elif choice == "3":
            self.toggle_effect()
        elif choice == "4":
            self.configure_effect()
        elif choice == "5":
            self.load_preset()
        elif choice == "6":
            return
        else:
            print("Invalid choice")
    
    def add_effect(self):
        """Add new effect"""
        print("\nAvailable effects:")
        print("1. Pitch Correction")
        print("2. Equalizer")
        print("3. Reverb")
        print("4. Compressor")
        print("5. Noise Reduction")
        
        choice = input("Select effect (1-5): ").strip()
        
        effect_map = {
            "1": ("pitch_correction", "Pitch Correction"),
            "2": ("equalizer", "Equalizer"),
            "3": ("reverb", "Reverb"),
            "4": ("compressor", "Compressor"),
            "5": ("noise_reduction", "Noise Reduction")
        }
        
        if choice in effect_map:
            effect_name, display_name = effect_map[choice]
            
            # Get parameters
            params = self.get_effect_parameters(effect_name)
            
            # Add effect
            self.dsp_chain.add_effect(effect_name, None, True, params)
            print(f"✅ Added {display_name}")
        else:
            print("Invalid choice")
    
    def get_effect_parameters(self, effect_name: str) -> dict:
        """Get parameters for effect"""
        params = {}
        
        if effect_name == "pitch_correction":
            try:
                correction_strength = float(input("Correction strength (0.0-1.0): ") or "0.5")
                params['correction_strength'] = correction_strength
            except ValueError:
                params['correction_strength'] = 0.5
                
        elif effect_name == "equalizer":
            try:
                low_gain = float(input("Low gain (-6.0 to 6.0): ") or "0.0")
                mid_gain = float(input("Mid gain (-6.0 to 6.0): ") or "0.0")
                high_gain = float(input("High gain (-6.0 to 6.0): ") or "0.0")
                params['eq_settings'] = {
                    'low': low_gain,
                    'mid': mid_gain,
                    'high': high_gain
                }
            except ValueError:
                params['eq_settings'] = {'low': 0.0, 'mid': 0.0, 'high': 0.0}
                
        elif effect_name == "reverb":
            try:
                room_size = float(input("Room size (0.0-1.0): ") or "0.3")
                damping = float(input("Damping (0.0-1.0): ") or "0.5")
                params['room_size'] = room_size
                params['damping'] = damping
            except ValueError:
                params['room_size'] = 0.3
                params['damping'] = 0.5
                
        elif effect_name == "compressor":
            try:
                threshold = float(input("Threshold (0.0-1.0): ") or "0.5")
                ratio = float(input("Ratio (1.0-10.0): ") or "3.0")
                params['threshold'] = threshold
                params['ratio'] = ratio
            except ValueError:
                params['threshold'] = 0.5
                params['ratio'] = 3.0
                
        elif effect_name == "noise_reduction":
            try:
                aggressiveness = float(input("Aggressiveness (0.0-1.0): ") or "0.5")
                params['aggressiveness'] = aggressiveness
            except ValueError:
                params['aggressiveness'] = 0.5
        
        return params
    
    def remove_effect(self):
        """Remove effect"""
        if not self.dsp_chain.effects:
            print("No effects to remove")
            return
        
        print("Current effects:")
        for i, effect in enumerate(self.dsp_chain.effects):
            print(f"  {i+1}. {effect['name']}")
        
        try:
            choice = int(input("Select effect to remove (number): ")) - 1
            if 0 <= choice < len(self.dsp_chain.effects):
                effect_name = self.dsp_chain.effects[choice]['name']
                self.dsp_chain.remove_effect(effect_name)
                print(f"✅ Removed {effect_name}")
            else:
                print("Invalid choice")
        except ValueError:
            print("Invalid input")
    
    def toggle_effect(self):
        """Toggle effect enabled/disabled"""
        if not self.dsp_chain.effects:
            print("No effects to toggle")
            return
        
        print("Current effects:")
        for i, effect in enumerate(self.dsp_chain.effects):
            status = "enabled" if effect['enabled'] else "disabled"
            print(f"  {i+1}. {effect['name']} ({status})")
        
        try:
            choice = int(input("Select effect to toggle (number): ")) - 1
            if 0 <= choice < len(self.dsp_chain.effects):
                effect = self.dsp_chain.effects[choice]
                if effect['enabled']:
                    self.dsp_chain.disable_effect(effect['name'])
                else:
                    self.dsp_chain.enable_effect(effect['name'])
                print(f"✅ Toggled {effect['name']}")
            else:
                print("Invalid choice")
        except ValueError:
            print("Invalid input")
    
    def configure_effect(self):
        """Configure effect parameters"""
        print("Effect configuration not implemented yet")
        print("Use presets for now")
    
    def load_preset(self):
        """Load effect preset"""
        print("\nAvailable presets:")
        print("1. Vocal Enhancement")
        print("2. Music Enhancement")
        print("3. Speech Enhancement")
        print("4. Gentle Enhancement")
        print("5. Aggressive Enhancement")
        
        choice = input("Select preset (1-5): ").strip()
        
        preset_map = {
            "1": "vocal",
            "2": "music", 
            "3": "speech",
            "4": "gentle",
            "5": "aggressive"
        }
        
        if choice in preset_map:
            preset_name = preset_map[choice]
            self.load_effect_preset(preset_name)
            print(f"✅ Loaded {preset_name} preset")
        else:
            print("Invalid choice")
    
    def load_effect_preset(self, preset_name: str):
        """Load specific effect preset"""
        presets = {
            "vocal": {
                "equalizer": {"enabled": True, "params": {"eq_settings": {"low": 0.0, "mid": 1.0, "high": 2.0}}},
                "compressor": {"enabled": True, "params": {"threshold": 0.5, "ratio": 3.0}},
                "reverb": {"enabled": True, "params": {"room_size": 0.3, "damping": 0.5}}
            },
            "music": {
                "equalizer": {"enabled": True, "params": {"eq_settings": {"low": 1.0, "mid": 0.0, "high": 1.0}}},
                "compressor": {"enabled": True, "params": {"threshold": 0.6, "ratio": 2.0}}
            },
            "speech": {
                "compressor": {"enabled": True, "params": {"threshold": 0.4, "ratio": 4.0}},
                "noise_reduction": {"enabled": True, "params": {"aggressiveness": 0.6}}
            },
            "gentle": {
                "equalizer": {"enabled": True, "params": {"eq_settings": {"low": 0.5, "mid": 0.5, "high": 0.5}}},
                "compressor": {"enabled": True, "params": {"threshold": 0.7, "ratio": 1.5}}
            },
            "aggressive": {
                "pitch_correction": {"enabled": True, "params": {"correction_strength": 0.8}},
                "equalizer": {"enabled": True, "params": {"eq_settings": {"low": 2.0, "mid": 1.0, "high": 2.0}}},
                "compressor": {"enabled": True, "params": {"threshold": 0.3, "ratio": 6.0}}
            }
        }
        
        if preset_name in presets:
            self.dsp_chain.create_preset(preset_name, presets[preset_name])
    
    def show_chain_info(self):
        """Show DSP chain information"""
        print("\n--- DSP Chain Information ---")
        
        info = self.dsp_chain.get_chain_info()
        
        print(f"Total effects: {info['total_effects']}")
        print(f"Enabled effects: {info['enabled_effects']}")
        print(f"Estimated latency: {self.dsp_chain.estimate_latency():.1f} ms")
        
        print("\nEffects:")
        for effect in info['effects']:
            status = "enabled" if effect['enabled'] else "disabled"
            print(f"  - {effect['name']} ({status})")
            if effect['params']:
                print(f"    Parameters: {effect['params']}")
    
    def demo_presets(self):
        """Demonstrate different presets"""
        print("\n--- Demo Presets ---")
        
        presets = ["vocal", "music", "speech", "gentle", "aggressive"]
        
        for preset in presets:
            print(f"\n{preset.title()} preset:")
            self.load_effect_preset(preset)
            
            # Show chain info
            info = self.dsp_chain.get_chain_info()
            print(f"  Effects: {info['enabled_effects']}")
            print(f"  Latency: {self.dsp_chain.estimate_latency():.1f} ms")
    
    def show_help(self):
        """Show help information"""
        print("\n--- Help ---")
        print("Voice Enhancer AI - CLI Interface")
        print("\nWorkflow:")
        print("1. Load an audio file")
        print("2. Configure effects or load presets")
        print("3. Process the audio")
        print("4. Save the enhanced audio")
        print("\nSupported formats: WAV, MP3, FLAC")
        print("For AAC files, convert to WAV first using VLC or online converters")
        print("\nFor more information, see README.md")

    def compare_audio(self):
        """Compare original and processed audio and show differences"""
        print("\n--- Compare Original vs Processed Audio ---")
        if self.current_file is None or self.enhanced_audio is None:
            print("You need to load and process an audio file first.")
            return
        # Save enhanced audio to a temp file for comparison
        import tempfile
        import os
        ext = os.path.splitext(self.current_file)[1].lower()
        with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
            tmp_path = tmp.name
            if ext == '.mp3':
                save_audio_mp3(self.enhanced_audio, tmp_path, AUDIO_CONFIG['sample_rate'])
            else:
                save_audio(self.enhanced_audio, tmp_path, AUDIO_CONFIG['sample_rate'])
        diff = compare_audio_info(self.current_file, tmp_path)
        os.remove(tmp_path)
        if 'error' in diff:
            print(f"Error: {diff['error']}")
            return
        print("\nSo sánh chỉ số âm thanh:")
        for key, val in diff.items():
            print(f"- {key}: gốc = {val['original']}, xử lý = {val['processed']}, chênh lệch = {val['diff']}")
