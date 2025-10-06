"""
Configuration management for voice enhancement
"""

import os
import json
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

class Config:
    """Configuration manager for voice enhancement settings"""
    
    def __init__(self, config_file: str = "config.json"):
        self.config_file = config_file
        self.config = self._load_default_config()
        self._load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """Load default configuration"""
        return {
            "audio": {
                "sample_rate": 44100,
                "chunk_size": 1024,
                "channels": 1,
                "format": "float32"
            },
            "processing": {
                "preserve_character": True,
                "auto_mode": True,
                "max_pitch_shift": 2.0,
                "max_eq_gain": 6.0,
                "max_reverb_room": 0.5
            },
            "ai": {
                "model_path": "models/voice_model.pkl",
                "feature_extraction": True,
                "voice_classification": True,
                "auto_enhancement": True
            },
            "realtime": {
                "low_latency_mode": True,
                "buffer_size": 10,
                "processing_threads": 3,
                "enable_monitoring": True
            },
            "output": {
                "format": "wav",
                "bit_depth": 16,
                "normalize": True,
                "target_lufs": -14.0
            }
        }
    
    def _load_config(self):
        """Load configuration from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                    self._merge_config(file_config)
                logger.info(f"Configuration loaded from {self.config_file}")
            else:
                self.save_config()
                logger.info(f"Default configuration created at {self.config_file}")
        except Exception as e:
            logger.error(f"Error loading configuration: {e}")
    
    def _merge_config(self, file_config: Dict[str, Any]):
        """Merge file configuration with default"""
        def merge_dict(default: dict, override: dict):
            for key, value in override.items():
                if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                    merge_dict(default[key], value)
                else:
                    default[key] = value
        
        merge_dict(self.config, file_config)
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (supports dot notation)"""
        try:
            keys = key.split('.')
            value = self.config
            
            for k in keys:
                if isinstance(value, dict) and k in value:
                    value = value[k]
                else:
                    return default
            
            return value
        except Exception as e:
            logger.error(f"Error getting config value for {key}: {e}")
            return default
    
    def set(self, key: str, value: Any):
        """Set configuration value by key (supports dot notation)"""
        try:
            keys = key.split('.')
            config = self.config
            
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            config[keys[-1]] = value
            logger.info(f"Configuration updated: {key} = {value}")
        except Exception as e:
            logger.error(f"Error setting config value for {key}: {e}")
    
    def save_config(self):
        """Save current configuration to file"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            logger.info(f"Configuration saved to {self.config_file}")
        except Exception as e:
            logger.error(f"Error saving configuration: {e}")
    
    def reset_to_default(self):
        """Reset configuration to default values"""
        self.config = self._load_default_config()
        self.save_config()
        logger.info("Configuration reset to default")
    
    def get_audio_config(self) -> Dict[str, Any]:
        """Get audio-specific configuration"""
        return self.get("audio", {})
    
    def get_sample_rate(self) -> int:
        """Get sample rate"""
        return self.get("audio.sample_rate", 44100)
    
    def get_chunk_size(self) -> int:
        """Get chunk size for realtime processing"""
        return self.get("audio.chunk_size", 1024)
    
    def get_processing_config(self) -> Dict[str, Any]:
        """Get processing-specific configuration"""
        return self.get("processing", {})
    
    def get_ai_config(self) -> Dict[str, Any]:
        """Get AI-specific configuration"""
        return self.get("ai", {})
    
    def get_realtime_config(self) -> Dict[str, Any]:
        """Get realtime-specific configuration"""
        return self.get("realtime", {})
    
    def get_output_config(self) -> Dict[str, Any]:
        """Get output-specific configuration"""
        return self.get("output", {})
    
    def update_enhancement_presets(self, presets: Dict[str, Dict[str, Any]]):
        """Update enhancement presets"""
        self.set("enhancement_presets", presets)
        self.save_config()
    
    def get_enhancement_presets(self) -> Dict[str, Dict[str, Any]]:
        """Get enhancement presets"""
        return self.get("enhancement_presets", {})
    
    def create_preset(self, name: str, settings: Dict[str, Any]):
        """Create a new enhancement preset"""
        presets = self.get_enhancement_presets()
        presets[name] = settings
        self.update_enhancement_presets(presets)
        logger.info(f"Enhancement preset '{name}' created")
    
    def delete_preset(self, name: str):
        """Delete an enhancement preset"""
        presets = self.get_enhancement_presets()
        if name in presets:
            del presets[name]
            self.update_enhancement_presets(presets)
            logger.info(f"Enhancement preset '{name}' deleted")
        else:
            logger.warning(f"Preset '{name}' not found")
    
    def export_config(self, export_path: str):
        """Export configuration to a file"""
        try:
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            logger.info(f"Configuration exported to {export_path}")
        except Exception as e:
            logger.error(f"Error exporting configuration: {e}")
    
    def import_config(self, import_path: str):
        """Import configuration from a file"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                imported_config = json.load(f)
                self._merge_config(imported_config)
                self.save_config()
            logger.info(f"Configuration imported from {import_path}")
        except Exception as e:
            logger.error(f"Error importing configuration: {e}")
