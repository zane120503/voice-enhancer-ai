# Voice Enhancer AI

Dự án xử lý và cải thiện giọng hát sử dụng AI với các tính năng:

- **Xử lý file audio đã thu âm**: Tinh chỉnh pitch, EQ, reverb, autotune nhẹ, compression nhưng không làm mất đặc trưng giọng
- **Xử lý realtime**: Xử lý giọng hát live với độ trễ thấp
- **AI tự động chỉnh**: Tự động tinh chỉnh phù hợp với từng giọng mà không cần người dùng chọn nhiều tham số

## Cấu trúc dự án

```
voice_enhancer/
├── __init__.py
├── core/                    # Core audio processing
│   ├── __init__.py
│   └── audio_processor.py   # Xử lý audio cơ bản
├── ai/                      # AI modules
│   ├── __init__.py
│   ├── voice_analyzer.py    # Phân tích giọng hát
│   └── auto_enhancer.py     # Tự động cải thiện
├── realtime/                # Realtime processing
│   ├── __init__.py
│   └── live_processor.py    # Xử lý live
├── utils/                   # Utilities
│   ├── __init__.py
│   └── config.py           # Quản lý cấu hình
├── gui/                     # GUI interface
│   ├── __init__.py
│   └── main_window.py      # Giao diện chính
└── examples/                # Ví dụ sử dụng
    ├── __init__.py
    ├── basic_usage.py      # Ví dụ cơ bản
    └── realtime_example.py # Ví dụ realtime
```

## Cài đặt

### Yêu cầu hệ thống
- Python 3.8+
- Windows/Linux/macOS
- Microphone và speakers/headphones

### Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### Cài đặt PyAudio (nếu gặp lỗi)

**Windows:**
```bash
pip install pipwin
pipwin install pyaudio
```

**Linux:**
```bash
sudo apt-get install portaudio19-dev python3-pyaudio
pip install pyaudio
```

**macOS:**
```bash
brew install portaudio
pip install pyaudio
```

## Sử dụng

### 1. Xử lý file audio

```python
from voice_enhancer.core.audio_processor import AudioProcessor
from voice_enhancer.ai.auto_enhancer import AutoEnhancer

# Khởi tạo
audio_processor = AudioProcessor()
auto_enhancer = AutoEnhancer()

# Load và xử lý
audio, sr = audio_processor.load_audio("input.wav")
enhanced_audio, info = auto_enhancer.auto_enhance(audio, preserve_character=True)

# Lưu kết quả
audio_processor.save_audio(enhanced_audio, "output.wav", sr)
```

### 2. Xử lý realtime

```python
from voice_enhancer.realtime.live_processor import LiveProcessor

# Khởi tạo live processor
live_processor = LiveProcessor(sample_rate=44100, chunk_size=1024)

# Cấu hình enhancement
live_processor.set_enhancement_settings({
    'preserve_character': True,
    'auto_mode': True
})

# Bắt đầu xử lý
live_processor.start_processing()

# Dừng xử lý
live_processor.stop_processing()
```

### 3. Chạy GUI

```python
from voice_enhancer.gui.main_window import main
main()
```

Hoặc chạy trực tiếp:
```bash
python -m voice_enhancer.gui.main_window
```

### 4. Chạy ví dụ

```bash
# Ví dụ cơ bản
python voice_enhancer/examples/basic_usage.py

# Ví dụ realtime
python voice_enhancer/examples/realtime_example.py
```

## Tính năng chính

### 1. Xử lý Audio Cơ bản
- **Pitch shifting**: Điều chỉnh cao độ
- **EQ**: Equalizer 3 băng tần (low, mid, high)
- **Reverb**: Hiệu ứng phòng
- **Compression**: Nén động
- **Normalization**: Chuẩn hóa âm lượng

### 2. AI Tự động
- **Voice Analysis**: Phân tích đặc trưng giọng
- **Auto Enhancement**: Tự động cải thiện
- **Voice Classification**: Phân loại loại giọng
- **Smart Presets**: Preset thông minh

### 3. Realtime Processing
- **Low Latency**: Độ trễ thấp (< 50ms)
- **Live Processing**: Xử lý trực tiếp
- **Performance Monitoring**: Giám sát hiệu suất
- **Device Management**: Quản lý thiết bị

### 4. GUI Interface
- **File Processing**: Xử lý file
- **Live Processing**: Xử lý realtime
- **Settings Management**: Quản lý cài đặt
- **Preset Management**: Quản lý preset

## Cấu hình

### File config.json
```json
{
    "audio": {
        "sample_rate": 44100,
        "chunk_size": 1024,
        "channels": 1
    },
    "processing": {
        "preserve_character": true,
        "auto_mode": true,
        "max_pitch_shift": 2.0
    },
    "ai": {
        "model_path": "models/voice_model.pkl",
        "auto_enhancement": true
    },
    "realtime": {
        "low_latency_mode": true,
        "buffer_size": 10
    }
}
```

## API Reference

### AudioProcessor
- `load_audio(file_path)`: Load file audio
- `save_audio(audio, file_path, sr)`: Lưu file audio
- `pitch_shift(audio, semitones)`: Điều chỉnh pitch
- `apply_eq(audio, eq_params)`: Áp dụng EQ
- `apply_reverb(audio, room_size, damping)`: Áp dụng reverb
- `apply_compression(audio, **params)`: Áp dụng compression

### AutoEnhancer
- `auto_enhance(audio, preserve_character)`: Tự động cải thiện
- `batch_enhance(audio_files, output_dir)`: Xử lý hàng loạt

### LiveProcessor
- `start_processing()`: Bắt đầu xử lý realtime
- `stop_processing()`: Dừng xử lý
- `set_enhancement_settings(settings)`: Cấu hình enhancement
- `get_latency_stats()`: Lấy thống kê độ trễ

## Troubleshooting

### Lỗi thường gặp

1. **PyAudio installation error**
   ```bash
   # Windows
   pip install pipwin
   pipwin install pyaudio
   
   # Linux
   sudo apt-get install portaudio19-dev
   pip install pyaudio
   ```

2. **No audio devices found**
   - Kiểm tra microphone và speakers
   - Chạy `python -c "import pyaudio; p=pyaudio.PyAudio(); print([p.get_device_info_by_index(i) for i in range(p.get_device_count())])"`

3. **High latency**
   - Giảm chunk_size (512 hoặc 256)
   - Tắt các enhancement phức tạp
   - Sử dụng low_latency_mode

### Performance Tips

1. **Để giảm độ trễ**:
   - Sử dụng chunk_size nhỏ (512 hoặc 256)
   - Tắt auto_mode và sử dụng manual settings
   - Giảm buffer_size

2. **Để tăng chất lượng**:
   - Tăng sample_rate lên 48000 hoặc 96000
   - Sử dụng auto_mode với preserve_character=True
   - Tăng buffer_size

## Đóng góp

1. Fork repository
2. Tạo feature branch
3. Commit changes
4. Push to branch
5. Tạo Pull Request

## License

MIT License - Xem file LICENSE để biết thêm chi tiết.

## Liên hệ

- Email: voice.enhancer.ai@gmail.com
- GitHub: https://github.com/voice-enhancer-ai
- Documentation: https://voice-enhancer-ai.readthedocs.io
