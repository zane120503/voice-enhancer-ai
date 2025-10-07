"""
File utilities for audio loading and saving
"""

import os
import numpy as np
import librosa
import soundfile as sf
from typing import Tuple, Optional
import logging
from pydub import AudioSegment

logger = logging.getLogger(__name__)

def load_audio(file_path: str, target_sr: int = 44100) -> Tuple[Optional[np.ndarray], int]:
    """
    Load audio file with multiple format support
    Args:
        file_path: Path to audio file
        target_sr: Target sample rate
    Returns:
        Tuple of (audio_array, sample_rate) or (None, 0) if failed
    """
    try:
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return None, 0
        
        # Check file extension
        ext = os.path.splitext(file_path.lower())[1]
        
        # For unsupported formats, suggest conversion
        if ext in ['.aac', '.m4a', '.wma']:
            logger.warning(f"Unsupported format: {ext}")
            logger.info("Please convert your audio file to WAV or MP3 format")
            logger.info("You can use VLC Media Player or online converters")
            return None, 0
        
        # Try loading with soundfile first
        try:
            audio, sr = sf.read(file_path)
            
            # Convert to mono if stereo
            if len(audio.shape) > 1:
                audio = np.mean(audio, axis=1)
            
            # Resample if needed
            if sr != target_sr:
                audio = librosa.resample(audio, orig_sr=sr, target_sr=target_sr)
                sr = target_sr
            
            logger.info(f"Successfully loaded audio: {file_path}")
            return audio, sr
            
        except Exception as sf_error:
            logger.warning(f"Soundfile failed, trying librosa: {sf_error}")
            
            # Try with librosa as fallback
            try:
                audio, sr = librosa.load(file_path, sr=target_sr)
                logger.info(f"Successfully loaded with librosa: {file_path}")
                return audio, sr
            except Exception as librosa_error:
                logger.warning(f"Librosa also failed, trying pydub: {librosa_error}")
                # Try with pydub for mp3
                try:
                    if ext == '.mp3':
                        audioseg = AudioSegment.from_mp3(file_path)
                        samples = np.array(audioseg.get_array_of_samples()).astype(np.float32)
                        if audioseg.channels == 2:
                            samples = samples.reshape((-1, 2)).mean(axis=1)
                        samples /= np.iinfo(audioseg.array_type).max
                        # Resample if needed
                        sr = audioseg.frame_rate
                        if sr != target_sr:
                            samples = librosa.resample(samples, orig_sr=sr, target_sr=target_sr)
                            sr = target_sr
                        logger.info(f"Successfully loaded mp3 with pydub: {file_path}")
                        return samples, sr
                except Exception as pydub_error:
                    logger.error(f"Pydub also failed: {pydub_error}")
                    return None, 0
                
    except Exception as e:
        logger.error(f"Error loading audio: {e}")
        return None, 0

def save_audio(audio: np.ndarray, file_path: str, sample_rate: int = 44100) -> bool:
    """
    Save audio to file
    Args:
        audio: Audio array to save
        file_path: Output file path
        sample_rate: Sample rate
    Returns:
        True if successful, False otherwise
    """
    try:
        # Ensure output directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        # Save with soundfile
        sf.write(file_path, audio, sample_rate)
        
        logger.info(f"Successfully saved audio: {file_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error saving audio: {e}")
        return False

def save_audio_mp3(audio: np.ndarray, file_path: str, sample_rate: int = 44100) -> bool:
    """
    Save audio to mp3 file using pydub
    Args:
        audio: Audio array to save
        file_path: Output file path (should end with .mp3)
        sample_rate: Sample rate
    Returns:
        True if successful, False otherwise
    """
    try:
        from pydub import AudioSegment
        import tempfile
        import soundfile as sf
        import os
        # Ensure output directory exists
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        # Save to temporary wav file first
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_wav:
            sf.write(tmp_wav.name, audio, sample_rate)
            tmp_wav_path = tmp_wav.name
        # Load with pydub and export as mp3
        audioseg = AudioSegment.from_wav(tmp_wav_path)
        audioseg.export(file_path, format='mp3')
        os.remove(tmp_wav_path)
        logger.info(f"Successfully saved audio as mp3: {file_path}")
        return True
    except Exception as e:
        logger.error(f"Error saving audio as mp3: {e}")
        return False

