#!/usr/bin/env python3
"""
Dataset Validation Script
Validates the created deepfake detection dataset for integrity and consistency
"""

import os
import json
from pathlib import Path
from collections import defaultdict
import warnings
warnings.filterwarnings('ignore')

try:
    import librosa
    import soundfile as sf
except ImportError:
    print("ERROR: Required libraries not found. Install with:")
    print("pip install librosa soundfile")
    exit(1)


class DatasetValidator:
    """Validates dataset structure and content"""
    
    def __init__(self, dataset_dir='deepfake_detection_dataset'):
        self.dataset_dir = dataset_dir
        self.errors = []
        self.warnings = []
        
    def validate_structure(self):
        """Validate directory structure"""
        print("🔍 Validating directory structure...")
        
        required_dirs = [
            'train/real_audio',
            'train/AI_generated_audio',
            'dev/real_audio',
            'dev/AI_generated_audio',
            'eval/real_audio',
            'eval/AI_generated_audio'
        ]
        
        for dir_path in required_dirs:
            full_path = os.path.join(self.dataset_dir, dir_path)
            if not os.path.exists(full_path):
                self.errors.append(f"Missing directory: {dir_path}")
            else:
                print(f"  ✓ {dir_path}")
        
        # Check metadata files
        metadata_files = [
            'train/train_metadata.json',
            'dev/dev_metadata.json',
            'eval/eval_metadata.json',
            'combined_metadata.json'
        ]
        
        for meta_file in metadata_files:
            full_path = os.path.join(self.dataset_dir, meta_file)
            if not os.path.exists(full_path):
                self.errors.append(f"Missing metadata file: {meta_file}")
            else:
                print(f"  ✓ {meta_file}")
    
    def validate_metadata(self):
        """Validate metadata files"""
        print("\n🔍 Validating metadata...")
        
        splits = ['train', 'dev', 'eval']
        all_file_ids = set()
        
        for split in splits:
            meta_path = os.path.join(self.dataset_dir, split, f'{split}_metadata.json')
            
            if not os.path.exists(meta_path):
                continue
            
            with open(meta_path, 'r') as f:
                metadata = json.load(f)
            
            print(f"\n  {split.upper()} metadata:")
            print(f"    Entries: {len(metadata)}")
            
            # Check for required fields
            required_fields = [
                'filename', 'file_id', 'source_type', 'source_code',
                'gender', 'speaker_or_model', 'split', 'duration', 'file_size'
            ]
            
            for i, entry in enumerate(metadata):
                for field in required_fields:
                    if field not in entry:
                        self.errors.append(
                            f"{split} metadata entry {i}: Missing field '{field}'"
                        )
                
                # Check file_id uniqueness
                file_id = entry.get('file_id')
                if file_id in all_file_ids:
                    self.errors.append(
                        f"Duplicate file_id: {file_id} in {split}"
                    )
                all_file_ids.add(file_id)
                
                # Validate filename format
                filename = entry.get('filename', '')
                if not filename.endswith('.wav'):
                    self.errors.append(
                        f"{split}: Invalid filename format: {filename}"
                    )
                
                # Check if file exists
                file_path = self.find_audio_file(split, filename)
                if not file_path:
                    self.errors.append(
                        f"{split}: Audio file not found: {filename}"
                    )
            
            print(f"    ✓ Validated {len(metadata)} entries")
    
    def find_audio_file(self, split, filename):
        """Find audio file in split directories"""
        search_dirs = [
            os.path.join(self.dataset_dir, split, 'real_audio'),
            os.path.join(self.dataset_dir, split, 'AI_generated_audio')
        ]
        
        for search_dir in search_dirs:
            if not os.path.exists(search_dir):
                continue
            
            file_path = os.path.join(search_dir, filename)
            if os.path.exists(file_path):
                return file_path
        
        return None
    
    def validate_audio_files(self, sample_size=10):
        """Validate audio files (sample check)"""
        print(f"\n🔍 Validating audio files (sampling {sample_size} per split)...")
        
        splits = ['train', 'dev', 'eval']
        
        for split in splits:
            meta_path = os.path.join(self.dataset_dir, split, f'{split}_metadata.json')
            
            if not os.path.exists(meta_path):
                continue
            
            with open(meta_path, 'r') as f:
                metadata = json.load(f)
            
            # Sample files
            import random
            sample = random.sample(metadata, min(sample_size, len(metadata)))
            
            print(f"\n  {split.upper()} audio files:")
            valid_count = 0
            
            for entry in sample:
                filename = entry['filename']
                file_path = self.find_audio_file(split, filename)
                
                if not file_path:
                    continue
                
                try:
                    # Try loading audio
                    audio, sr = librosa.load(file_path, sr=None)
                    duration = len(audio) / sr
                    
                    # Check sample rate
                    if sr != 16000:
                        self.warnings.append(
                            f"{split}/{filename}: Sample rate is {sr}, expected 16000"
                        )
                    
                    # Check duration matches metadata
                    meta_duration = entry.get('duration', 0)
                    if abs(duration - meta_duration) > 0.1:
                        self.warnings.append(
                            f"{split}/{filename}: Duration mismatch "
                            f"(file: {duration:.2f}s, metadata: {meta_duration:.2f}s)"
                        )
                    
                    # Check if file is readable
                    if len(audio) == 0:
                        self.errors.append(f"{split}/{filename}: Empty audio file")
                    else:
                        valid_count += 1
                    
                except Exception as e:
                    self.errors.append(
                        f"{split}/{filename}: Cannot load audio - {str(e)}"
                    )
            
            print(f"    ✓ Validated {valid_count}/{len(sample)} sampled files")
    
    def validate_naming_convention(self):
        """Validate filename naming convention"""
        print("\n🔍 Validating naming convention...")
        
        splits = ['train', 'dev', 'eval']
        
        for split in splits:
            meta_path = os.path.join(self.dataset_dir, split, f'{split}_metadata.json')
            
            if not os.path.exists(meta_path):
                continue
            
            with open(meta_path, 'r') as f:
                metadata = json.load(f)
            
            print(f"\n  {split.upper()} filenames:")
            
            for entry in metadata:
                filename = entry['filename']
                parts = filename.replace('.wav', '').split('_')
                
                # Check format: {file_id}_{split}_{source_code}_{gender}_{identifier}.wav
                if len(parts) < 5:
                    self.errors.append(
                        f"{split}/{filename}: Invalid naming format (too few parts)"
                    )
                    continue
                
                file_id_str = parts[0]
                split_name = parts[1]
                source_code = parts[2]
                gender = parts[3]
                identifier = '_'.join(parts[4:])
                
                # Validate file_id is numeric
                if not file_id_str.isdigit():
                    self.errors.append(
                        f"{split}/{filename}: file_id is not numeric"
                    )
                
                # Validate split matches
                if split_name != split:
                    self.errors.append(
                        f"{split}/{filename}: Split mismatch in filename"
                    )
                
                # Validate source_code
                if source_code not in ['real', 'AI', 'voice_clone']:
                    self.errors.append(
                        f"{split}/{filename}: Invalid source_code '{source_code}'"
                    )
                
                # Validate gender
                if gender not in ['male', 'female']:
                    self.errors.append(
                        f"{split}/{filename}: Invalid gender '{gender}'"
                    )
            
            print(f"    ✓ Checked {len(metadata)} filenames")
    
    def print_statistics(self):
        """Print dataset statistics"""
        print("\n📊 Dataset Statistics:")
        
        combined_path = os.path.join(self.dataset_dir, 'combined_metadata.json')
        
        if not os.path.exists(combined_path):
            print("  ⚠ Combined metadata not found")
            return
        
        with open(combined_path, 'r') as f:
            data = json.load(f)
        
        stats = data.get('statistics', {})
        
        print(f"\n  Total files: {stats.get('total_files', 0)}")
        print(f"  Train files: {stats.get('train_files', 0)}")
        print(f"  Dev files: {stats.get('dev_files', 0)}")
        print(f"  Eval files: {stats.get('eval_files', 0)}")
        print(f"  Sample rate: {stats.get('sample_rate', 0)} Hz")
        print(f"  Max duration: {stats.get('max_duration', 0)} seconds")
        
        # Count by source type and gender
        for split_name in ['train', 'dev', 'eval']:
            split_data = data.get(split_name, [])
            
            if not split_data:
                continue
            
            real_count = sum(1 for x in split_data if x['source_type'] == 'real')
            ai_count = len(split_data) - real_count
            
            male_count = sum(1 for x in split_data if x['gender'] == 'male')
            female_count = sum(1 for x in split_data if x['gender'] == 'female')
            
            total_duration = sum(x['duration'] for x in split_data) / 3600
            
            print(f"\n  {split_name.upper()}:")
            print(f"    Real: {real_count}, AI: {ai_count}")
            print(f"    Male: {male_count}, Female: {female_count}")
            print(f"    Duration: {total_duration:.2f} hours")
    
    def run_validation(self):
        """Run all validation checks"""
        print("="*70)
        print("🔍 DATASET VALIDATION")
        print("="*70)
        print(f"Dataset directory: {self.dataset_dir}\n")
        
        if not os.path.exists(self.dataset_dir):
            print(f"❌ Dataset directory not found: {self.dataset_dir}")
            return
        
        # Run validation checks
        self.validate_structure()
        self.validate_metadata()
        self.validate_naming_convention()
        self.validate_audio_files(sample_size=10)
        self.print_statistics()
        
        # Print results
        print("\n" + "="*70)
        print("📋 VALIDATION RESULTS")
        print("="*70)
        
        if self.errors:
            print(f"\n❌ Found {len(self.errors)} errors:")
            for error in self.errors[:20]:  # Show first 20 errors
                print(f"  • {error}")
            if len(self.errors) > 20:
                print(f"  ... and {len(self.errors) - 20} more errors")
        else:
            print("\n✅ No errors found!")
        
        if self.warnings:
            print(f"\n⚠ Found {len(self.warnings)} warnings:")
            for warning in self.warnings[:10]:  # Show first 10 warnings
                print(f"  • {warning}")
            if len(self.warnings) > 10:
                print(f"  ... and {len(self.warnings) - 10} more warnings")
        
        if not self.errors and not self.warnings:
            print("\n🎉 Dataset validation passed successfully!")
        
        print("="*70)


def main():
    """Entry point"""
    import sys
    
    dataset_dir = 'deepfake_detection_dataset'
    
    if len(sys.argv) > 1:
        dataset_dir = sys.argv[1]
    
    validator = DatasetValidator(dataset_dir)
    validator.run_validation()


if __name__ == "__main__":
    main()
