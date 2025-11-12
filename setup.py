"""
Setup script for Video Shot Detector & Frame Viewer
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="video-shot-detector",
    version="1.0.0",
    author="Video Analysis Team",
    description="Professional video shot detection and frame viewer with PyQt6",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/video-shot-detector",
    packages=find_packages(),
    classifiers=[
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Video",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyQt6>=6.6.0",
        "opencv-python>=4.8.0",
        "scenedetect>=0.6.0",
        "numpy>=1.24.0",
        "Pillow>=10.0.0",
    ],
    entry_points={
        "console_scripts": [
            "video-detector=video_shot_detector_final:main",
        ],
    },
    project_urls={
        "Bug Reports": "https://github.com/yourusername/video-shot-detector/issues",
        "Documentation": "https://github.com/yourusername/video-shot-detector/blob/main/README.md",
    },
)
