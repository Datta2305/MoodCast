#!/usr/bin/env python3
"""
Setup script for Emotion-Aware Podcast Recommender
This script will prepare everything needed to run the app with full functionality.
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 8):
        logger.error("Python 3.8 or higher is required!")
        return False
    logger.info(f"✅ Python version {sys.version_info.major}.{sys.version_info.minor} is compatible")
    return True

def install_requirements():
    """Install required packages."""
    try:
        logger.info("📦 Installing required packages...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        logger.info("✅ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"❌ Failed to install packages: {e}")
        return False

def create_directories():
    """Create necessary directories."""
    try:
        directories = ['models', 'data', 'logs']
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
        logger.info("✅ Directories created successfully!")
        return True
    except Exception as e:
        logger.error(f"❌ Failed to create directories: {e}")
        return False

def setup_pretrained_model():
    """Setup pre-trained emotion detection model."""
    try:
        logger.info("🤖 Setting up pre-trained emotion detection model...")
        
        # Import and run the model setup
        from download_pretrained_model import download_pretrained_model
        success = download_pretrained_model()
        
        if success:
            logger.info("✅ Pre-trained model setup complete!")
        else:
            logger.warning("⚠️ Pre-trained model setup failed, but app will work in demo mode")
        
        return True
    except Exception as e:
        logger.error(f"❌ Failed to setup pre-trained model: {e}")
        return False

def create_env_template():
    """Create .env template file."""
    try:
        env_template = """# Spotify API Credentials
# Get these from: https://developer.spotify.com/dashboard
SPOTIFY_CLIENT_ID=52953d60bf1a4d04aedcb1a70bf559f6
SPOTIFY_CLIENT_SECRET=db40adbb2447490f8dd06132791e7fc7

# Redirect URI - MUST match what you set in your Spotify app settings
SPOTIFY_REDIRECT_URI=http://127.0.0.1:5000/callback

# Optional: Other API keys
# OPENAI_API_KEY=your_openai_key_here
"""
        
        env_file = Path('.env')
        if not env_file.exists():
            with open(env_file, 'w') as f:
                f.write(env_template)
            logger.info("✅ Created .env template file")
            logger.info("📝 Please edit .env file with your Spotify API credentials")
        else:
            logger.info("✅ .env file already exists")
        
        return True
    except Exception as e:
        logger.error(f"❌ Failed to create .env template: {e}")
        return False

def test_components():
    """Test if all components are working."""
    try:
        logger.info("🧪 Testing components...")
        
        # Test imports
        import cv2
        import numpy as np
        import streamlit as st
        import pyttsx3
        
        logger.info("✅ All core components imported successfully!")
        
        # Test camera access
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            logger.info("✅ Camera access working")
            cap.release()
        else:
            logger.warning("⚠️ Camera access not available")
        
        # Test voice assistant
        try:
            voice = pyttsx3.init()
            logger.info("✅ Voice assistant working")
        except Exception as e:
            logger.warning(f"⚠️ Voice assistant not available: {e}")
        
        return True
    except Exception as e:
        logger.error(f"❌ Component test failed: {e}")
        return False

def main():
    """Main setup function."""
    logger.info("🚀 Starting Emotion-Aware Podcast Recommender Setup...")
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Create directories
    if not create_directories():
        return False
    
    # Install requirements
    if not install_requirements():
        return False
    
    # Setup pre-trained model
    setup_pretrained_model()
    
    # Create .env template
    if not create_env_template():
        return False
    
    # Test components
    if not test_components():
        return False
    
    logger.info("🎉 Setup completed successfully!")
    logger.info("")
    logger.info("📋 Next steps:")
    logger.info("1. Edit .env file with your Spotify API credentials")
    logger.info("2. Run: streamlit run app.py")
    logger.info("3. Enjoy your emotion-aware podcast recommender!")
    logger.info("")
    logger.info("🔧 If you encounter issues:")
    logger.info("- Check that your camera is working")
    logger.info("- Ensure Spotify API credentials are correct")
    logger.info("- Make sure all packages are installed")
    
    return True

if __name__ == "__main__":
    success = main()
    if not success:
        sys.exit(1)
