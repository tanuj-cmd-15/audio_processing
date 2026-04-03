# Dataset Creation and Usage Guide

## Prerequisites

Install required Python packages:

```bash
pip install librosa soundfile numpy pydub
```

For pydub to work with various audio formats, you may also need ffmpeg:
- Windows: Download from https://ffmpeg.org/ or use `choco install ffmpeg`
- Linux: `sudo apt-get install ffmpeg`
- Mac: `brew install ffmpeg`

## Step 1: Prepare Source Audio

Organize your source audio files in the following structure:

```
workspace/
├── real recordings/          # Real human recordings
│   ├── male/
│   │   └── speaker_folders/
│   └── female/
│       └── speaker_folders/
├── AI Genrated audio/        # AI-generated TTS audio
│   ├── male/
│   │   └── model_folders/
│   └── female/
│       └── model_folders/
└── voice clone/              # Voice cloning audio (optional)
    ├── male/
    └── female/
```

The script will automatically:
- Detect gender from folder names (looks for keywords: male, female, etc.)
- Detect AI models from folder names (azure, coqui, elevenlabs, etc.)
- Group files by speaker/model characteristics

## Step 2: Run Dataset Creation

```bash
python create_deepfake_dataset.py
```

The script will:
1. Scan all source folders
2. Split files into train/dev/eval sets (70%/15%/15%)
3. Convert all audio to WAV format (16kHz, mono, 16-bit PCM)
4. Filter files by duration (only ≤ 12 seconds)
5. Remove corrupt or unreadable files
6. Generate standardized filenames
7. Create metadata JSON files

### Configuration

You can modify these settings in `create_deepfake_dataset.py`:

```python
# Audio settings
TARGET_SR = 16000          # Sample rate in Hz
MAX_DURATION = 12.0        # Maximum duration in seconds

# Output directory
OUTPUT_DIR = "deepfake_detection_dataset"

# Split ratios
TRAIN_RATIO = 0.70
DEV_RATIO = 0.15
EVAL_RATIO = 0.15
```

## Step 3: Validate Dataset

After creation, validate the dataset:

```bash
python validate_dataset.py
```

Or specify a custom dataset directory:

```bash
python validate_dataset.py path/to/dataset
```

The validation script checks:
- Directory structure
- Metadata completeness and consistency
- Filename naming convention
- Audio file integrity (sample check)
- Duration and sample rate consistency

## Step 4: Use the Dataset

### Load Metadata

```python
import json

# Load specific split
with open('deepfake_detection_dataset/train/train_metadata.json', 'r') as f:
    train_data = json.load(f)

# Load all splits
with open('deepfake_detection_dataset/combined_metadata.json', 'r') as f:
    all_data = json.load(f)
    train_data = all_data['train']
    dev_data = all_data['dev']
    eval_data = all_data['eval']
```

### Create PyTorch Dataset

```python
import torch
from torch.utils.data import Dataset, DataLoader
import librosa
import numpy as np

class DeepfakeAudioDataset(Dataset):
    def __init__(self, metadata, dataset_root, transform=None):
        self.metadata = metadata
        self.dataset_root = dataset_root
        self.transform = transform
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        entry = self.metadata[idx]
        
        # Construct file path
        split = entry['split']
        if entry['source_type'] == 'real':
            subdir = 'real_audio'
        else:
            subdir = 'AI_generated_audio'
        
        audio_path = f"{self.dataset_root}/{split}/{subdir}/{entry['filename']}"
        
        # Load audio
        audio, sr = librosa.load(audio_path, sr=16000)
        
        # Create label (0=real, 1=fake)
        label = 0 if entry['source_type'] == 'real' else 1
        
        # Apply transforms if any
        if self.transform:
            audio = self.transform(audio)
        
        return {
            'audio': torch.FloatTensor(audio),
            'label': label,
            'filename': entry['filename'],
            'duration': entry['duration']
        }

# Usage
with open('deepfake_detection_dataset/train/train_metadata.json', 'r') as f:
    train_metadata = json.load(f)

train_dataset = DeepfakeAudioDataset(
    train_metadata, 
    'deepfake_detection_dataset'
)

train_loader = DataLoader(
    train_dataset, 
    batch_size=32, 
    shuffle=True, 
    num_workers=4
)
```

### Extract Features

