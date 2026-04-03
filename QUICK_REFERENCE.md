# Quick Reference Card

## Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install ffmpeg (for audio format support)
# Windows: choco install ffmpeg
# Linux: sudo apt-get install ffmpeg
# Mac: brew install ffmpeg
```

## Basic Commands

```bash
# Interactive guide (recommended for first-time users)
python quick_start.py

# Create dataset
python create_deepfake_dataset.py

# Validate dataset
python validate_dataset.py

# View statistics
python view_statistics.py

# Run examples
python example_usage.py
```

## File Naming Format

```
{file_id}_{split}_{source_type}_{gender}_{identifier}.wav

Examples:
10001_train_real_male_spk_001.wav
10002_train_AI_female_azure_aarohi.wav
15234_dev_real_male_spk_022.wav
```

## Source Folder Structure

```
workspace/
├── real recordings/      # Real human recordings
├── AI Genrated audio/    # AI-generated TTS
└── voice clone/          # Voice cloning (optional)
```

## Output Structure

```
deepfake_detection_dataset/
├── train/
│   ├── real_audio/
│   ├── AI_generated_audio/
│   └── train_metadata.json
├── dev/
│   ├── real_audio/
│   ├── AI_generated_audio/
│   └── dev_metadata.json
├── eval/
│   ├── real_audio/
│   ├── AI_generated_audio/
│   └── eval_metadata.json
└── combined_metadata.json
```

## Configuration (in create_deepfake_dataset.py)

```python
TARGET_SR = 16000          # Sample rate (Hz)
MAX_DURATION = 12.0        # Max duration (seconds)
OUTPUT_DIR = "deepfake_detection_dataset"
TRAIN_RATIO = 0.70         # 70% training
DEV_RATIO = 0.15           # 15% development
EVAL_RATIO = 0.15          # 15% evaluation
```

## Load Metadata (Python)

```python
import json

# Load specific split
with open('deepfake_detection_dataset/train/train_metadata.json') as f:
    train_data = json.load(f)

# Load all splits
with open('deepfake_detection_dataset/combined_metadata.json') as f:
    all_data = json.load(f)
    train = all_data['train']
    dev = all_data['dev']
    eval = all_data['eval']
```

## Load Audio (Python)

```python
import librosa

# Load audio file
audio, sr = librosa.load('path/to/audio.wav', sr=16000)

# Get duration
duration = len(audio) / sr
```

## Filter Data (Python)

```python
# By gender
male = [x for x in train_data if x['gender'] == 'male']
female = [x for x in train_data if x['gender'] == 'female']

# By source type
real = [x for x in train_data if x['source_type'] == 'real']
ai = [x for x in train_data if x['source_type'] != 'real']

# By duration
short = [x for x in train_data if x['duration'] < 5.0]
long = [x for x in train_data if x['duration'] >= 5.0]

# By AI model
azure = [x for x in train_data if 'azure' in x['speaker_or_model']]
```

## Metadata Fields

```json
{
  "filename": "10001_train_real_male_spk_001.wav",
  "file_id": 10001,
  "original_path": "real recordings/male/speaker_001/audio.wav",
  "source_type": "real",
  "source_code": "real",
  "gender": "male",
  "speaker_or_model": "spk_001",
  "split": "train",
  "duration": 8.45,
  "file_size": 270400,
  "sample_rate": 16000
}
```

## Supported AI Models

### Commercial
- Azure TTS (azure_aarohi, azure_manohar)
- ElevenLabs (elevenlabs)
- Sarvam AI (sarvam_ai)
- Camb.AI (camb_ai)

### Open Source
- Coqui TTS (coqui_xtts, coqui_xtts_vc)
- Meta MMS (meta_mms)
- Indic TTS (indic_tts)
- Google TTS (gtts)
- Edge TTS (edge_tts)
- Notebook LM (notebook_lm)

## Gender Keywords

### Male
male, manohar, atharva, man, boy

### Female
female, aarohi, harshita, woman, girl

## Common Issues

### Missing dependencies
```bash
pip install librosa soundfile numpy pydub
```

### Cannot decode audio
```bash
# Install ffmpeg
choco install ffmpeg  # Windows
```

### Unknown gender
Ensure folder names contain gender keywords

### Files skipped
- Check duration (must be ≤ 12 seconds)
- Check file integrity (not corrupt)
- Check format (WAV, MP3, FLAC, OGG, M4A)

## Validation Checks

- ✅ Directory structure
- ✅ Metadata files
- ✅ Filename format
- ✅ Audio integrity
- ✅ Sample rate (16kHz)
- ✅ File ID uniqueness

## PyTorch Dataset Example

```python
from torch.utils.data import Dataset
import librosa

