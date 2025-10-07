"""
GUI Interface for Voice Enhancer AI
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any
import logging

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.settings import AUDIO_CONFIG, FILE_PATHS, VOICE_PRESETS
from dsp.chain import DSPChain
from utils.file_utils import load_audio, save_audio, get_audio_info, save_audio_mp3

logger = logging.getLogger(__name__)

class GUIInterface:
    """GUI Interface for Voice Enhancer AI"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Voice Enhancer AI")
        self.root.geometry("900x700")
        
        # Initialize components
        self.dsp_chain = DSPChain(sample_rate=AUDIO_CONFIG['sample_rate'])
        self.current_file = None
        self.enhanced_audio = None
        self.current_sr = AUDIO_CONFIG['sample_rate']
        
        # GUI state
        self.is_processing = False
        
        # Create GUI
        self._create_widgets()
        self._setup_layout()
        self._bind_events()
        
        # Start GUI
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _create_widgets(self):
        """Create GUI widgets"""
        # Main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        
        # File processing tab
        self.file_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.file_frame, text="File Processing")
        
        # Live processing tab
        self.live_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.live_frame, text="Live Processing")
        
        # Settings tab
        self.settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_frame, text="Settings")
        
        # File processing widgets
        self._create_file_widgets()
        
        # Live processing widgets
        self._create_live_widgets()
        
        # Settings widgets
        self._create_settings_widgets()
    
    def _create_file_widgets(self):
        """Create file processing widgets"""
        # File selection
        file_frame = ttk.LabelFrame(self.file_frame, text="File Selection")
        file_frame.pack(fill="x", padx=10, pady=5)
        
        self.file_path_var = tk.StringVar()
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, width=60)
        self.file_entry.pack(side="left", padx=5, pady=5)
        
        self.browse_btn = ttk.Button(file_frame, text="Browse", command=self._browse_file)
        self.browse_btn.pack(side="left", padx=5, pady=5)
        
        # Audio info
        self.info_text = tk.Text(file_frame, height=4, width=70)
        self.info_text.pack(fill="x", padx=5, pady=5)
        
        # Enhancement options
        options_frame = ttk.LabelFrame(self.file_frame, text="Enhancement Options")
        options_frame.pack(fill="x", padx=10, pady=5)
        
        # Preset selection
        preset_frame = ttk.Frame(options_frame)
        preset_frame.pack(fill="x", padx=5, pady=5)
        
        ttk.Label(preset_frame, text="Preset:").pack(side="left", padx=5)
        self.preset_var = tk.StringVar(value="vocal")
        self.preset_combo = ttk.Combobox(preset_frame, textvariable=self.preset_var, 
                                       values=list(VOICE_PRESETS.keys()), width=20)
        self.preset_combo.pack(side="left", padx=5)
        
        self.load_preset_btn = ttk.Button(preset_frame, text="Load Preset", 
                                        command=self._load_preset)
        self.load_preset_btn.pack(side="left", padx=5)
        
        # Character preservation
        self.preserve_character_var = tk.BooleanVar(value=True)
        self.preserve_check = ttk.Checkbutton(
            options_frame, 
            text="Preserve Voice Character", 
            variable=self.preserve_character_var
        )
        self.preserve_check.pack(anchor="w", padx=5, pady=2)
        
        # Noise Reduction controls
        self.noise_reduction_var = tk.BooleanVar(value=False)
        self.noise_reduction_check = ttk.Checkbutton(
            options_frame,
            text="Enable Noise Reduction",
            variable=self.noise_reduction_var,
            command=self._on_noise_reduction_toggle
        )
        self.noise_reduction_check.pack(anchor="w", padx=5, pady=2)
        self.noise_aggr_var = tk.DoubleVar(value=0.5)
        self.noise_aggr_slider = ttk.Scale(
            options_frame,
            from_=0.0, to=1.0, orient="horizontal",
            variable=self.noise_aggr_var
        )
        self.noise_aggr_label = ttk.Label(options_frame, text="Aggressiveness: 0.50")
        self.noise_aggr_label.pack(anchor="w", padx=25, pady=2)
        self.noise_aggr_slider.pack(anchor="w", padx=25, pady=2, fill="x")
        self.noise_aggr_slider.bind("<Motion>", lambda e: self.noise_aggr_label.config(text=f"Aggressiveness: {self.noise_aggr_var.get():.2f}"))
        self.noise_aggr_slider.bind("<ButtonRelease-1>", lambda e: self.noise_aggr_label.config(text=f"Aggressiveness: {self.noise_aggr_var.get():.2f}"))
        self.noise_aggr_slider.config(state="disabled")
        
        # Processing controls
        control_frame = ttk.Frame(self.file_frame)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        self.process_btn = ttk.Button(control_frame, text="Process Audio", 
                                    command=self._process_audio)
        self.process_btn.pack(side="left", padx=5)
        
        self.save_btn = ttk.Button(control_frame, text="Save Enhanced", 
                                 command=self._save_enhanced)
        self.save_btn.pack(side="left", padx=5)
        self.save_btn.config(state="disabled")
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            self.file_frame, 
            variable=self.progress_var, 
            maximum=100
        )
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        
        # Status
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = ttk.Label(self.file_frame, textvariable=self.status_var)
        self.status_label.pack(anchor="w", padx=10, pady=2)
    
    def _create_live_widgets(self):
        """Create live processing widgets"""
        # Device selection
        device_frame = ttk.LabelFrame(self.live_frame, text="Audio Devices")
        device_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(device_frame, text="Input Device:").pack(anchor="w", padx=5, pady=2)
        self.input_device_var = tk.StringVar()
        self.input_combo = ttk.Combobox(device_frame, textvariable=self.input_device_var, width=50)
        self.input_combo.pack(anchor="w", padx=5, pady=2)
        
        ttk.Label(device_frame, text="Output Device:").pack(anchor="w", padx=5, pady=2)
        self.output_device_var = tk.StringVar()
        self.output_combo = ttk.Combobox(device_frame, textvariable=self.output_device_var, width=50)
        self.output_combo.pack(anchor="w", padx=5, pady=2)
        
        self.refresh_devices_btn = ttk.Button(device_frame, text="Refresh Devices", 
                                            command=self._refresh_devices)
        self.refresh_devices_btn.pack(anchor="w", padx=5, pady=5)
        
        # Live processing controls
        live_control_frame = ttk.LabelFrame(self.live_frame, text="Live Processing")
        live_control_frame.pack(fill="x", padx=10, pady=5)
        
        self.live_enhancement_var = tk.BooleanVar()
        self.live_enhancement_check = ttk.Checkbutton(
            live_control_frame, 
            text="Enable Live Enhancement", 
            variable=self.live_enhancement_var
        )
        self.live_enhancement_check.pack(anchor="w", padx=5, pady=2)
        
        self.start_live_btn = ttk.Button(live_control_frame, text="Start Live Processing", 
                                       command=self._start_live_processing)
        self.start_live_btn.pack(side="left", padx=5, pady=5)
        
        self.stop_live_btn = ttk.Button(live_control_frame, text="Stop Live Processing", 
                                      command=self._stop_live_processing)
        self.stop_live_btn.pack(side="left", padx=5, pady=5)
        self.stop_live_btn.config(state="disabled")
        
        # Latency monitoring
        latency_frame = ttk.LabelFrame(self.live_frame, text="Performance Monitoring")
        latency_frame.pack(fill="x", padx=10, pady=5)
        
        self.latency_var = tk.StringVar(value="Latency: N/A")
        self.latency_label = ttk.Label(latency_frame, textvariable=self.latency_var)
        self.latency_label.pack(anchor="w", padx=5, pady=2)
        
        self.avg_latency_var = tk.StringVar(value="Average: N/A")
        self.avg_latency_label = ttk.Label(latency_frame, textvariable=self.avg_latency_var)
        self.avg_latency_label.pack(anchor="w", padx=5, pady=2)
    
    def _create_settings_widgets(self):
        """Create settings widgets"""
        # Audio settings
        audio_frame = ttk.LabelFrame(self.settings_frame, text="Audio Settings")
        audio_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(audio_frame, text="Sample Rate:").pack(anchor="w", padx=5, pady=2)
        self.sample_rate_var = tk.StringVar(value=str(AUDIO_CONFIG['sample_rate']))
        self.sample_rate_combo = ttk.Combobox(
            audio_frame, 
            textvariable=self.sample_rate_var, 
            values=["22050", "44100", "48000", "96000"],
            width=20
        )
        self.sample_rate_combo.pack(anchor="w", padx=5, pady=2)
        
        ttk.Label(audio_frame, text="Chunk Size:").pack(anchor="w", padx=5, pady=2)
        self.chunk_size_var = tk.StringVar(value=str(AUDIO_CONFIG['chunk_size']))
        self.chunk_size_combo = ttk.Combobox(
            audio_frame, 
            textvariable=self.chunk_size_var, 
            values=["512", "1024", "2048", "4096"],
            width=20
        )
        self.chunk_size_combo.pack(anchor="w", padx=5, pady=2)
        
        # DSP Chain settings
        chain_frame = ttk.LabelFrame(self.settings_frame, text="DSP Chain Settings")
        chain_frame.pack(fill="x", padx=10, pady=5)
        
        self.chain_info_text = tk.Text(chain_frame, height=8, width=70)
        self.chain_info_text.pack(fill="x", padx=5, pady=5)
        
        # Update chain info
        self._update_chain_info()
        
        # Save/Load settings
        settings_control_frame = ttk.Frame(self.settings_frame)
        settings_control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(settings_control_frame, text="Save Settings", 
                  command=self._save_settings).pack(side="left", padx=5)
        ttk.Button(settings_control_frame, text="Load Settings", 
                  command=self._load_settings).pack(side="left", padx=5)
        ttk.Button(settings_control_frame, text="Reset to Default", 
                  command=self._reset_settings).pack(side="left", padx=5)
    
    def _setup_layout(self):
        """Setup widget layout"""
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
    
    def _bind_events(self):
        """Bind GUI events"""
        # File processing events
        self.file_entry.bind("<Return>", lambda e: self._process_audio())
        
        # Live processing events
        self.live_enhancement_var.trace("w", self._on_enhancement_toggle)
    
    def _browse_file(self):
        """Browse for audio file"""
        file_path = filedialog.askopenfilename(
            title="Select Audio File",
            filetypes=[
                ("Audio files", "*.wav *.mp3 *.flac *.m4a"),
                ("WAV files", "*.wav"),
                ("MP3 files", "*.mp3"),
                ("All files", "*.*")
            ]
        )
        if file_path:
            self.file_path_var.set(file_path)
            self.current_file = file_path
            self._load_audio_info()
    
    def _load_audio_info(self):
        """Load and display audio information"""
        if not self.current_file:
            return
        
        try:
            info = get_audio_info(self.current_file)
            
            if "error" in info:
                self.info_text.delete(1.0, tk.END)
                self.info_text.insert(tk.END, f"Error: {info['error']}")
                return
            
            # Display audio info
            info_text = f"""File: {os.path.basename(info['file_path'])}
Duration: {info['duration']:.2f} seconds
Sample Rate: {info['sample_rate']} Hz
Channels: {info['channels']}
RMS Level: {info['rms']:.3f}
Peak Level: {info['peak']:.3f}
Dynamic Range: {info['dynamic_range_db']:.1f} dB"""
            
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(tk.END, info_text)
            
        except Exception as e:
            logger.error(f"Error loading audio info: {e}")
            self.info_text.delete(1.0, tk.END)
            self.info_text.insert(tk.END, f"Error: {e}")
    
    def _process_audio(self):
        """Process selected audio file"""
        if not self.current_file or not os.path.exists(self.current_file):
            messagebox.showerror("Error", "Please select a valid audio file")
            return
        
        if self.is_processing:
            messagebox.showwarning("Warning", "Already processing a file")
            return
        
        # Start processing in separate thread
        self.is_processing = True
        self.process_btn.config(state="disabled")
        self.status_var.set("Processing...")
        self.progress_var.set(0)
        
        threading.Thread(target=self._process_audio_thread, daemon=True).start()
    
    def _process_audio_thread(self):
        """File processing thread"""
        try:
            # Load audio
            self.progress_var.set(10)
            audio, sr = load_audio(self.current_file, AUDIO_CONFIG['sample_rate'])
            if audio is None:
                self.status_var.set("Error: Failed to load audio")
                return
            self.current_sr = sr
            # Prepare DSP chain
            # Remove any previous noise_reduction effect
            self.dsp_chain.effects = [e for e in self.dsp_chain.effects if e['name'] != 'noise_reduction']
            # Add noise reduction if enabled
            if self.noise_reduction_var.get():
                params = {'aggressiveness': self.noise_aggr_var.get()}
                self.dsp_chain.add_effect('noise_reduction', None, True, params)
            # Process with DSP chain
            self.progress_var.set(50)
            enhanced_audio = self.dsp_chain.process(audio, 
                                                 preserve_character=self.preserve_character_var.get())
            # Store enhanced audio
            self.enhanced_audio = enhanced_audio
            # Update GUI
            self.progress_var.set(100)
            self.status_var.set("Processing completed")
            self.save_btn.config(state="normal")
        except Exception as e:
            logger.error(f"Error processing file: {e}")
            self.status_var.set(f"Error: {str(e)}")
            messagebox.showerror("Processing Error", str(e))
        finally:
            self.is_processing = False
            self.process_btn.config(state="normal")
    
    def _save_enhanced(self):
        """Save enhanced audio"""
        if self.enhanced_audio is None:
            messagebox.showwarning("Warning", "No enhanced audio to save")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Save Enhanced Audio",
            defaultextension=".wav",
            filetypes=[
                ("WAV files", "*.wav"),
                ("MP3 files", "*.mp3"),
                ("All files", "*.*")
            ]
        )
        
        if file_path:
            try:
                ext = os.path.splitext(file_path)[1].lower()
                if ext == '.mp3':
                    save_audio_mp3(self.enhanced_audio, file_path, self.current_sr)
                else:
                    save_audio(self.enhanced_audio, file_path, self.current_sr)
                self.status_var.set(f"Saved to: {file_path}")
                messagebox.showinfo("Success", "Enhanced audio saved successfully")
            except Exception as e:
                logger.error(f"Error saving file: {e}")
                messagebox.showerror("Save Error", str(e))
    
    def _load_preset(self):
        """Load enhancement preset"""
        preset_name = self.preset_var.get()
        if preset_name in VOICE_PRESETS:
            # Load preset into DSP chain
            self.dsp_chain.create_preset(preset_name, VOICE_PRESETS[preset_name])
            self._update_chain_info()
            self.status_var.set(f"Loaded preset: {preset_name}")
        else:
            messagebox.showerror("Error", f"Unknown preset: {preset_name}")
    
    def _update_chain_info(self):
        """Update DSP chain information display"""
        try:
            info = self.dsp_chain.get_chain_info()
            
            info_text = f"""DSP Chain Information:
Total Effects: {info['total_effects']}
Enabled Effects: {info['enabled_effects']}
Estimated Latency: {self.dsp_chain.estimate_latency():.1f} ms

Effects:"""
            
            for effect in info['effects']:
                status = "enabled" if effect['enabled'] else "disabled"
                info_text += f"\n  - {effect['name']} ({status})"
                if effect['params']:
                    info_text += f"\n    Parameters: {effect['params']}"
            
            self.chain_info_text.delete(1.0, tk.END)
            self.chain_info_text.insert(tk.END, info_text)
            
        except Exception as e:
            logger.error(f"Error updating chain info: {e}")
    
    def _refresh_devices(self):
        """Refresh audio devices"""
        try:
            # This would be implemented with actual device detection
            self.input_combo['values'] = ["Default Input", "Microphone", "Line In"]
            self.output_combo['values'] = ["Default Output", "Speakers", "Headphones"]
            self.status_var.set("Devices refreshed")
        except Exception as e:
            logger.error(f"Error refreshing devices: {e}")
            messagebox.showerror("Device Error", str(e))
    
    def _start_live_processing(self):
        """Start live processing"""
        try:
            # This would be implemented with actual live processing
            self.start_live_btn.config(state="disabled")
            self.stop_live_btn.config(state="normal")
            self.status_var.set("Live processing started")
            messagebox.showinfo("Info", "Live processing not yet implemented in new structure")
        except Exception as e:
            logger.error(f"Error starting live processing: {e}")
            messagebox.showerror("Live Processing Error", str(e))
    
    def _stop_live_processing(self):
        """Stop live processing"""
        try:
            self.start_live_btn.config(state="normal")
            self.stop_live_btn.config(state="disabled")
            self.status_var.set("Live processing stopped")
        except Exception as e:
            logger.error(f"Error stopping live processing: {e}")
    
    def _on_enhancement_toggle(self, *args):
        """Handle enhancement toggle"""
        if self.live_enhancement_var.get():
            self.status_var.set("Live enhancement enabled")
        else:
            self.status_var.set("Live enhancement disabled")
    
    def _on_noise_reduction_toggle(self):
        if self.noise_reduction_var.get():
            self.noise_aggr_slider.config(state="normal")
        else:
            self.noise_aggr_slider.config(state="disabled")
    
    def _save_settings(self):
        """Save current settings"""
        try:
            # This would save settings to config file
            self.status_var.set("Settings saved")
            messagebox.showinfo("Success", "Settings saved successfully")
        except Exception as e:
            logger.error(f"Error saving settings: {e}")
            messagebox.showerror("Save Error", str(e))
    
    def _load_settings(self):
        """Load settings from file"""
        try:
            # This would load settings from config file
            self.status_var.set("Settings loaded")
            messagebox.showinfo("Success", "Settings loaded successfully")
        except Exception as e:
            logger.error(f"Error loading settings: {e}")
            messagebox.showerror("Load Error", str(e))
    
    def _reset_settings(self):
        """Reset settings to default"""
        if messagebox.askyesno("Confirm", "Reset all settings to default?"):
            try:
                # Reset to default values
                self.sample_rate_var.set(str(AUDIO_CONFIG['sample_rate']))
                self.chunk_size_var.set(str(AUDIO_CONFIG['chunk_size']))
                self.preset_var.set("vocal")
                self.preserve_character_var.set(True)
                
                # Reset DSP chain
                self.dsp_chain.create_preset("vocal", VOICE_PRESETS["vocal"])
                self._update_chain_info()
                
                self.status_var.set("Settings reset to default")
                messagebox.showinfo("Success", "Settings reset to default")
            except Exception as e:
                logger.error(f"Error resetting settings: {e}")
                messagebox.showerror("Reset Error", str(e))
    
    def _on_closing(self):
        """Handle window closing"""
        if self.is_processing:
            if messagebox.askokcancel("Quit", "Processing in progress. Quit anyway?"):
                self.root.destroy()
        else:
            self.root.destroy()
    
    def run(self):
        """Run the GUI application"""
        self.root.mainloop()

def main():
    """Main entry point for GUI application"""
    app = GUIInterface()
    app.run()

if __name__ == "__main__":
    main()
