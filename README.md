# Audio Deepfake Detection Dataset Builder

A comprehensive toolkit for creating, validating, and using audio deepfake detection datasets. This tool processes real and AI-generated audio files into a standardized format suitable for training machine learning models.

## Features

✅ **Automatic Audio Processing**
- Converts all audio to WAV format (22kHz, mono, 16-bit PCM)
- Filters files by duration (≤ 12 seconds)
- Removes silence from beginning and end of audio
- Removes corrupt or unreadable files
- Normalizes audio to prevent clipping

✅ **Intelligent Organization**
- Automatic gender detection from folder names
- AI model detection (Azure, Coqui, ElevenLabs, etc.)
- Disjoint train/dev/eval splits (60%/15%/25% target)
- Speakers in train never appear in dev/eval
- AI models in train never appear in dev/eval
- Standardized filename convention

✅ **Balanced Datasets**
- Dataset1: 60% real / 40% AI-generated
- Dataset2: 40% real / 60% AI-generated
- Configurable real/AI ratios

✅ **Comprehensive Metadata**
- JSON metadata for each split
- Detailed file information (duration, size, source, etc.)
- Easy integration with ML frameworks

✅ **Quality Assurance**
- Built-in validation script
- Checks for file integrity and consistency
- Verifies naming conventions and metadata

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

For full audio format support, install ffmpeg:
```bash
# Windows
choco install ffmpeg

# Linux
sudo apt-get install ffmpeg

# Mac
brew install ffmpeg
```

### 2. Organize Source Audio

Place your audio files in these folders:
```
workspace/
├── real recordings/      # Real human recordings
├── AI Genrated audio/    # AI-generated TTS audio
└── voice clone/          # Voice cloning audio (optional)
```

### 3. Create Balanced Datasets

```bash
python create_balanced_datasets.py
```

This creates two datasets:
- `dataset1/`: 60% real, 40% AI-generated
- `dataset2/`: 40% real, 60% AI-generated

### 4. Validate Dataset

```bash
python validate_dataset.py dataset1
python validate_dataset.py dataset2
```

### 5. Use the Dataset

```bash
python example_usage.py
```

## File Naming Convention

All audio files follow this standardized format:

```
{file_id}_{split}_{source_type}_{gender}_{identifier}.wav
```

### Examples

```
10001_train_real_male_spk_001.wav
10002_train_AI_female_azure_aarohi.wav
15234_dev_real_male_spk_022.wav
20145_eval_AI_female_coqui_xtts.wav
```

### Components

- **file_id**: Unique 5-digit identifier (10001, 10002, ...)
- **split**: `train`, `dev`, or `eval`
- **source_type**: `real`, `AI`, or `voice_clone`
- **gender**: `male` or `female`
- **identifier**: Speaker ID (e.g., `spk_001`) or model name (e.g., `azure_aarohi`)

## Dataset Structure

```
dataset1/  (60% real, 40% AI)
├── train/
│   ├── real_audio/
│   │   └── *.wav
│   ├── AI_generated_audio/
│   │   └── *.wav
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

dataset2/  (40% real, 60% AI)
└── (same structure as dataset1)
```

## Metadata Format

Each metadata entry contains (simplified format):

```json
{
  "filename": "10001_train_real_male_spk_001.wav",
  "file_id": 10001,
  "source_type": "real",
  "gender": "male",
  "speaker_or_model": "spk_001",
  "duration": 8.45
}
```

Combined metadata includes distribution statistics and speaker/model counts by gender.

## Supported AI Models

The toolkit automatically detects these AI models:

### Commercial TTS
- Azure TTS (Aarohi, Manohar)
- ElevenLabs
- Sarvam AI
- Camb.AI

### Open Source
- Coqui TTS (XTTS, XTTS-VC)
- Meta MMS
- Indic TTS
- Google TTS
- Edge TTS
- Notebook LM

### Voice Cloning
- Generic voice cloning detection

## Configuration

Edit `create_balanced_datasets.py` to customize:

```python
# Audio settings
TARGET_SR = 22000          # Sample rate (Hz)
MAX_DURATION = 12.0        # Max duration (seconds)

# Split ratios (target, may vary for disjoint splits)
TRAIN_RATIO = 0.60         # 60% training
DEV_RATIO = 0.15           # 15% development
EVAL_RATIO = 0.25          # 25% evaluation

# Dataset configurations
DATASET_CONFIGS = [
    {"name": "dataset1", "real_ratio": 0.60, "ai_ratio": 0.40},
    {"name": "dataset2", "real_ratio": 0.40, "ai_ratio": 0.60}
]
```