def convert_sample_rate(audio: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
    """
    Convert audio sample rate
    Args:
        audio: Input audio array
        orig_sr: Original sample rate
        target_sr: Target sample rate
    Returns:
        Resampled audio array
    """
    try:
        if orig_sr == target_sr:
            return audio
        
        resampled = librosa.resample(audio, orig_sr=orig_sr, target_sr=target_sr)
        logger.info(f"Resampled audio: {orig_sr} Hz -> {target_sr} Hz")
        return resampled
        
    except Exception as e:
        logger.error(f"Error resampling audio: {e}")
        return audio

def normalize_audio(audio: np.ndarray, target_db: float = -3.0) -> np.ndarray:
    """
    Normalize audio to target dB level
    Args:
        audio: Input audio array
        target_db: Target dB level
    Returns:
        Normalized audio array
    """
    try:
        if len(audio) == 0:
            return audio
        
        # Calculate RMS
        rms = np.sqrt(np.mean(audio ** 2))
        
        if rms > 0:
            # Calculate target RMS
            target_rms = 10 ** (target_db / 20.0)
            
            # Apply normalization
            normalized = audio * (target_rms / rms)
            
            # Prevent clipping
            max_val = np.max(np.abs(normalized))
            if max_val > 1.0:
                normalized = normalized / max_val * 0.95
            
            logger.info(f"Normalized audio to {target_db:.1f} dB")
            return normalized
        
        return audio
        
    except Exception as e:
        logger.error(f"Error normalizing audio: {e}")
        return audio

def get_audio_info(file_path: str) -> dict:
    """
    Get audio file information
    Args:
        file_path: Path to audio file
    Returns:
        Dictionary with audio information
    """
    try:
        if not os.path.exists(file_path):
            return {"error": "File not found"}
        
        # Load audio
        audio, sr = load_audio(file_path)
        
        if audio is None:
            return {"error": "Failed to load audio"}
        
        # Calculate information
        duration = len(audio) / sr
        channels = 1 if len(audio.shape) == 1 else audio.shape[1]
        
        # Calculate RMS and peak
        rms = np.sqrt(np.mean(audio ** 2))
        peak = np.max(np.abs(audio))
        
        # Calculate dynamic range
        dynamic_range = 20 * np.log10(peak / (rms + 1e-10))
        
        return {
            "file_path": file_path,
            "duration": duration,
            "sample_rate": sr,
            "channels": channels,
            "samples": len(audio),
            "rms": float(rms),
            "peak": float(peak),
            "dynamic_range_db": float(dynamic_range)
        }
        
    except Exception as e:
        logger.error(f"Error getting audio info: {e}")
        return {"error": str(e)}

def compare_audio_info(file1: str, file2: str) -> dict:
    """
    Compare two audio files and return the difference in key metrics.
    Args:
        file1: Path to first audio file (original)
        file2: Path to second audio file (processed)
    Returns:
        Dictionary with differences in duration, rms, peak, dynamic range, sample_rate, channels
    """
    info1 = get_audio_info(file1)
    info2 = get_audio_info(file2)
    if "error" in info1 or "error" in info2:
        return {"error": f"{info1.get('error', '')} {info2.get('error', '')}"}
    diff = {}
    for key in ["duration", "sample_rate", "channels", "rms", "peak", "dynamic_range_db"]:
        diff[key] = {
            "original": info1[key],
            "processed": info2[key],
            "diff": info2[key] - info1[key] if isinstance(info1[key], (int, float)) else None
        }
    return diff

def batch_process_files(input_dir: str, output_dir: str, process_func, **kwargs) -> dict:
    """
    Batch process multiple audio files
    Args:
        input_dir: Input directory
        output_dir: Output directory
        process_func: Function to process each file
        **kwargs: Additional arguments for process_func
    Returns:
        Dictionary with processing results
    """
    try:
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Get audio files
        audio_extensions = ['.wav', '.mp3', '.flac']
        audio_files = []
        
        for file in os.listdir(input_dir):
            if any(file.lower().endswith(ext) for ext in audio_extensions):
                audio_files.append(os.path.join(input_dir, file))
        
        if not audio_files:
            return {"error": "No audio files found"}
        
        results = {}
        
        for i, input_file in enumerate(audio_files):
            try:
                print(f"Processing {i+1}/{len(audio_files)}: {os.path.basename(input_file)}")
                
                # Load audio
                audio, sr = load_audio(input_file)
                
                if audio is None:
                    results[input_file] = {"error": "Failed to load"}
                    continue
                
                # Process audio
                processed_audio = process_func(audio, **kwargs)
                
                # Generate output path
                base_name = os.path.splitext(os.path.basename(input_file))[0]
                output_file = os.path.join(output_dir, f"{base_name}_processed.wav")
                
                # Save processed audio
                if save_audio(processed_audio, output_file, sr):
                    results[input_file] = {"output": output_file, "status": "success"}
                else:
                    results[input_file] = {"error": "Failed to save"}
                
            except Exception as e:
                logger.error(f"Error processing {input_file}: {e}")
                results[input_file] = {"error": str(e)}
        
        return results
        
    except Exception as e:
        logger.error(f"Error in batch processing: {e}")
        return {"error": str(e)}