class DeepfakeDataset(Dataset):
    def __init__(self, metadata, root_dir):
        self.metadata = metadata
        self.root_dir = root_dir
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        entry = self.metadata[idx]
        
        # Construct path
        split = entry['split']
        subdir = 'real_audio' if entry['source_type'] == 'real' else 'AI_generated_audio'
        path = f"{self.root_dir}/{split}/{subdir}/{entry['filename']}"
        
        # Load audio
        audio, sr = librosa.load(path, sr=16000)
        
        # Create label (0=real, 1=fake)
        label = 0 if entry['source_type'] == 'real' else 1
        
        return audio, label
```

## Feature Extraction Example

```python
import librosa
import numpy as np

def extract_features(audio_path):
    audio, sr = librosa.load(audio_path, sr=16000)
    
    # MFCCs
    mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=40)
    
    # Mel-spectrogram
    mel = librosa.feature.melspectrogram(y=audio, sr=sr, n_mels=128)
    mel_db = librosa.power_to_db(mel, ref=np.max)
    
    # Spectral features
    spectral_centroid = librosa.feature.spectral_centroid(y=audio, sr=sr)
    spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sr)
    zcr = librosa.feature.zero_crossing_rate(audio)
    
    return {
        'mfcc': mfcc,
        'mel_spectrogram': mel_db,
        'spectral_centroid': spectral_centroid,
        'spectral_rolloff': spectral_rolloff,
        'zero_crossing_rate': zcr
    }
```

## Performance Tips

- Processing speed: ~100-500 files/minute
- Use SSD for faster I/O
- Close other applications during processing
- For large datasets (>10k files), expect 30+ minutes

## Documentation Files

| File | Description |
|------|-------------|
| README.md | Main documentation |
| USAGE_GUIDE.md | Comprehensive usage guide |
| DATASET_STRUCTURE.md | Dataset format details |
| PROJECT_SUMMARY.md | Project overview |
| WORKFLOW.md | Visual workflow diagrams |
| CHANGELOG.md | Version history |
| QUICK_REFERENCE.md | This file |

## Scripts

| Script | Purpose |
|--------|---------|
| create_deepfake_dataset.py | Create dataset |
| validate_dataset.py | Validate dataset |
| example_usage.py | Usage examples |
| view_statistics.py | View statistics |
| quick_start.py | Interactive guide |

## Audio Specifications

- Format: WAV (16-bit PCM)
- Sample Rate: 16,000 Hz
- Channels: Mono
- Duration: ≤ 12 seconds
- Normalized: Yes

## Split Ratios

- Train: 70%
- Dev: 15%
- Eval: 15%

## File ID Range

- Starts at: 10000
- Increments: Sequential
- Format: 5 digits (10001, 10002, ...)

## Useful Commands

```bash
# Count files in dataset
find deepfake_detection_dataset -name "*.wav" | wc -l

# Check dataset size
du -sh deepfake_detection_dataset

# List all AI models
cat deepfake_detection_dataset/combined_metadata.json | jq '.train[].speaker_or_model' | sort -u

# Count by gender
cat deepfake_detection_dataset/train/train_metadata.json | jq '[.[] | .gender] | group_by(.) | map({gender: .[0], count: length})'
```

---

**Quick Start**: Run `python quick_start.py` for interactive guide

**Help**: Check README.md and USAGE_GUIDE.md for detailed information
