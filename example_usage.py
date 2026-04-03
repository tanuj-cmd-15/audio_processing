#!/usr/bin/env python3
"""
Example script demonstrating how to use the deepfake detection dataset
"""

import json
import os
from collections import Counter
import librosa
import numpy as np


def load_metadata(dataset_dir='deepfake_detection_dataset'):
    """Load all metadata from the dataset"""
    print("📂 Loading metadata...")
    
    combined_path = os.path.join(dataset_dir, 'combined_metadata.json')
    
    with open(combined_path, 'r') as f:
        data = json.load(f)
    
    return data


def print_dataset_overview(data):
    """Print overview of the dataset"""
    print("\n" + "="*70)
    print("📊 DATASET OVERVIEW")
    print("="*70)
    
    stats = data['statistics']
    print(f"\nTotal files: {stats['total_files']}")
    print(f"Sample rate: {stats['sample_rate']} Hz")
    print(f"Max duration: {stats['max_duration']} seconds")
    
    for split in ['train', 'dev', 'eval']:
        split_data = data[split]
        print(f"\n{split.upper()}: {len(split_data)} files")


def analyze_distribution(data):
    """Analyze data distribution"""
    print("\n" + "="*70)
    print("📈 DATA DISTRIBUTION")
    print("="*70)
    
    for split in ['train', 'dev', 'eval']:
        split_data = data[split]
        
        print(f"\n{split.upper()}:")
        
        # Gender distribution
        gender_counts = Counter(x['gender'] for x in split_data)
        print(f"  Gender: {dict(gender_counts)}")
        
        # Source type distribution
        source_counts = Counter(x['source_type'] for x in split_data)
        print(f"  Source: {dict(source_counts)}")
        
        # Duration statistics
        durations = [x['duration'] for x in split_data]
        print(f"  Duration: min={min(durations):.2f}s, "
              f"max={max(durations):.2f}s, "
              f"mean={np.mean(durations):.2f}s")
        
        # AI models (if any)
        ai_samples = [x for x in split_data if x['source_type'] != 'real']
        if ai_samples:
            model_counts = Counter(x['speaker_or_model'] for x in ai_samples)
            print(f"  AI Models: {len(model_counts)} unique")
            for model, count in model_counts.most_common(5):
                print(f"    - {model}: {count} files")


def load_audio_sample(data, dataset_dir='deepfake_detection_dataset', split='train', index=0):
    """Load and display info about a sample audio file"""
    print("\n" + "="*70)
    print("🎵 SAMPLE AUDIO FILE")
    print("="*70)
    
    split_data = data[split]
    sample = split_data[index]
    
    print(f"\nMetadata:")
    print(f"  Filename: {sample['filename']}")
    print(f"  File ID: {sample['file_id']}")
    print(f"  Split: {sample['split']}")
    print(f"  Gender: {sample['gender']}")
    print(f"  Source: {sample['source_type']}")
    print(f"  Model/Speaker: {sample['speaker_or_model']}")
    print(f"  Duration: {sample['duration']:.2f}s")
    print(f"  File size: {sample['file_size'] / 1024:.2f} KB")
    
    # Construct file path
    if sample['source_type'] == 'real':
        subdir = 'real_audio'
    else:
        subdir = 'AI_generated_audio'
    
    audio_path = os.path.join(dataset_dir, split, subdir, sample['filename'])
    
    if os.path.exists(audio_path):
        print(f"\n  Loading audio from: {audio_path}")
        
        # Load audio
        audio, sr = librosa.load(audio_path, sr=None)
        
        print(f"\nAudio properties:")
        print(f"  Sample rate: {sr} Hz")
        print(f"  Duration: {len(audio) / sr:.2f}s")
        print(f"  Samples: {len(audio)}")
        print(f"  Min amplitude: {audio.min():.4f}")
        print(f"  Max amplitude: {audio.max():.4f}")
        print(f"  Mean amplitude: {audio.mean():.4f}")
        
        return audio, sr
    else:
        print(f"\n  ⚠ Audio file not found: {audio_path}")
        return None, None


