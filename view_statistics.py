#!/usr/bin/env python3
"""
Quick statistics viewer for the deepfake detection dataset
"""

import json
import os
from collections import Counter
import sys


def format_duration(seconds):
    """Format duration in human-readable format"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"


def format_size(bytes_size):
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} TB"


def print_split_statistics(split_name, split_data):
    """Print detailed statistics for a split"""
    if not split_data:
        print(f"\n{split_name.upper()}: No data")
        return
    
    print(f"\n{'='*70}")
    print(f"{split_name.upper()} SPLIT")
    print('='*70)
    
    # Basic counts
    total_files = len(split_data)
    total_duration = sum(x['duration'] for x in split_data)
    total_size = sum(x['file_size'] for x in split_data)
    
    print(f"\n📊 Overview:")
    print(f"  Total files:     {total_files:,}")
    print(f"  Total duration:  {format_duration(total_duration)} ({total_duration/3600:.2f} hours)")
    print(f"  Total size:      {format_size(total_size)}")
    print(f"  Avg duration:    {total_duration/total_files:.2f}s per file")
    print(f"  Avg size:        {format_size(total_size/total_files)} per file")
    
    # Gender distribution
    print(f"\n👥 Gender Distribution:")
    gender_counts = Counter(x['gender'] for x in split_data)
    for gender, count in sorted(gender_counts.items()):
        percentage = (count / total_files) * 100
        print(f"  {gender.capitalize():<10} {count:>6,} files ({percentage:>5.1f}%)")
    
    # Source type distribution
    print(f"\n🎯 Source Type Distribution:")
    source_counts = Counter(x['source_type'] for x in split_data)
    for source, count in sorted(source_counts.items()):
        percentage = (count / total_files) * 100
        duration = sum(x['duration'] for x in split_data if x['source_type'] == source)
        print(f"  {source:<15} {count:>6,} files ({percentage:>5.1f}%) - {format_duration(duration)}")
    
    # Duration statistics
    print(f"\n⏱️  Duration Statistics:")
    durations = [x['duration'] for x in split_data]
    print(f"  Minimum:   {min(durations):.2f}s")
    print(f"  Maximum:   {max(durations):.2f}s")
    print(f"  Mean:      {sum(durations)/len(durations):.2f}s")
    print(f"  Median:    {sorted(durations)[len(durations)//2]:.2f}s")
    
    # Duration distribution
    short = len([d for d in durations if d < 3])
    medium = len([d for d in durations if 3 <= d < 6])
    long = len([d for d in durations if 6 <= d < 9])
    very_long = len([d for d in durations if d >= 9])
    
    print(f"\n  Duration ranges:")
    print(f"    < 3s:      {short:>6,} files ({short/total_files*100:>5.1f}%)")
    print(f"    3-6s:      {medium:>6,} files ({medium/total_files*100:>5.1f}%)")
    print(f"    6-9s:      {long:>6,} files ({long/total_files*100:>5.1f}%)")
    print(f"    ≥ 9s:      {very_long:>6,} files ({very_long/total_files*100:>5.1f}%)")
    
    # AI models (if any)
    ai_samples = [x for x in split_data if x['source_type'] != 'real']
    if ai_samples:
        print(f"\n🤖 AI Models:")
        model_counts = Counter(x['speaker_or_model'] for x in ai_samples)
        print(f"  Total unique models: {len(model_counts)}")
        print(f"\n  Top 10 models:")
        for i, (model, count) in enumerate(model_counts.most_common(10), 1):
            percentage = (count / len(ai_samples)) * 100
            print(f"    {i:>2}. {model:<25} {count:>5,} files ({percentage:>5.1f}%)")
    
    # Real speakers (if any)
    real_samples = [x for x in split_data if x['source_type'] == 'real']
    if real_samples:
        print(f"\n👤 Real Speakers:")
        speaker_counts = Counter(x['speaker_or_model'] for x in real_samples)
        print(f"  Total unique speakers: {len(speaker_counts)}")
        
        # Gender breakdown for real speakers
        real_male = len([x for x in real_samples if x['gender'] == 'male'])
        real_female = len([x for x in real_samples if x['gender'] == 'female'])
        print(f"  Male speakers:   {real_male:>6,} files")
        print(f"  Female speakers: {real_female:>6,} files")


def print_comparison(data):
    """Print comparison across splits"""
    print(f"\n{'='*70}")
    print("📈 SPLIT COMPARISON")
    print('='*70)
    
    splits = ['train', 'dev', 'eval']
    
    # File counts
    print(f"\n📁 File Counts:")
    print(f"  {'Split':<10} {'Files':>10} {'Percentage':>12}")
    print(f"  {'-'*10} {'-'*10} {'-'*12}")
    
    total_files = sum(len(data[s]) for s in splits if s in data)
    for split in splits:
        if split in data:
            count = len(data[split])
            percentage = (count / total_files) * 100 if total_files > 0 else 0
            print(f"  {split.capitalize():<10} {count:>10,} {percentage:>11.1f}%")
    print(f"  {'Total':<10} {total_files:>10,} {100.0:>11.1f}%")
    
    # Duration comparison
    print(f"\n⏱️  Duration Comparison:")
    print(f"  {'Split':<10} {'Duration':>15} {'Hours':>10}")
    print(f"  {'-'*10} {'-'*15} {'-'*10}")
    
    total_duration = 0
    for split in splits:
        if split in data:
            duration = sum(x['duration'] for x in data[split])
            total_duration += duration
            print(f"  {split.capitalize():<10} {format_duration(duration):>15} {duration/3600:>9.2f}h")
    print(f"  {'Total':<10} {format_duration(total_duration):>15} {total_duration/3600:>9.2f}h")
    
    # Size comparison
    print(f"\n💾 Size Comparison:")
    print(f"  {'Split':<10} {'Size':>15}")
    print(f"  {'-'*10} {'-'*15}")
    
    total_size = 0
    for split in splits:
        if split in data:
            size = sum(x['file_size'] for x in data[split])
            total_size += size
            print(f"  {split.capitalize():<10} {format_size(size):>15}")
    print(f"  {'Total':<10} {format_size(total_size):>15}")
    
    # Balance check
    print(f"\n⚖️  Balance Check:")
    for split in splits:
        if split in data:
            split_data = data[split]
            real_count = len([x for x in split_data if x['source_type'] == 'real'])
            ai_count = len(split_data) - real_count
            male_count = len([x for x in split_data if x['gender'] == 'male'])
            female_count = len([x for x in split_data if x['gender'] == 'female'])
            
            real_pct = (real_count / len(split_data)) * 100 if split_data else 0
            male_pct = (male_count / len(split_data)) * 100 if split_data else 0
            
            print(f"\n  {split.upper()}:")
            print(f"    Real vs AI:     {real_pct:.1f}% / {100-real_pct:.1f}%")
            print(f"    Male vs Female: {male_pct:.1f}% / {100-male_pct:.1f}%")


def main():
    """Main function"""
    dataset_dir = 'deepfake_detection_dataset'
    
    if len(sys.argv) > 1:
        dataset_dir = sys.argv[1]
    
    # Check if dataset exists
    combined_path = os.path.join(dataset_dir, 'combined_metadata.json')
    
    if not os.path.exists(combined_path):
        print(f"❌ Dataset not found: {dataset_dir}")
        print(f"Looking for: {combined_path}")
        print("\nPlease run create_deepfake_dataset.py first to create the dataset.")
        return
    
    # Load metadata
    print("📂 Loading metadata...")
    with open(combined_path, 'r') as f:
        data = json.load(f)
    
    print("✅ Metadata loaded successfully!")
    
    # Print statistics for each split
    for split in ['train', 'dev', 'eval']:
        if split in data:
            print_split_statistics(split, data[split])
    
    # Print comparison
    print_comparison(data)
    
    # Print summary
    print(f"\n{'='*70}")
    print("✅ SUMMARY")
    print('='*70)
    
    stats = data.get('statistics', {})
    print(f"\nDataset: {dataset_dir}")
    print(f"Total files: {stats.get('total_files', 0):,}")
    print(f"Sample rate: {stats.get('sample_rate', 0):,} Hz")
    print(f"Max duration: {stats.get('max_duration', 0)} seconds")
    
    total_duration = sum(
        sum(x['duration'] for x in data[split])
        for split in ['train', 'dev', 'eval']
        if split in data
    )
    total_size = sum(
        sum(x['file_size'] for x in data[split])
        for split in ['train', 'dev', 'eval']
        if split in data
    )
    
    print(f"Total duration: {format_duration(total_duration)} ({total_duration/3600:.2f} hours)")
    print(f"Total size: {format_size(total_size)}")
    
    print(f"\n{'='*70}")


if __name__ == "__main__":
    main()
