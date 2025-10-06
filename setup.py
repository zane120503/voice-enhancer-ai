"""
Setup script for Voice Enhancer AI
"""

from setuptools import setup, find_packages
import os

# Read README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="voice-enhancer-ai",
    version="1.0.0",
    author="Voice Enhancer Team",
    author_email="voice.enhancer.ai@gmail.com",
    description="AI-powered voice enhancement with realtime processing",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/voice-enhancer-ai/voice-enhancer",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Sound/Audio",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=3.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
        ],
        "gui": [
            "tkinter",  # Usually included with Python
        ],
        "advanced": [
            "tensorflow>=2.8.0",
            "torch>=1.11.0",
            "torchaudio>=0.11.0",
        ],
        "web": [
            "flask>=2.0.0",
            "fastapi>=0.70.0",
            "uvicorn>=0.15.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "voice-enhancer=voice_enhancer.gui.main_window:main",
            "voice-enhancer-cli=voice_enhancer.examples.basic_usage:main",
        ],
    },
    include_package_data=True,
    package_data={
        "voice_enhancer": [
            "config.json",
            "models/*.pkl",
            "presets/*.json",
        ],
    },
    keywords=[
        "audio",
        "voice",
        "enhancement",
        "ai",
        "machine-learning",
        "realtime",
        "processing",
        "music",
        "speech",
    ],
    project_urls={
        "Bug Reports": "https://github.com/voice-enhancer-ai/voice-enhancer/issues",
        "Source": "https://github.com/voice-enhancer-ai/voice-enhancer",
        "Documentation": "https://voice-enhancer-ai.readthedocs.io",
    },
)