## Usage Examples

### Load Metadata

```python
import json

with open('deepfake_detection_dataset/combined_metadata.json', 'r') as f:
    data = json.load(f)
    train_data = data['train']
    dev_data = data['dev']
    eval_data = data['eval']
```

### Filter Data

```python
# Get all male samples
male_samples = [x for x in train_data if x['gender'] == 'male']

# Get all real audio
real_samples = [x for x in train_data if x['source_type'] == 'real']

# Get specific AI model
azure_samples = [x for x in train_data if 'azure' in x['speaker_or_model']]
```

### Load Audio

```python
import librosa

audio, sr = librosa.load('path/to/audio.wav', sr=22000)
```

### Create PyTorch Dataset

```python
from torch.utils.data import Dataset

class DeepfakeDataset(Dataset):
    def __init__(self, metadata, root_dir):
        self.metadata = metadata
        self.root_dir = root_dir
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        entry = self.metadata[idx]
        # Load audio and create label
        # ...
        return audio, label
```

## Scripts

### create_balanced_datasets.py
Main script for creating balanced datasets with disjoint splits. Processes all source audio files, ensures speakers and AI models don't overlap between splits, and generates two dataset configurations.

### create_deepfake_dataset.py
Legacy script for basic dataset creation (kept for reference).

### validate_dataset.py
Validates the created dataset for integrity, consistency, and correctness. Checks directory structure, metadata, filenames, and audio files.

### example_usage.py
Demonstrates how to load and use the dataset. Shows filtering, analysis, and data loading examples.

### view_statistics.py
Displays detailed statistics about the created datasets.

## Validation

The validation script checks:

- ✅ Directory structure completeness
- ✅ Metadata file existence and format
- ✅ Filename naming convention compliance
- ✅ Audio file integrity (sample check)
- ✅ Duration and sample rate consistency
- ✅ File ID uniqueness

## Troubleshooting

### "Required libraries not found"
```bash
pip install librosa soundfile numpy pydub
```

### "Cannot decode audio file"
Install ffmpeg for format support (see Quick Start)

### "Unknown gender for folder"
Ensure folder names contain gender keywords:
- Male: "male", "manohar", "man"
- Female: "female", "aarohi", "woman"

### "Too many files skipped"
Check that:
- Files are not corrupt
- Files are ≤ 12 seconds
- Files are in supported formats (.wav, .mp3, .flac, .ogg, .m4a)

## Documentation

- **DATASET_STRUCTURE.md**: Detailed dataset structure and format documentation
- **USAGE_GUIDE.md**: Comprehensive usage guide with examples
- **requirements.txt**: Python package dependencies

## Best Practices

1. **Backup Original Data**: Keep copies of source audio files
2. **Verify Source Quality**: Ensure source audio is high quality
3. **Check Console Output**: Review gender and model detection
4. **Run Validation**: Always validate after dataset creation
5. **Balance Dataset**: Ensure balanced representation across categories

## Performance

Processing speed depends on:
- Number of audio files
- Audio file sizes and formats
- CPU performance
- Disk I/O speed

Typical processing: ~100-500 files per minute

## Key Features

### Disjoint Splits
- Speakers in training set never appear in dev or eval sets
- AI models in training set never appear in dev or eval sets
- Ensures true generalization testing

### AI Model Allocation
- Train: 60% of AI models (minimum 4 models)
- Dev: Exactly 2 AI models (unseen)
- Eval: Remaining AI models (unseen)
- Train guaranteed to have most files

### Audio Processing
- 22kHz sample rate for better quality
- Silence trimming from start and end
- Duration filtering (≤12 seconds)
- Format standardization to WAV

## Requirements

- Python 3.7+
- librosa >= 0.10.0
- soundfile >= 0.12.0
- numpy >= 1.24.0
- pydub >= 0.25.0
- ffmpeg (for format support)

## License

This toolkit is provided as-is. Please respect the licenses of the source audio data.

## Contributing

To add support for new AI models, edit the `SourceTypeDetector.extract_model_name()` method in `create_deepfake_dataset.py`.

## Support

For issues:
1. Check the troubleshooting section
2. Review validation output
3. Check console logs during creation

## Citation

If you use this toolkit or the generated dataset in your research, please cite appropriately.

---

**Created for audio deepfake detection research and development**