def filter_examples(data):
    """Show examples of filtering the dataset"""
    print("\n" + "="*70)
    print("🔍 FILTERING EXAMPLES")
    print("="*70)
    
    train_data = data['train']
    
    # Filter by gender
    male_samples = [x for x in train_data if x['gender'] == 'male']
    female_samples = [x for x in train_data if x['gender'] == 'female']
    print(f"\nBy gender:")
    print(f"  Male: {len(male_samples)} files")
    print(f"  Female: {len(female_samples)} files")
    
    # Filter by source type
    real_samples = [x for x in train_data if x['source_type'] == 'real']
    ai_samples = [x for x in train_data if x['source_type'] in ['ai_tts', 'voice_clone']]
    print(f"\nBy source:")
    print(f"  Real: {len(real_samples)} files")
    print(f"  AI-generated: {len(ai_samples)} files")
    
    # Filter by duration
    short_samples = [x for x in train_data if x['duration'] < 5.0]
    medium_samples = [x for x in train_data if 5.0 <= x['duration'] < 10.0]
    long_samples = [x for x in train_data if x['duration'] >= 10.0]
    print(f"\nBy duration:")
    print(f"  Short (<5s): {len(short_samples)} files")
    print(f"  Medium (5-10s): {len(medium_samples)} files")
    print(f"  Long (≥10s): {len(long_samples)} files")
    
    # Filter by specific AI model
    azure_samples = [x for x in train_data if 'azure' in x.get('speaker_or_model', '').lower()]
    coqui_samples = [x for x in train_data if 'coqui' in x.get('speaker_or_model', '').lower()]
    print(f"\nBy AI model:")
    print(f"  Azure TTS: {len(azure_samples)} files")
    print(f"  Coqui TTS: {len(coqui_samples)} files")


def create_balanced_subset(data, split='train', n_samples=100):
    """Create a balanced subset of the data"""
    print("\n" + "="*70)
    print("⚖️ CREATING BALANCED SUBSET")
    print("="*70)
    
    split_data = data[split]
    
    # Separate by source type and gender
    real_male = [x for x in split_data if x['source_type'] == 'real' and x['gender'] == 'male']
    real_female = [x for x in split_data if x['source_type'] == 'real' and x['gender'] == 'female']
    ai_male = [x for x in split_data if x['source_type'] != 'real' and x['gender'] == 'male']
    ai_female = [x for x in split_data if x['source_type'] != 'real' and x['gender'] == 'female']
    
    # Sample equally from each category
    import random
    samples_per_category = n_samples // 4
    
    subset = []
    subset.extend(random.sample(real_male, min(samples_per_category, len(real_male))))
    subset.extend(random.sample(real_female, min(samples_per_category, len(real_female))))
    subset.extend(random.sample(ai_male, min(samples_per_category, len(ai_male))))
    subset.extend(random.sample(ai_female, min(samples_per_category, len(ai_female))))
    
    print(f"\nCreated balanced subset with {len(subset)} samples:")
    print(f"  Real Male: {len([x for x in subset if x['source_type'] == 'real' and x['gender'] == 'male'])}")
    print(f"  Real Female: {len([x for x in subset if x['source_type'] == 'real' and x['gender'] == 'female'])}")
    print(f"  AI Male: {len([x for x in subset if x['source_type'] != 'real' and x['gender'] == 'male'])}")
    print(f"  AI Female: {len([x for x in subset if x['source_type'] != 'real' and x['gender'] == 'female'])}")
    
    return subset


def main():
    """Main function"""
    dataset_dir = 'deepfake_detection_dataset'
    
    # Check if dataset exists
    if not os.path.exists(dataset_dir):
        print(f"❌ Dataset not found: {dataset_dir}")
        print("Please run create_deepfake_dataset.py first to create the dataset.")
        return
    
    # Load metadata
    data = load_metadata(dataset_dir)
    
    # Print overview
    print_dataset_overview(data)
    
    # Analyze distribution
    analyze_distribution(data)
    
    # Show filtering examples
    filter_examples(data)
    
    # Create balanced subset
    balanced_subset = create_balanced_subset(data, split='train', n_samples=100)
    
    # Load a sample audio file
    if data['train']:
        load_audio_sample(data, dataset_dir, split='train', index=0)
    
    print("\n" + "="*70)
    print("✅ Example completed!")
    print("="*70)
    print("\nNext steps:")
    print("1. Use this data to train a deepfake detection model")
    print("2. Extract features (MFCCs, mel-spectrograms, etc.)")
    print("3. Build a classifier (CNN, RNN, Transformer, etc.)")
    print("4. Evaluate on the dev and eval splits")


if __name__ == "__main__":
    main()
