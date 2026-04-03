# Audio Deepfake Detection Dataset

## Overview
This dataset is designed for training and evaluating audio deepfake detection models. It contains real human recordings and AI-generated audio (TTS and voice cloning) in Marathi language.

## Dataset Structure

```
deepfake_detection_dataset/
├── train/
│   ├── real_audio/
│   │   └── {file_id}_train_real_{gender}_{speaker_id}.wav
│   ├── AI_generated_audio/
│   │   └── {file_id}_train_AI_{gender}_{model_name}.wav
│   └── train_metadata.json
├── dev/
│   ├── real_audio/
│   │   └── {file_id}_dev_real_{gender}_{speaker_id}.wav
│   ├── AI_generated_audio/
│   │   └── {file_id}_dev_AI_{gender}_{model_name}.wav
│   └── dev_metadata.json
├── eval/
│   ├── real_audio/
│   │   └── {file_id}_eval_real_{gender}_{speaker_id}.wav
│   ├── AI_generated_audio/
│   │   └── {file_id}_eval_AI_{gender}_{model_name}.wav
│   └── eval_metadata.json
└── combined_metadata.json
```

## File Naming Convention

### Format Pattern
```
{file_id}_{split}_{source_type}_{gender}_{identifier}.wav
```

### Components

1. **file_id**: Unique 5-digit numeric identifier (e.g., `10001`, `10002`)
2. **split**: Dataset split
   - `train` - Training set
   - `dev` - Development/validation set
   - `eval` - Evaluation/test set
3. **source_type**: Audio source category
   - `real` - Real human recordings
   - `AI` - AI-generated audio (TTS or voice cloning)
   - `voice_clone` - Voice cloning generated audio
4. **gender**: Speaker gender
   - `male`
   - `female`
5. **identifier**: Speaker ID or model name
   - For real audio: `spk_XXX` (e.g., `spk_001`, `spk_022`)
   - For AI audio: model name (e.g., `azure_aarohi`, `coqui_xtts`, `notebook_lm`)

### Examples

#### Real Audio
```
10001_train_real_male_spk_001.wav
10002_train_real_female_spk_045.wav
15234_dev_real_male_spk_022.wav
20145_eval_real_female_spk_055.wav
```

#### AI-Generated Audio
```
10500_train_AI_male_azure_manohar.wav
10501_train_AI_female_azure_aarohi.wav
15678_dev_AI_male_coqui_xtts.wav
20789_eval_AI_female_notebook_lm.wav
```

## Audio Specifications

- **Format**: WAV (16-bit PCM)
- **Sample Rate**: 16,000 Hz (16 kHz)
- **Channels**: Mono
- **Duration**: Variable (≤ 12 seconds)
- **Language**: Marathi

## Metadata Structure

Each split has a corresponding JSON metadata file containing detailed information about each audio file.

### Metadata Fields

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
  "sample_rate": 16000
}
```

### Field Descriptions

- **filename**: Full filename with extension
- **file_id**: Unique numeric identifier
- **original_path**: Source file path before processing
- **source_type**: Category (`real`, `ai_tts`, `voice_clone`)
- **source_code**: Short code used in filename (`real`, `AI`, `voice_clone`)
- **gender**: Speaker gender (`male` or `female`)
- **speaker_or_model**: Speaker ID or AI model name
- **speaker_id**: Standardized speaker identifier
- **split**: Dataset split (`train`, `dev`, `eval`)
- **duration**: Audio duration in seconds
- **file_size**: File size in bytes
- **sample_rate**: Audio sample rate in Hz

## AI Models Included

The dataset includes audio generated from various TTS and voice cloning models:

### Commercial TTS Services
- **Azure TTS**: `azure_aarohi` (female), `azure_manohar` (male)
- **ElevenLabs**: `elevenlabs`
- **Sarvam AI**: `sarvam_ai`
- **Camb.AI**: `camb_ai`

### Open Source Models
- **Coqui TTS**: `coqui_xtts`, `coqui_xtts_vc`
- **Meta MMS**: `meta_mms`
- **Indic TTS**: `indic_tts`
- **Google TTS**: `gtts`
- **Edge TTS**: `edge_tts`
- **Notebook LM**: `notebook_lm`

### Voice Cloning
- **Voice Clone**: `voice_clone`

## Dataset Splits

The dataset is split into three sets with the following approximate ratios:

- **Train**: 70% - For training models
- **Dev**: 15% - For validation and hyperparameter tuning
- **Eval**: 15% - For final evaluation

### Split Strategy

- Files are grouped by speaker/model characteristics
- Splits are stratified by gender and source type
- Ensures balanced representation across splits

## Usage

### Loading Metadata

```python
import json

# Load train metadata
with open('deepfake_detection_dataset/train/train_metadata.json', 'r') as f:
    train_data = json.load(f)

# Load combined metadata
with open('deepfake_detection_dataset/combined_metadata.json', 'r') as f:
    all_data = json.load(f)
    train_data = all_data['train']
    dev_data = all_data['dev']
    eval_data = all_data['eval']
    stats = all_data['statistics']
```

### Loading Audio

```python
import librosa
import soundfile as sf

# Using librosa
audio, sr = librosa.load('path/to/audio.wav', sr=16000)

# Using soundfile
audio, sr = sf.read('path/to/audio.wav')
```

### Creating Labels

```python
# Binary classification (real vs fake)
def get_label(metadata_entry):
    return 0 if metadata_entry['source_type'] == 'real' else 1

# Multi-class classification (real, tts, voice_clone)
def get_multiclass_label(metadata_entry):
    label_map = {'real': 0, 'ai_tts': 1, 'voice_clone': 2}
    return label_map[metadata_entry['source_type']]
```

## Quality Assurance

The dataset creation process includes:

1. **Validation**: All audio files are validated for corruption
2. **Duration Filtering**: Only files ≤ 12 seconds are included
3. **Format Standardization**: All files converted to WAV (16-bit PCM, 16kHz, mono)
4. **Corrupt File Removal**: Files that cannot be read or contain invalid data are excluded
5. **Normalization**: Audio is normalized to prevent clipping

## File ID Ranges

File IDs are assigned sequentially starting from 10000:

- **10000-19999**: Typically train split
- **20000-29999**: Typically dev split
- **30000-39999**: Typically eval split

(Actual ranges may vary based on dataset size and split ratios)

## Citation

If you use this dataset, please cite appropriately and acknowledge the source of the audio data.

## License

Please refer to the original source data licenses for usage terms.

## Contact

For questions or issues regarding the dataset, please contact the dataset maintainer.
