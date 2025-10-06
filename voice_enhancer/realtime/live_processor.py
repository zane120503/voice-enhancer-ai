"""
Live Voice Processor - Xử lý giọng hát realtime với độ trễ thấp
"""

import numpy as np
import pyaudio
import threading
import queue
import time
from typing import Callable, Optional, Dict, Any
import logging
from ..core.audio_processor import AudioProcessor
from ..ai.auto_enhancer import AutoEnhancer

logger = logging.getLogger(__name__)

class LiveProcessor:
    """Realtime voice processing with low latency"""
    
    def __init__(self, 
                 sample_rate: int = 44100,
                 chunk_size: int = 1024,
                 channels: int = 1,
                 input_device: Optional[int] = None,
                 output_device: Optional[int] = None):
        
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = channels
        self.input_device = input_device
        self.output_device = output_device
        
        # Audio processing components
        self.audio_processor = AudioProcessor(sample_rate)
        self.auto_enhancer = AutoEnhancer(sample_rate)
        
        # PyAudio setup
        self.audio = pyaudio.PyAudio()
        self.input_stream = None
        self.output_stream = None
        
        # Processing queues
        self.input_queue = queue.Queue(maxsize=10)
        self.output_queue = queue.Queue(maxsize=10)
        
        # Control flags
        self.is_processing = False
        self.is_running = False
        
        # Processing threads
        self.input_thread = None
        self.processing_thread = None
        self.output_thread = None
        
        # Enhancement settings
        self.enhancement_enabled = True
        self.enhancement_settings = {
            'preserve_character': True,
            'auto_mode': True,
            'manual_settings': None
        }
        
        # Performance monitoring
        self.latency_stats = {
            'avg_latency': 0.0,
            'max_latency': 0.0,
            'processing_times': []
        }
    
    def start_processing(self, callback: Optional[Callable] = None):
        """Bắt đầu xử lý realtime"""
        try:
            if self.is_running:
                logger.warning("Already running")
                return
            
            # Setup audio streams
            self._setup_audio_streams()
            
            # Start processing threads
            self.is_running = True
            self.is_processing = True
            
            self.input_thread = threading.Thread(target=self._input_worker, daemon=True)
            self.processing_thread = threading.Thread(target=self._processing_worker, daemon=True)
            self.output_thread = threading.Thread(target=self._output_worker, daemon=True)
            
            self.input_thread.start()
            self.processing_thread.start()
            self.output_thread.start()
            
            logger.info("Live processing started")
            
        except Exception as e:
            logger.error(f"Error starting live processing: {e}")
            self.stop_processing()
            raise
    
    def stop_processing(self):
        """Dừng xử lý realtime"""
        try:
            self.is_running = False
            self.is_processing = False
            
            # Wait for threads to finish
            if self.input_thread and self.input_thread.is_alive():
                self.input_thread.join(timeout=1.0)
            if self.processing_thread and self.processing_thread.is_alive():
                self.processing_thread.join(timeout=1.0)
            if self.output_thread and self.output_thread.is_alive():
                self.output_thread.join(timeout=1.0)
            
            # Close audio streams
            if self.input_stream:
                self.input_stream.stop_stream()
                self.input_stream.close()
            if self.output_stream:
                self.output_stream.stop_stream()
                self.output_stream.close()
            
            logger.info("Live processing stopped")
            
        except Exception as e:
            logger.error(f"Error stopping live processing: {e}")
    
    def _setup_audio_streams(self):
        """Setup input and output audio streams"""
        try:
            # Input stream
            self.input_stream = self.audio.open(
                format=pyaudio.paFloat32,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=self.input_device,
                frames_per_buffer=self.chunk_size,
                stream_callback=None
            )
            
            # Output stream
            self.output_stream = self.audio.open(
                format=pyaudio.paFloat32,
                channels=self.channels,
                rate=self.sample_rate,
                output=True,
                output_device_index=self.output_device,
                frames_per_buffer=self.chunk_size,
                stream_callback=None
            )
            
        except Exception as e:
            logger.error(f"Error setting up audio streams: {e}")
            raise
    
    def _input_worker(self):
        """Input thread worker"""
        while self.is_running:
            try:
                if self.input_stream:
                    data = self.input_stream.read(self.chunk_size, exception_on_overflow=False)
                    audio_chunk = np.frombuffer(data, dtype=np.float32)
                    
                    if not self.input_queue.full():
                        self.input_queue.put((audio_chunk, time.time()))
                    else:
                        # Drop oldest frame if queue is full
                        try:
                            self.input_queue.get_nowait()
                            self.input_queue.put((audio_chunk, time.time()))
                        except queue.Empty:
                            pass
                            
            except Exception as e:
                logger.error(f"Error in input worker: {e}")
                time.sleep(0.001)
    
    def _processing_worker(self):
        """Processing thread worker"""
        while self.is_running:
            try:
                if not self.input_queue.empty():
                    audio_chunk, timestamp = self.input_queue.get()
                    start_time = time.time()
                    
                    # Process audio chunk
                    if self.enhancement_enabled:
                        if self.enhancement_settings['auto_mode']:
                            # Auto enhancement
                            processed_chunk, _ = self.auto_enhancer.auto_enhance(
                                audio_chunk, 
                                preserve_character=self.enhancement_settings['preserve_character']
                            )
                        else:
                            # Manual enhancement
                            processed_chunk = self._apply_manual_enhancement(audio_chunk)
                    else:
                        processed_chunk = audio_chunk
                    
                    # Update latency stats
                    processing_time = time.time() - start_time
                    self._update_latency_stats(processing_time)
                    
                    # Send to output queue
                    if not self.output_queue.full():
                        self.output_queue.put((processed_chunk, timestamp))
                    else:
                        # Drop oldest frame if queue is full
                        try:
                            self.output_queue.get_nowait()
                            self.output_queue.put((processed_chunk, timestamp))
                        except queue.Empty:
                            pass
                            
            except Exception as e:
                logger.error(f"Error in processing worker: {e}")
                time.sleep(0.001)
    
    def _output_worker(self):
        """Output thread worker"""
        while self.is_running:
            try:
                if not self.output_queue.empty():
                    processed_chunk, timestamp = self.output_queue.get()
                    
                    if self.output_stream:
                        # Convert to bytes and play
                        audio_bytes = processed_chunk.astype(np.float32).tobytes()
                        self.output_stream.write(audio_bytes, exception_on_overflow=False)
                        
            except Exception as e:
                logger.error(f"Error in output worker: {e}")
                time.sleep(0.001)
    
    def _apply_manual_enhancement(self, audio_chunk: np.ndarray) -> np.ndarray:
        """Apply manual enhancement settings"""
        try:
            if not self.enhancement_settings['manual_settings']:
                return audio_chunk
            
            settings = self.enhancement_settings['manual_settings']
            processed = np.copy(audio_chunk)
            
            # Apply manual settings
            if 'pitch_shift' in settings:
                processed = self.audio_processor.pitch_shift(processed, settings['pitch_shift'])
            
            if 'eq' in settings:
                processed = self.audio_processor.apply_eq(processed, settings['eq'])
            
            if 'compression' in settings:
                processed = self.audio_processor.apply_compression(processed, **settings['compression'])
            
            if 'reverb' in settings:
                processed = self.audio_processor.apply_reverb(processed, **settings['reverb'])
            
            return processed
            
        except Exception as e:
            logger.error(f"Error in manual enhancement: {e}")
            return audio_chunk
    
    def _update_latency_stats(self, processing_time: float):
        """Update latency statistics"""
        self.latency_stats['processing_times'].append(processing_time)
        
        # Keep only last 100 measurements
        if len(self.latency_stats['processing_times']) > 100:
            self.latency_stats['processing_times'] = self.latency_stats['processing_times'][-100:]
        
        # Update stats
        self.latency_stats['avg_latency'] = np.mean(self.latency_stats['processing_times'])
        self.latency_stats['max_latency'] = np.max(self.latency_stats['processing_times'])
    
    def set_enhancement_settings(self, settings: Dict[str, Any]):
        """Cập nhật cài đặt cải thiện"""
        self.enhancement_settings.update(settings)
        logger.info(f"Enhancement settings updated: {settings}")
    
    def toggle_enhancement(self, enabled: bool):
        """Bật/tắt cải thiện giọng"""
        self.enhancement_enabled = enabled
        logger.info(f"Enhancement {'enabled' if enabled else 'disabled'}")
    
    def get_latency_stats(self) -> Dict[str, float]:
        """Lấy thống kê độ trễ"""
        return self.latency_stats.copy()
    
    def get_available_devices(self) -> Dict[str, list]:
        """Lấy danh sách thiết bị audio có sẵn"""
        devices = {'input': [], 'output': []}
        
        try:
            for i in range(self.audio.get_device_count()):
                info = self.audio.get_device_info_by_index(i)
                device_info = {
                    'index': i,
                    'name': info['name'],
                    'channels': info['maxInputChannels'] if info['maxInputChannels'] > 0 else info['maxOutputChannels'],
                    'sample_rate': info['defaultSampleRate']
                }
                
                if info['maxInputChannels'] > 0:
                    devices['input'].append(device_info)
                if info['maxOutputChannels'] > 0:
                    devices['output'].append(device_info)
                    
        except Exception as e:
            logger.error(f"Error getting devices: {e}")
        
        return devices
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        try:
            self.stop_processing()
            if hasattr(self, 'audio'):
                self.audio.terminate()
        except:
            pass
