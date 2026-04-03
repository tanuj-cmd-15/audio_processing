# GitHub Upload Guide

## Step-by-Step Instructions

### 1. Initialize Git Repository

```bash
git init
```

### 2. Add All Files

```bash
git add .
```

This will add all Python scripts, markdown documentation, and configuration files. The `.gitignore` will automatically exclude:
- All dataset folders (dataset1/, dataset2/, etc.)
- All audio files (*.wav, *.mp3, etc.)
- Source audio folders (real recordings/, AI Genrated audio/, voice clone/)
- Python cache and temporary files

### 3. Commit Changes

```bash
git commit -m "Initial commit: Audio Deepfake Detection Dataset Builder"
```

### 4. Set Main Branch

```bash
git branch -M main
```

### 5. Add Remote Repository

```bash
git remote add origin https://github.com/tanuj-cmd-15/audio_processing.git
```

### 6. Push to GitHub

```bash
git push -u origin main
```

## What Will Be Uploaded

✅ **Python Scripts** (11 files)
- create_balanced_datasets.py
- create_deepfake_dataset.py
- validate_dataset.py
- example_usage.py
- view_statistics.py
- quick_start.py
- count_specific_folders.py
- count_unknown_models.py

✅ **Documentation** (10 files)
- README.md
- DOCUMENTATION_INDEX.md
- FINAL_CONFIGURATION.md
- DISJOINT_SPLITS_EXPLAINED.md
- AI_MODEL_ALLOCATION.md
- AUDIO_SPECIFICATIONS.md
- METADATA_FORMAT.md
- DATASET_STRUCTURE.md
- USAGE_GUIDE.md
- QUICK_REFERENCE.md

✅ **Configuration Files** (3 files)
- requirements.txt
- .gitignore
- METADATA_EXAMPLE.json

## What Will NOT Be Uploaded

❌ **Dataset Folders**
- dataset1/
- dataset2/
- deepfake_detection_dataset/
- marathi_deepfake_detection_dataset/
- audiotype_detection_dataset/

❌ **Source Audio Folders**
- real recordings/
- AI Genrated audio/
- voice clone/

❌ **Audio Files**
- All .wav, .mp3, .flac, .ogg, .m4a files

❌ **Generated Files**
- detailed_audio_analysis.json
- Python cache (__pycache__/)
- Any .log files

## Verify Before Pushing

Check what will be committed:

```bash
git status
```

Check what's being ignored:

```bash
git status --ignored
```

## Alternative: One-Line Commands

If you prefer, you can run all commands at once:

```bash
git init && git add . && git commit -m "Initial commit: Audio Deepfake Detection Dataset Builder" && git branch -M main && git remote add origin https://github.com/tanuj-cmd-15/audio_processing.git && git push -u origin main
```

## Troubleshooting

### If repository already exists on GitHub

```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### If you need to force push (use with caution)

```bash
git push -u origin main --force
```

### If remote already exists

```bash
git remote remove origin
git remote add origin https://github.com/tanuj-cmd-15/audio_processing.git
```

## After Upload

1. Visit: https://github.com/tanuj-cmd-15/audio_processing
2. Verify all files are uploaded correctly
3. Check that README.md displays properly
4. Ensure no dataset or audio files were uploaded

## Future Updates

To push future changes:

```bash
git add .
git commit -m "Description of changes"
git push
```
