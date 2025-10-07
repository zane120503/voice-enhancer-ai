"""
Cấu hình chung cho Voice Enhancer AI
"""

import os
from pathlib import Path
from typing import Dict, Any

# Đường dẫn gốc của dự án
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
MODELS_DIR = PROJECT_ROOT / "ai" / "model"

# Cấu hình Audio
AUDIO_CONFIG = {
    "sample_rate": 44100,
    "chunk_size": 1024,
    "channels": 1,
    "bit_depth": 16,
    "format": "wav"
}

# Cấu hình Realtime
REALTIME_CONFIG = {
    "buffer_size": 10,
    "max_latency_ms": 50,
    "processing_threads": 3,
    "enable_monitoring": True
}

# Cấu hình AI
AI_CONFIG = {
    "model_path": str(MODELS_DIR / "voice_model.pkl"),
    "feature_extraction": True,
    "auto_enhancement": True,
    "preserve_character": True
}

# Cấu hình DSP
DSP_CONFIG = {
    "pitch_correction": {
        "enabled": True,
        "max_shift_semitones": 2.0,
        "sensitivity": 0.5
    },
    "equalizer": {
        "enabled": True,
        "bands": ["low", "mid", "high"],
        "max_gain_db": 6.0
    },
    "reverb": {
        "enabled": True,
        "max_room_size": 0.5,
        "damping_range": (0.1, 0.9)
    },
    "compression": {
        "enabled": True,
        "max_ratio": 4.0,
        "threshold_range": (0.1, 0.8)
    },
    "noise_reduction": {
        "enabled": True,
        "aggressiveness": 0.5
    }
}

# Cấu hình Logging
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file_logging": True,
    "console_logging": True
}

# Cấu hình File Paths
FILE_PATHS = {
    "raw_audio": str(DATA_DIR / "raw"),
    "processed_audio": str(DATA_DIR / "processed"),
    "ai_enhanced_audio": str(DATA_DIR / "ai_enhanced"),
    "samples": str(DATA_DIR / "samples"),
    "training_logs": str(LOGS_DIR / "training_logs"),
    "realtime_logs": str(LOGS_DIR / "realtime_logs")
}

# Tạo thư mục nếu chưa tồn tại
def ensure_directories():
    """Tạo các thư mục cần thiết"""
    directories = [
        DATA_DIR / "raw",
        DATA_DIR / "processed", 
        DATA_DIR / "ai_enhanced",
        DATA_DIR / "samples",
        LOGS_DIR / "training_logs",
        LOGS_DIR / "realtime_logs",
        MODELS_DIR
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

# Cấu hình mặc định cho từng loại giọng
VOICE_PRESETS = {
    "soprano": {
        "pitch_correction": {"semitones": 0.0},
        "eq": {"low": 0.0, "mid": 1.0, "high": 2.0},
        "reverb": {"room_size": 0.3, "damping": 0.5},
        "compression": {"threshold": 0.5, "ratio": 3.0}
    },
    "alto": {
        "pitch_correction": {"semitones": 0.0},
        "eq": {"low": 1.0, "mid": 0.0, "high": 1.0},
        "reverb": {"room_size": 0.25, "damping": 0.6},
        "compression": {"threshold": 0.6, "ratio": 2.5}
    },
    "tenor": {
        "pitch_correction": {"semitones": 0.0},
        "eq": {"low": 0.0, "mid": 1.0, "high": 0.0},
        "reverb": {"room_size": 0.2, "damping": 0.7},
        "compression": {"threshold": 0.7, "ratio": 2.0}
    },
    "baritone": {
        "pitch_correction": {"semitones": 0.0},
        "eq": {"low": 2.0, "mid": 1.0, "high": 0.0},
        "reverb": {"room_size": 0.2, "damping": 0.8},
        "compression": {"threshold": 0.8, "ratio": 1.5}
    },
    "bass": {
        "pitch_correction": {"semitones": 0.0},
        "eq": {"low": 3.0, "mid": 0.0, "high": -1.0},
        "reverb": {"room_size": 0.15, "damping": 0.9},
        "compression": {"threshold": 0.9, "ratio": 1.2}
    }
}

# Khởi tạo thư mục khi import
ensure_directories()
