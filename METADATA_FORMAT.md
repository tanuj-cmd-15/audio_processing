# Metadata Format Documentation

## Overview

The dataset uses a simplified metadata format with:
- **Individual split files**: Minimal per-file information
- **Combined metadata**: Distribution statistics only (no individual files)
- **Sample rate**: 22kHz
- **No duplicates**: Removed redundant fields

## Individual Split Metadata Files

### Location
- `train/train_metadata.json`
- `dev/dev_metadata.json`
- `eval/eval_metadata.json`

### Format

Each file contains an array of objects with minimal fields:

```json
[
  {
    "filename": "10001_train_real_male_spk_001.wav",
    "file_id": 10001,
    "source_type": "real",
    "gender": "male",
    "speaker_or_model": "spk_001",
    "duration": 8.45
  },
  {
    "filename": "10002_train_AI_female_azure_aarohi.wav",
    "file_id": 10002,
    "source_type": "AI",
    "gender": "female",
    "speaker_or_model": "azure_aarohi",
    "duration": 7.23
  }
]
```

### Fields Explanation

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `filename` | string | Audio filename | `10001_train_real_male_spk_001.wav` |
| `file_id` | integer | Unique file ID | `10001` |
| `source_type` | string | Source category | `real`, `AI`, `voice_clone` |
| `gender` | string | Speaker gender | `male`, `female` |
| `speaker_or_model` | string | Speaker ID or AI model name | `spk_001`, `azure_aarohi` |
| `duration` | float | Audio duration in seconds | `8.45` |

### Removed Fields (from previous version)

These fields were removed to simplify metadata:
- ❌ `original_path` - Not needed for training
- ❌ `source_code` - Duplicate of `source_type`
- ❌ `speaker_id` - Duplicate of `speaker_or_model`
- ❌ `split` - Already known from file location
- ❌ `file_size` - Can be calculated if needed
- ❌ `sample_rate` - Same for all files (22kHz)
- ❌ `silence_trimmed` - Same for all files (true)

## Combined Metadata File

### Location
- `combined_metadata.json` (in dataset root)

### Format

Contains **distribution statistics only**, not individual files:

```json
{
  "dataset_name": "dataset1",
  "sample_rate": 22000,
  "max_duration": 12.0,
  "silence_trimmed": true,
  "disjoint_splits": true,
  "configuration": {
    "real_ratio": 0.6,
    "ai_ratio": 0.4,
    "target_train_ratio": 0.7,
    "target_dev_ratio": 0.1,
    "target_eval_ratio": 0.2
  },
  "splits": {
    "train": {
      "total_files": 17234,
      "total_duration_hours": 43.5,
      "gender": {
        "male": 8617,
        "female": 8617
      },
      "source": {
        "real": 10340,
        "AI": 6894,
        "voice_clone": 0
      },
      "speakers": {
        "male_speakers": 58,
        "female_speakers": 47,
        "total_speakers": 105
      },
      "models_used": {
        "azure_aarohi": 2500,
        "azure_manohar": 2400,
        "coqui_xtts": 1994
      },
      "models_by_gender": {
        "male": {
          "azure_manohar": 2400,
          "coqui_xtts": 994
        },
        "female": {
          "azure_aarohi": 2500,
          "coqui_xtts": 1000
        }
      },
      "duration": {
        "min": 0.5,
        "max": 12.0,
        "mean": 9.1
      }
    },
    "dev": {
      "total_files": 3012,
      "total_duration_hours": 7.6,
      "gender": {
        "male": 1506,
        "female": 1506
      },
      "source": {
        "real": 1807,
        "AI": 1205,
        "voice_clone": 0
      },
      "speakers": {
        "male_speakers": 12,
        "female_speakers": 10,
        "total_speakers": 22
      },
      "models_used": {
        "meta_mms": 800,
        "elevenlabs": 405
      },
      "models_by_gender": {
        "male": {
          "meta_mms": 400,
          "elevenlabs": 205
        },
        "female": {
          "meta_mms": 400,
          "elevenlabs": 200
        }
      },
      "duration": {
        "min": 0.6,
        "max": 11.8,
        "mean": 9.0
      }
    },
    "eval": {
      "total_files": 4754,
      "total_duration_hours": 12.0,
      "gender": {
        "male": 2377,
        "female": 2377
      },
      "source": {
        "real": 2852,
        "AI": 1902,
        "voice_clone": 0
      },
      "speakers": {
        "male_speakers": 13,
        "female_speakers": 10,
        "total_speakers": 23
      },
      "models_used": {
        "sarvam_ai": 1902
      },
      "models_by_gender": {
        "male": {
          "sarvam_ai": 951
        },
        "female": {
          "sarvam_ai": 951
        }
      },
      "duration": {
        "min": 0.5,
        "max": 11.9,
        "mean": 9.1
      }
    }
  },
  "total": {
    "files": 25000,
    "duration_hours": 63.1
  }
}
```