```python
import librosa
import numpy as np

def extract_features(audio_path):
    """Extract audio features for classification"""
    # Load audio
    audio, sr = librosa.load(audio_path, sr=16000)
    
    # Extract features
    features = {}
    
    # Mel-spectrogram
    mel_spec = librosa.feature.melspectrogram(
        y=audio, sr=sr, n_mels=128, fmax=8000
    )
    features['mel_spec'] = librosa.power_to_db(mel_spec, ref=np.max)
    
    # MFCCs
    features['mfcc'] = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=40)
    
    # Spectral features
    features['spectral_centroid'] = librosa.feature.spectral_centroid(y=audio, sr=sr)
    features['spectral_rolloff'] = librosa.feature.spectral_rolloff(y=audio, sr=sr)
    features['zero_crossing_rate'] = librosa.feature.zero_crossing_rate(audio)
    
    return features
```

### Filter by Criteria

```python
# Filter by gender
male_samples = [x for x in train_data if x['gender'] == 'male']
female_samples = [x for x in train_data if x['gender'] == 'female']

# Filter by source type
real_samples = [x for x in train_data if x['source_type'] == 'real']
ai_samples = [x for x in train_data if x['source_type'] in ['ai_tts', 'voice_clone']]

# Filter by specific AI model
azure_samples = [x for x in train_data if 'azure' in x['speaker_or_model']]

# Filter by duration
short_samples = [x for x in train_data if x['duration'] < 5.0]
long_samples = [x for x in train_data if x['duration'] >= 5.0]
```

## Dataset Statistics

After creation, you'll see statistics like:

```
📈 DATASET STATISTICS
======================================================================

TRAIN:
  Files:    5000
  Duration: 12.50 hours
  Size:     2500.00 MB
  Gender:   Male=2500, Female=2500
  Source:   Real=2500, AI=2500
  AI Models: 10 unique (azure_aarohi, azure_manohar, coqui_xtts...)

DEV:
  Files:    1000
  Duration: 2.50 hours
  Size:     500.00 MB
  Gender:   Male=500, Female=500
  Source:   Real=500, AI=500

EVAL:
  Files:    1000
  Duration: 2.50 hours
  Size:     500.00 MB
  Gender:   Male=500, Female=500
  Source:   Real=500, AI=500

TOTAL
  Files:    7000
  Duration: 17.50 hours
  Size:     3500.00 MB
```

## Troubleshooting

### Issue: "Required libraries not found"
**Solution**: Install dependencies
```bash
pip install librosa soundfile numpy pydub
```

### Issue: "Cannot decode audio file"
**Solution**: Install ffmpeg for format support
```bash
# Windows
choco install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Mac
brew install ffmpeg
```

### Issue: "Unknown gender for folder"
**Solution**: Ensure folder names contain gender keywords:
- For male: "male", "manohar", "atharva", "man", "boy"
- For female: "female", "aarohi", "harshita", "woman", "girl"

### Issue: "Too many files skipped"
**Solution**: Check that:
- Audio files are not corrupt
- Files are ≤ 12 seconds duration
- Files are in supported formats (.wav, .mp3, .flac, .ogg, .m4a)

### Issue: "Output directory exists"
**Solution**: The script will ask for confirmation. Type "yes" to overwrite.

## Best Practices

1. **Backup Original Data**: Keep a copy of your original audio files
2. **Verify Source Quality**: Ensure source audio is high quality and not corrupt
3. **Check Gender Detection**: Review console output to ensure gender is detected correctly
4. **Validate After Creation**: Always run the validation script
5. **Document Custom Models**: If using custom AI models, update the model detection logic

## Advanced Usage

### Custom Model Detection

To add detection for a new AI model, edit `create_deepfake_dataset.py`:

```python
@staticmethod
def extract_model_name(path_lower: str) -> str:
    """Extract AI model name from path"""
    # Add your custom model detection
    if 'your_model_name' in path_lower:
        return 'your_model_name'
    
    # ... existing code ...
```

### Custom Split Ratios

Modify the split ratios in the configuration:

```python
TRAIN_RATIO = 0.80  # 80% for training
DEV_RATIO = 0.10    # 10% for development
EVAL_RATIO = 0.10   # 10% for evaluation
```

### Custom Audio Processing

Modify the `AudioProcessor` class to add custom processing:

```python
# Add noise reduction
audio = nr.reduce_noise(y=audio, sr=sr)

# Add augmentation
audio = add_background_noise(audio)
```

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review the validation output for specific errors
3. Check console output during dataset creation

## References

- Librosa documentation: https://librosa.org/
- Soundfile documentation: https://pysoundfile.readthedocs.io/
- PyTorch audio: https://pytorch.org/audio/
