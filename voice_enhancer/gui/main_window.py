"""
Main GUI window for voice enhancement application
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from typing import Optional, Dict, Any
import logging

from ..core.audio_processor import AudioProcessor
from ..ai.auto_enhancer import AutoEnhancer
from ..realtime.live_processor import LiveProcessor
from ..utils.config import Config

logger = logging.getLogger(__name__)

class VoiceEnhancerGUI:
    """Main GUI application for voice enhancement"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Voice Enhancer AI")
        self.root.geometry("800x600")
        
        # Initialize components
        self.config = Config()
        self.audio_processor = AudioProcessor()
        self.auto_enhancer = AutoEnhancer()
        self.live_processor = None
        
        # GUI state
        self.current_file = None
        self.is_processing = False
        self.is_live_mode = False
        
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
        self.file_entry = ttk.Entry(file_frame, textvariable=self.file_path_var, width=50)
        self.file_entry.pack(side="left", padx=5, pady=5)
        
        self.browse_btn = ttk.Button(file_frame, text="Browse", command=self._browse_file)
        self.browse_btn.pack(side="left", padx=5, pady=5)
        
        # Enhancement options
        options_frame = ttk.LabelFrame(self.file_frame, text="Enhancement Options")
        options_frame.pack(fill="x", padx=10, pady=5)
        
        self.preserve_character_var = tk.BooleanVar(value=True)
        self.preserve_check = ttk.Checkbutton(
            options_frame, 
            text="Preserve Voice Character", 
            variable=self.preserve_character_var
        )
        self.preserve_check.pack(anchor="w", padx=5, pady=2)
        
        self.auto_mode_var = tk.BooleanVar(value=True)
        self.auto_check = ttk.Checkbutton(
            options_frame, 
            text="Auto Enhancement Mode", 
            variable=self.auto_mode_var
        )
        self.auto_check.pack(anchor="w", padx=5, pady=2)
        
        # Processing controls
        control_frame = ttk.Frame(self.file_frame)
        control_frame.pack(fill="x", padx=10, pady=5)
        
        self.process_btn = ttk.Button(control_frame, text="Process File", command=self._process_file)
        self.process_btn.pack(side="left", padx=5)
        
        self.save_btn = ttk.Button(control_frame, text="Save Enhanced", command=self._save_enhanced)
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
        self.input_combo = ttk.Combobox(device_frame, textvariable=self.input_device_var, width=40)
        self.input_combo.pack(anchor="w", padx=5, pady=2)
        
        ttk.Label(device_frame, text="Output Device:").pack(anchor="w", padx=5, pady=2)
        self.output_device_var = tk.StringVar()
        self.output_combo = ttk.Combobox(device_frame, textvariable=self.output_device_var, width=40)
        self.output_combo.pack(anchor="w", padx=5, pady=2)
        
        self.refresh_devices_btn = ttk.Button(device_frame, text="Refresh Devices", command=self._refresh_devices)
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
        
        self.start_live_btn = ttk.Button(live_control_frame, text="Start Live Processing", command=self._start_live_processing)
        self.start_live_btn.pack(side="left", padx=5, pady=5)
        
        self.stop_live_btn = ttk.Button(live_control_frame, text="Stop Live Processing", command=self._stop_live_processing)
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
        self.sample_rate_var = tk.StringVar(value="44100")
        self.sample_rate_combo = ttk.Combobox(
            audio_frame, 
            textvariable=self.sample_rate_var, 
            values=["22050", "44100", "48000", "96000"],
            width=20
        )
        self.sample_rate_combo.pack(anchor="w", padx=5, pady=2)
        
        ttk.Label(audio_frame, text="Chunk Size:").pack(anchor="w", padx=5, pady=2)
        self.chunk_size_var = tk.StringVar(value="1024")
        self.chunk_size_combo = ttk.Combobox(
            audio_frame, 
            textvariable=self.chunk_size_var, 
            values=["512", "1024", "2048", "4096"],
            width=20
        )
        self.chunk_size_combo.pack(anchor="w", padx=5, pady=2)
        
        # Enhancement presets
        preset_frame = ttk.LabelFrame(self.settings_frame, text="Enhancement Presets")
        preset_frame.pack(fill="x", padx=10, pady=5)
        
        self.preset_var = tk.StringVar()
        self.preset_combo = ttk.Combobox(preset_frame, textvariable=self.preset_var, width=30)
        self.preset_combo.pack(anchor="w", padx=5, pady=2)
        
        preset_btn_frame = ttk.Frame(preset_frame)
        preset_btn_frame.pack(anchor="w", padx=5, pady=5)
        
        ttk.Button(preset_btn_frame, text="Load Preset", command=self._load_preset).pack(side="left", padx=2)
        ttk.Button(preset_btn_frame, text="Save Preset", command=self._save_preset).pack(side="left", padx=2)
        ttk.Button(preset_btn_frame, text="Delete Preset", command=self._delete_preset).pack(side="left", padx=2)
        
        # Save/Load settings
        settings_control_frame = ttk.Frame(self.settings_frame)
        settings_control_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Button(settings_control_frame, text="Save Settings", command=self._save_settings).pack(side="left", padx=5)
        ttk.Button(settings_control_frame, text="Load Settings", command=self._load_settings).pack(side="left", padx=5)
        ttk.Button(settings_control_frame, text="Reset to Default", command=self._reset_settings).pack(side="left", padx=5)
    
    def _setup_layout(self):
        """Setup widget layout"""
        self.notebook.pack(fill="both", expand=True, padx=5, pady=5)
    
    def _bind_events(self):
        """Bind GUI events"""
        # File processing events
        self.file_entry.bind("<Return>", lambda e: self._process_file())
        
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
    
    def _process_file(self):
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
        
        threading.Thread(target=self._process_file_thread, daemon=True).start()
    
    def _process_file_thread(self):
        """File processing thread"""
        try:
            # Load audio
            self.progress_var.set(10)
            audio, sr = self.audio_processor.load_audio(self.current_file)
            
            # Enhance audio
            self.progress_var.set(50)
            enhanced_audio, info = self.auto_enhancer.auto_enhance(
                audio, 
                preserve_character=self.preserve_character_var.get()
            )
            
            # Store enhanced audio
            self.enhanced_audio = enhanced_audio
            self.enhanced_sr = sr
            self.enhancement_info = info
            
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
        if not hasattr(self, 'enhanced_audio'):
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
                self.audio_processor.save_audio(self.enhanced_audio, file_path, self.enhanced_sr)
                self.status_var.set(f"Saved to: {file_path}")
                messagebox.showinfo("Success", "Enhanced audio saved successfully")
            except Exception as e:
                logger.error(f"Error saving file: {e}")
                messagebox.showerror("Save Error", str(e))
    
    def _refresh_devices(self):
        """Refresh audio devices"""
        try:
            if not self.live_processor:
                self.live_processor = LiveProcessor()
            
            devices = self.live_processor.get_available_devices()
            
            # Update input devices
            input_devices = [f"{d['name']} ({d['index']})" for d in devices['input']]
            self.input_combo['values'] = input_devices
            
            # Update output devices
            output_devices = [f"{d['name']} ({d['index']})" for d in devices['output']]
            self.output_combo['values'] = output_devices
            
        except Exception as e:
            logger.error(f"Error refreshing devices: {e}")
            messagebox.showerror("Device Error", str(e))
    
    def _start_live_processing(self):
        """Start live processing"""
        try:
            if not self.live_processor:
                self.live_processor = LiveProcessor()
            
            # Configure enhancement
            self.live_processor.set_enhancement_settings({
                'preserve_character': self.preserve_character_var.get(),
                'auto_mode': self.auto_mode_var.get()
            })
            
            # Start processing
            self.live_processor.start_processing()
            
            self.is_live_mode = True
            self.start_live_btn.config(state="disabled")
            self.stop_live_btn.config(state="normal")
            
            # Start latency monitoring
            self._start_latency_monitoring()
            
        except Exception as e:
            logger.error(f"Error starting live processing: {e}")
            messagebox.showerror("Live Processing Error", str(e))
    
    def _stop_live_processing(self):
        """Stop live processing"""
        try:
            if self.live_processor:
                self.live_processor.stop_processing()
            
            self.is_live_mode = False
            self.start_live_btn.config(state="normal")
            self.stop_live_btn.config(state="disabled")
            
        except Exception as e:
            logger.error(f"Error stopping live processing: {e}")
    
    def _start_latency_monitoring(self):
        """Start latency monitoring"""
        def monitor():
            while self.is_live_mode and self.live_processor:
                try:
                    stats = self.live_processor.get_latency_stats()
                    self.latency_var.set(f"Current Latency: {stats['max_latency']:.3f}s")
                    self.avg_latency_var.set(f"Average Latency: {stats['avg_latency']:.3f}s")
                except:
                    pass
                threading.Event().wait(0.1)
        
        threading.Thread(target=monitor, daemon=True).start()
    
    def _on_enhancement_toggle(self, *args):
        """Handle enhancement toggle"""
        if self.live_processor:
            self.live_processor.toggle_enhancement(self.live_enhancement_var.get())
    
    def _load_preset(self):
        """Load enhancement preset"""
        preset_name = self.preset_var.get()
        if preset_name:
            # Implementation for loading preset
            pass
    
    def _save_preset(self):
        """Save enhancement preset"""
        preset_name = self.preset_var.get()
        if preset_name:
            # Implementation for saving preset
            pass
    
    def _delete_preset(self):
        """Delete enhancement preset"""
        preset_name = self.preset_var.get()
        if preset_name:
            # Implementation for deleting preset
            pass
    
    def _save_settings(self):
        """Save current settings"""
        try:
            self.config.set("audio.sample_rate", int(self.sample_rate_var.get()))
            self.config.set("audio.chunk_size", int(self.chunk_size_var.get()))
            self.config.save_config()
            messagebox.showinfo("Success", "Settings saved successfully")
        except Exception as e:
            logger.error(f"Error saving settings: {e}")
            messagebox.showerror("Save Error", str(e))
    
    def _load_settings(self):
        """Load settings from file"""
        file_path = filedialog.askopenfilename(
            title="Load Settings",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if file_path:
            try:
                self.config.import_config(file_path)
                messagebox.showinfo("Success", "Settings loaded successfully")
            except Exception as e:
                logger.error(f"Error loading settings: {e}")
                messagebox.showerror("Load Error", str(e))
    
    def _reset_settings(self):
        """Reset settings to default"""
        if messagebox.askyesno("Confirm", "Reset all settings to default?"):
            self.config.reset_to_default()
            messagebox.showinfo("Success", "Settings reset to default")
    
    def _on_closing(self):
        """Handle window closing"""
        if self.is_live_mode:
            self._stop_live_processing()
        self.root.destroy()
    
    def run(self):
        """Run the GUI application"""
        self.root.mainloop()

def main():
    """Main entry point for GUI application"""
    app = VoiceEnhancerGUI()
    app.run()

if __name__ == "__main__":
    main()