### Combined Metadata Fields

#### Top Level
| Field | Type | Description |
|-------|------|-------------|
| `dataset_name` | string | Dataset identifier |
| `sample_rate` | integer | Audio sample rate (22000 Hz) |
| `max_duration` | float | Maximum audio duration (12.0 seconds) |
| `silence_trimmed` | boolean | Whether silence was trimmed |
| `disjoint_splits` | boolean | Whether splits are speaker/model disjoint |

#### Configuration
| Field | Type | Description |
|-------|------|-------------|
| `real_ratio` | float | Target ratio of real audio (0.6 = 60%) |
| `ai_ratio` | float | Target ratio of AI audio (0.4 = 40%) |
| `target_train_ratio` | float | Target train split ratio (0.7 = 70%) |
| `target_dev_ratio` | float | Target dev split ratio (0.1 = 10%) |
| `target_eval_ratio` | float | Target eval split ratio (0.2 = 20%) |

#### Splits (for each: train, dev, eval)
| Field | Type | Description |
|-------|------|-------------|
| `total_files` | integer | Number of files in split |
| `total_duration_hours` | float | Total audio duration in hours |
| `gender.male` | integer | Number of male samples |
| `gender.female` | integer | Number of female samples |
| `source.real` | integer | Number of real audio files |
| `source.AI` | integer | Number of AI-generated files |
| `source.voice_clone` | integer | Number of voice clone files |
| `speakers.male_speakers` | integer | Number of unique male speakers (real audio) |
| `speakers.female_speakers` | integer | Number of unique female speakers (real audio) |
| `speakers.total_speakers` | integer | Total unique speakers (real audio) |
| `models_used` | object | AI models and their file counts |
| `models_by_gender.male` | object | AI models used for male voices |
| `models_by_gender.female` | object | AI models used for female voices |
| `duration.min` | float | Minimum duration in seconds |
| `duration.max` | float | Maximum duration in seconds |
| `duration.mean` | float | Average duration in seconds |

#### Total
| Field | Type | Description |
|-------|------|-------------|
| `files` | integer | Total files across all splits |
| `duration_hours` | float | Total duration across all splits |

## Usage Examples

### Load Individual Split Metadata

```python
import json

# Load train metadata
with open('dataset1/train/train_metadata.json', 'r') as f:
    train_data = json.load(f)

# Access individual files
for entry in train_data:
    print(f"{entry['filename']}: {entry['duration']}s, {entry['gender']}, {entry['source_type']}")
```

### Load Combined Metadata (Statistics)

```python
import json

# Load combined metadata
with open('dataset1/combined_metadata.json', 'r') as f:
    metadata = json.load(f)

# Access statistics
print(f"Dataset: {metadata['dataset_name']}")
print(f"Sample rate: {metadata['sample_rate']} Hz")
print(f"Total files: {metadata['total']['files']}")
print(f"Total duration: {metadata['total']['duration_hours']} hours")

# Access split statistics
train_stats = metadata['splits']['train']
print(f"\nTrain split:")
print(f"  Files: {train_stats['total_files']}")
print(f"  Male: {train_stats['gender']['male']}")
print(f"  Female: {train_stats['gender']['female']}")
print(f"  Real: {train_stats['source']['real']}")
print(f"  AI: {train_stats['source']['AI']}")
print(f"  Male speakers: {train_stats['speakers']['male_speakers']}")
print(f"  Female speakers: {train_stats['speakers']['female_speakers']}")
print(f"  Total speakers: {train_stats['speakers']['total_speakers']}")

# Access model distribution
print(f"\nAI models in train:")
for model, count in train_stats['models_used'].items():
    print(f"  {model}: {count} files")

# Access models by gender
print(f"\nMale AI models:")
for model, count in train_stats['models_by_gender']['male'].items():
    print(f"  {model}: {count} files")

print(f"\nFemale AI models:")
for model, count in train_stats['models_by_gender']['female'].items():
    print(f"  {model}: {count} files")
```

### Filter Files by Criteria

```python
import json

# Load train metadata
with open('dataset1/train/train_metadata.json', 'r') as f:
    train_data = json.load(f)

# Filter by gender
male_files = [f for f in train_data if f['gender'] == 'male']
female_files = [f for f in train_data if f['gender'] == 'female']

# Filter by source
real_files = [f for f in train_data if f['source_type'] == 'real']
ai_files = [f for f in train_data if f['source_type'] == 'AI']

# Filter by duration
short_files = [f for f in train_data if f['duration'] < 5.0]
long_files = [f for f in train_data if f['duration'] >= 10.0]

# Filter by specific model
azure_files = [f for f in train_data if 'azure' in f['speaker_or_model']]
```

### Create PyTorch Dataset

```python
import json
import torch
from torch.utils.data import Dataset
import librosa

class DeepfakeDataset(Dataset):
    def __init__(self, metadata_path, audio_root):
        with open(metadata_path, 'r') as f:
            self.metadata = json.load(f)
        self.audio_root = audio_root
    
    def __len__(self):
        return len(self.metadata)
    
    def __getitem__(self, idx):
        entry = self.metadata[idx]
        
        # Construct audio path
        if entry['source_type'] == 'real':
            audio_path = f"{self.audio_root}/real_audio/{entry['filename']}"
        else:
            audio_path = f"{self.audio_root}/AI_generated_audio/{entry['filename']}"
        
        # Load audio
        audio, sr = librosa.load(audio_path, sr=22000)
        
        # Create label
        label = 0 if entry['source_type'] == 'real' else 1
        
        return {
            'audio': torch.FloatTensor(audio),
            'label': label,
            'filename': entry['filename'],
            'duration': entry['duration']
        }

# Usage
train_dataset = DeepfakeDataset(
    'dataset1/train/train_metadata.json',
    'dataset1/train'
)
```

## Benefits of Simplified Format

### 1. Smaller File Sizes
- Individual metadata files are 50-70% smaller
- Combined metadata is 90% smaller (no file lists)
- Faster loading and parsing

### 2. Easier to Read
- Only essential fields
- No redundant information
- Clear and concise

### 3. Better for Distribution Statistics
- Combined metadata focuses on distributions
- Easy to compare datasets
- Quick overview without loading all files

### 4. Flexible
- Can add fields to individual files if needed
- Can extend combined metadata with more statistics
- Backward compatible with simple parsers

## Comparison: Old vs New Format

### Old Individual File Entry (9 fields)
```json
{
  "filename": "10001_train_real_male_spk_001.wav",
  "file_id": 10001,
  "original_path": "real recordings/male/speaker_001/audio.wav",
  "source_type": "real",
  "source_code": "real",
  "gender": "male",
  "speaker_or_model": "spk_001",
  "speaker_id": "spk_001",
  "split": "train",
  "duration": 8.45,
  "file_size": 270400,
  "sample_rate": 16000,
  "silence_trimmed": true
}
```

### New Individual File Entry (6 fields)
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

**Reduction**: 54% fewer fields, ~60% smaller file size

### Old Combined Metadata
- Contained all individual files (huge file)
- 25,000 files = ~50-100 MB JSON file
- Slow to load and parse

### New Combined Metadata
- Contains only distributions
- ~5-10 KB JSON file
- Instant loading

**Reduction**: 99.9% smaller file size

## Technical Specifications

### Sample Rate
- **22,000 Hz (22 kHz)**
- Standard for speech processing
- Good balance between quality and file size
- Compatible with most ML frameworks

### Audio Format
- **WAV (16-bit PCM)**
- Lossless compression
- Mono channel
- Silence trimmed

### Duration
- **Maximum**: 12 seconds
- **Minimum**: 0.5 seconds (after trimming)
- **Average**: ~9 seconds

### File Naming
- **Format**: `{file_id}_{split}_{source_type}_{gender}_{identifier}.wav`
- **Example**: `10001_train_real_male_spk_001.wav`

## Summary

The new metadata format provides:
- ✅ Minimal individual file metadata (6 fields)
- ✅ Distribution-focused combined metadata
- ✅ 22kHz sample rate
- ✅ No redundant fields
- ✅ Smaller file sizes
- ✅ Faster loading
- ✅ Easier to use

Perfect for machine learning workflows and dataset distribution!
