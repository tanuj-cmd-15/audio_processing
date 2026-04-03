#!/usr/bin/env python3
"""
Audio Deepfake Detection Dataset Creator
Transforms audio files into a structured dataset with standardized naming
Naming Format: {file_id}_{split}_{source_type}_{gender}_{identifier}.wav
"""

import os
import json
import shutil
import random
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

try:
    import librosa
    import soundfile as sf
    import numpy as np
    from pydub import AudioSegment
    from pydub.exceptions import CouldntDecodeError
except ImportError:
    print("ERROR: Required libraries not found. Install with:")
    print("pip install librosa soundfile numpy pydub")
    exit(1)


# Configuration
TARGET_SR = 16000  # 16kHz for speech
MAX_DURATION = 12.0  # Only include files <= 12 seconds
OUTPUT_DIR = "deepfake_detection_dataset"

# Split ratios
TRAIN_RATIO = 0.70
DEV_RATIO = 0.15
EVAL_RATIO = 0.15


class AudioProcessor:
    """Handles audio loading, validation, and conversion to WAV"""
    
    @staticmethod
    def validate_and_convert(input_path: str, output_path: str) -> Tuple[bool, float, int]:
        """
        Validate audio file, convert to WAV format, and return metadata
        Returns: (success, duration, file_size)
        """
        try:
            # Try loading with librosa first (handles most formats)
            audio, sr = librosa.load(input_path, sr=None, mono=True)
            
            # Validate audio data
            if audio is None or len(audio) == 0:
                return False, 0, 0
            
            # Check for NaN or Inf values
            if np.isnan(audio).any() or np.isinf(audio).any():
                return False, 0, 0
            
            duration = len(audio) / sr
            
            # Filter by duration (only <= 12 seconds)
            if duration > MAX_DURATION:
                return False, 0, 0
            
            # Skip very short files (< 0.3 seconds)
            if duration < 0.3:
                return False, 0, 0
            
            # Resample to target sample rate if needed
            if sr != TARGET_SR:
                audio = librosa.resample(audio, orig_sr=sr, target_sr=TARGET_SR)
            
            # Normalize audio to prevent clipping
            if np.abs(audio).max() > 0:
                audio = audio / np.abs(audio).max() * 0.95
            
            # Save as WAV
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            sf.write(output_path, audio, TARGET_SR, subtype='PCM_16')
            
            # Get file size
            file_size = os.path.getsize(output_path)
            
            return True, duration, file_size
            
        except Exception as e:
            # Try with pydub as fallback
            try:
                audio_segment = AudioSegment.from_file(input_path)
                
                # Convert to mono
                if audio_segment.channels > 1:
                    audio_segment = audio_segment.set_channels(1)
                
                # Convert to target sample rate
                audio_segment = audio_segment.set_frame_rate(TARGET_SR)
                
                duration = len(audio_segment) / 1000.0  # milliseconds to seconds
                
                # Filter by duration
                if duration > MAX_DURATION or duration < 0.3:
                    return False, 0, 0
                
                # Export as WAV
                os.makedirs(os.path.dirname(output_path), exist_ok=True)
                audio_segment.export(output_path, format='wav')
                
                file_size = os.path.getsize(output_path)
                return True, duration, file_size
                
            except Exception:
                return False, 0, 0


class GenderDetector:
    """Detects gender from folder names"""
    
    FEMALE_KEYWORDS = ['female', 'aarohi', 'harshita', 'woman', 'girl']
    MALE_KEYWORDS = ['male', 'manohar', 'atharva', 'man', 'boy']
    
    @staticmethod
    def detect_gender(path: str) -> str:
        """Detect gender from path string"""
        path_lower = path.lower()
        
        for keyword in GenderDetector.FEMALE_KEYWORDS:
            if keyword in path_lower:
                return 'female'
        
        for keyword in GenderDetector.MALE_KEYWORDS:
            if keyword in path_lower:
                return 'male'
        
        return 'unknown'


class SourceTypeDetector:
    """Detects source type and identifier from folder paths"""
    
    @staticmethod
    def detect_source_info(path: str) -> Tuple[str, str, str]:
        """
        Detect source type, code, and identifier from path
        Returns: (source_type, source_code, identifier)
        
        source_type: 'real', 'ai_tts', 'voice_clone'
        source_code: 'real', 'AI', 'voice_clone'
        identifier: speaker ID or model name
        """
        path_lower = path.lower()
        
        # Check for real recordings
        if 'real' in path_lower or 'recording' in path_lower:
            # Extract speaker ID from folder name
            folder_name = Path(path).name
            speaker_id = f"spk_{folder_name[:20]}"  # Limit length
            return 'real', 'real', speaker_id
        
        # Check for voice clone
        if 'voice' in path_lower and 'clone' in path_lower:
            return 'voice_clone', 'voice_clone', 'voice_clone'
        
        # Otherwise, it's AI-generated TTS
        # Extract model name
        model_name = SourceTypeDetector.extract_model_name(path_lower)
        return 'ai_tts', 'AI', model_name
    
    @staticmethod
    def extract_model_name(path_lower: str) -> str:
        """Extract AI model name from path"""
        # Azure TTS
        if 'aarohi' in path_lower:
            return 'azure_aarohi'
        if 'manohar' in path_lower:
            return 'azure_manohar'
        
        # Other TTS services
        if 'elevenlabs' in path_lower:
            return 'elevenlabs'
        if 'gtts' in path_lower:
            return 'gtts'
        if 'sarvam' in path_lower:
            return 'sarvam_ai'
        if 'camb' in path_lower:
            return 'camb_ai'
        if 'notebook' in path_lower and 'lm' in path_lower:
            return 'notebook_lm'
        if 'indic' in path_lower and 'tts' in path_lower:
            return 'indic_tts'
        
        # Open source models
        if 'coqui' in path_lower:
            if 'xtts' in path_lower:
                if 'vc' in path_lower:
                    return 'coqui_xtts_vc'
                return 'coqui_xtts'
            return 'coqui_tts'
        
        if 'mms' in path_lower or 'meta' in path_lower:
            return 'meta_mms'
        
        if 'edge' in path_lower and 'tts' in path_lower:
            return 'edge_tts'
        
        return 'unknown_model'


class DatasetBuilder:
    """Main class for building the dataset"""
    
    def __init__(self):
        self.train_metadata = []
        self.dev_metadata = []
        self.eval_metadata = []
        self.file_id_counter = 10000  # Start from 10000
        self.speaker_groups = defaultdict(list)  # Group files by speaker characteristics
        
    def generate_filename(self, file_id: int, split: str, source_code: str, 
                         gender: str, identifier: str) -> str:
        """
        Generate standardized filename
        Format: {file_id}_{split}_{source_type}_{gender}_{identifier}.wav
        """
        # Clean identifier (remove special characters)
        identifier_clean = identifier.replace(' ', '_').replace('-', '_')
        identifier_clean = ''.join(c for c in identifier_clean if c.isalnum() or c == '_')
        
        return f"{file_id:05d}_{split}_{source_code}_{gender}_{identifier_clean}.wav"
    
    def scan_source_folders(self) -> List[Dict]:
        """
        Scan all source folders and collect audio file information
        Returns: list of file info dictionaries
        """
        source_folders = ['real recordings', 'AI Genrated audio', 'voice clone']
        all_files = []
        
        for source_folder in source_folders:
            if not os.path.exists(source_folder):
                print(f"⚠ Warning: Source folder not found: {source_folder}")
                continue
            
            print(f"\n📂 Scanning: {source_folder}")
            folder_count = 0
            file_count = 0
            
            # Walk through all subdirectories
            for root, dirs, files in os.walk(source_folder):
                audio_files = [f for f in files if f.lower().endswith(('.wav', '.mp3', '.flac', '.ogg', '.m4a'))]
                
                if not audio_files:
                    continue
                
                folder_count += 1
                
                # Detect gender from path
                gender = GenderDetector.detect_gender(root)
                if gender == 'unknown':
                    print(f"  ⚠ Unknown gender for: {root}")
                    continue
                
                # Detect source type and identifier
                source_type, source_code, identifier = SourceTypeDetector.detect_source_info(root)
                
                # Create speaker key for grouping
                speaker_key = f"{source_type}_{gender}_{identifier}"
                
                # Add files
                for audio_file in audio_files:
                    file_path = os.path.join(root, audio_file)
                    all_files.append({
                        'path': file_path,
                        'original_filename': audio_file,
                        'gender': gender,
                        'source_type': source_type,
                        'source_code': source_code,
                        'identifier': identifier,
                        'speaker_key': speaker_key
                    })
                    file_count += 1
                
                print(f"  ✓ {Path(root).name}: {len(audio_files)} files ({gender}, {identifier})")
            
            print(f"  Total: {file_count} files from {folder_count} folders")
        
        return all_files
    
    def split_files(self, all_files: List[Dict]) -> Tuple[List, List, List]:
        """
        Split files into train/dev/eval sets
        Returns: (train_files, dev_files, eval_files)
        """
        # Group files by speaker key
        speaker_groups = defaultdict(list)
        for file_info in all_files:
            speaker_groups[file_info['speaker_key']].append(file_info)
        
        # Separate by gender and source type
        real_male = [k for k in speaker_groups.keys() if 'male' in k and 'female' not in k and 'real' in k]
        real_female = [k for k in speaker_groups.keys() if 'female' in k and 'real' in k]
        ai_male = [k for k in speaker_groups.keys() if 'male' in k and 'female' not in k and 'real' not in k]
        ai_female = [k for k in speaker_groups.keys() if 'female' in k and 'real' not in k]
        
        # Shuffle
        random.shuffle(real_male)
        random.shuffle(real_female)
        random.shuffle(ai_male)
        random.shuffle(ai_female)
        
        def split_speakers(speakers, ratios):
            """Split speaker list by ratios"""
            total = len(speakers)
            train_n = int(total * ratios[0])
            dev_n = int(total * ratios[1])
            
            return speakers[:train_n], speakers[train_n:train_n+dev_n], speakers[train_n+dev_n:]
        
        # Split each category
        rm_train, rm_dev, rm_eval = split_speakers(real_male, [TRAIN_RATIO, DEV_RATIO, EVAL_RATIO])
        rf_train, rf_dev, rf_eval = split_speakers(real_female, [TRAIN_RATIO, DEV_RATIO, EVAL_RATIO])
        am_train, am_dev, am_eval = split_speakers(ai_male, [TRAIN_RATIO, DEV_RATIO, EVAL_RATIO])
        af_train, af_dev, af_eval = split_speakers(ai_female, [TRAIN_RATIO, DEV_RATIO, EVAL_RATIO])
        
        # Combine
        train_speakers = rm_train + rf_train + am_train + af_train
        dev_speakers = rm_dev + rf_dev + am_dev + af_dev
        eval_speakers = rm_eval + rf_eval + am_eval + af_eval
        
        # Get files for each split
        train_files = [f for spk in train_speakers for f in speaker_groups[spk]]
        dev_files = [f for spk in dev_speakers for f in speaker_groups[spk]]
        eval_files = [f for spk in eval_speakers for f in speaker_groups[spk]]
        
        print(f"\n📊 Dataset Split:")
        print(f"  Train: {len(train_files)} files from {len(train_speakers)} speakers")
        print(f"  Dev:   {len(dev_files)} files from {len(dev_speakers)} speakers")
        print(f"  Eval:  {len(eval_files)} files from {len(eval_speakers)} speakers")
        
        return train_files, dev_files, eval_files
    
    def process_split(self, speakers: List[str], speaker_data: Dict, split_name: str) -> int:
        """
        Process all files for a given split
        Returns: total duration in seconds
        """
        print(f"\n🔄 Processing {split_name.upper()} split...")
        
        total_duration = 0
        processed_count = 0
        skipped_count = 0
        
        for speaker_key in speakers:
            files = speaker_data[speaker_key]
            
            # Assign speaker ID
            speaker_id = f"{self.speaker_counter:05d}"
            self.speaker_counter += 1
            
            for file_info in files:
                file_path = file_info['path']
                gender = file_info['gender']
                category = file_info['category']
                model = file_info['model']
                
                # Generate file ID
                self.file_counter[speaker_id] += 1
                file_id = f"{self.file_counter[speaker_id]:05d}"
                
                # Create output filename
                if category == 'real':
                    output_filename = f"spk_{speaker_id}_{file_id}_{gender}_real_none.wav"
                else:
                    cat_short = 'ai'  # Both tts and vc are AI-generated
                    output_filename = f"spk_{speaker_id}_{file_id}_{gender}_{cat_short}_{model}.wav"
                
                # Determine output path
                if category == 'real':
                    output_subdir = 'real_audio'
                elif category == 'tts':
                    output_subdir = 'AI_generated_audio/tts'
                else:  # vc
                    output_subdir = 'AI_generated_audio/vc'
                
                output_path = os.path.join(
                    OUTPUT_DIR,
                    split_name,
                    output_subdir,
                    gender,
                    output_filename
                )
                
                # Process audio
                success = AudioProcessor.process_audio(file_path, output_path)
                
                if success:
                    # Add to metadata
                    self.metadata.append({
                        'filename': output_filename,
                        'speaker_id': speaker_id,
                        'gender': gender,
                        'category': category,
                        'model': model,
                        'duration': TARGET_DURATION,
                        'split': split_name,
                        'relative_path': os.path.join(split_name, output_subdir, gender, output_filename)
                    })
                    
                    total_duration += TARGET_DURATION
                    processed_count += 1
                else:
                    skipped_count += 1
        
        print(f"  ✓ Processed: {processed_count} files")
        print(f"  ⚠ Skipped: {skipped_count} files")
        print(f"  ⏱ Total duration: {total_duration/3600:.2f} hours")
        
        return total_duration
    
    def process_split(self, files: List[Dict], split_name: str) -> int:
        """
        Process files for a given split
        Returns: number of successfully processed files
        """
        print(f"\n🔄 Processing {split_name.upper()} split...")
        
        processed_count = 0
        skipped_count = 0
        corrupt_count = 0
        too_long_count = 0
        
        # Determine output folder based on split
        split_dir = os.path.join(OUTPUT_DIR, split_name)
        
        for file_info in files:
            # Generate file ID
            self.file_id_counter += 1
            file_id = self.file_id_counter
            
            # Generate filename
            filename = self.generate_filename(
                file_id,
                split_name,
                file_info['source_code'],
                file_info['gender'],
                file_info['identifier']
            )
            
            # Determine output subdirectory
            if file_info['source_type'] == 'real':
                subdir = 'real_audio'
            else:
                subdir = 'AI_generated_audio'
            
            output_path = os.path.join(split_dir, subdir, filename)
            
            # Process audio
            success, duration, file_size = AudioProcessor.validate_and_convert(
                file_info['path'], output_path
            )
            
            if success:
                # Create metadata entry
                metadata_entry = {
                    'filename': filename,
                    'file_id': file_id,
                    'original_path': file_info['path'],
                    'source_type': file_info['source_type'],
                    'source_code': file_info['source_code'],
                    'gender': file_info['gender'],
                    'speaker_or_model': file_info['identifier'],
                    'speaker_id': file_info['identifier'],
                    'split': split_name,
                    'duration': round(duration, 2),
                    'file_size': file_size,
                    'sample_rate': TARGET_SR
                }
                
                # Add to appropriate metadata list
                if split_name == 'train':
                    self.train_metadata.append(metadata_entry)
                elif split_name == 'dev':
                    self.dev_metadata.append(metadata_entry)
                else:
                    self.eval_metadata.append(metadata_entry)
                
                processed_count += 1
                
                if processed_count % 100 == 0:
                    print(f"  Processed: {processed_count} files...")
            else:
                # Check duration to categorize skip reason
                try:
                    audio, sr = librosa.load(file_info['path'], sr=None, duration=0.1)
                    dur = librosa.get_duration(path=file_info['path'])
                    if dur > MAX_DURATION:
                        too_long_count += 1
                    else:
                        corrupt_count += 1
                except:
                    corrupt_count += 1
                
                skipped_count += 1
        
        print(f"  ✓ Processed: {processed_count} files")
        print(f"  ⚠ Skipped: {skipped_count} files")
        print(f"    - Too long (>{MAX_DURATION}s): {too_long_count}")
        print(f"    - Corrupt/invalid: {corrupt_count}")
        
        return processed_count
    
    def save_metadata(self):
        """Save metadata to JSON files"""
        print("\n💾 Saving metadata files...")
        
        # Save train metadata
        train_path = os.path.join(OUTPUT_DIR, 'train', 'train_metadata.json')
        os.makedirs(os.path.dirname(train_path), exist_ok=True)
        with open(train_path, 'w', encoding='utf-8') as f:
            json.dump(self.train_metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Train metadata: {train_path} ({len(self.train_metadata)} entries)")
        
        # Save dev metadata
        dev_path = os.path.join(OUTPUT_DIR, 'dev', 'dev_metadata.json')
        os.makedirs(os.path.dirname(dev_path), exist_ok=True)
        with open(dev_path, 'w', encoding='utf-8') as f:
            json.dump(self.dev_metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Dev metadata: {dev_path} ({len(self.dev_metadata)} entries)")
        
        # Save eval metadata
        eval_path = os.path.join(OUTPUT_DIR, 'eval', 'eval_metadata.json')
        os.makedirs(os.path.dirname(eval_path), exist_ok=True)
        with open(eval_path, 'w', encoding='utf-8') as f:
            json.dump(self.eval_metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Eval metadata: {eval_path} ({len(self.eval_metadata)} entries)")
        
        # Save combined metadata
        combined_metadata = {
            'train': self.train_metadata,
            'dev': self.dev_metadata,
            'eval': self.eval_metadata,
            'statistics': {
                'total_files': len(self.train_metadata) + len(self.dev_metadata) + len(self.eval_metadata),
                'train_files': len(self.train_metadata),
                'dev_files': len(self.dev_metadata),
                'eval_files': len(self.eval_metadata),
                'sample_rate': TARGET_SR,
                'max_duration': MAX_DURATION
            }
        }
        
        combined_path = os.path.join(OUTPUT_DIR, 'combined_metadata.json')
        with open(combined_path, 'w', encoding='utf-8') as f:
            json.dump(combined_metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Combined metadata: {combined_path}")
    
    def print_statistics(self):
        """Print final dataset statistics"""
        print("\n" + "="*70)
        print("📈 DATASET STATISTICS")
        print("="*70)
        
        all_metadata = {
            'train': self.train_metadata,
            'dev': self.dev_metadata,
            'eval': self.eval_metadata
        }
        
        for split_name, split_data in all_metadata.items():
            if not split_data:
                continue
            
            duration_hours = sum(m['duration'] for m in split_data) / 3600
            total_size_mb = sum(m['file_size'] for m in split_data) / (1024 * 1024)
            
            male_count = len([m for m in split_data if m['gender'] == 'male'])
            female_count = len([m for m in split_data if m['gender'] == 'female'])
            
            real_count = len([m for m in split_data if m['source_type'] == 'real'])
            ai_count = len([m for m in split_data if m['source_type'] in ['ai_tts', 'voice_clone']])
            
            print(f"\n{split_name.upper()}:")
            print(f"  Files:    {len(split_data)}")
            print(f"  Duration: {duration_hours:.2f} hours")
            print(f"  Size:     {total_size_mb:.2f} MB")
            print(f"  Gender:   Male={male_count}, Female={female_count}")
            print(f"  Source:   Real={real_count}, AI={ai_count}")
            
            # Count unique models
            models = set(m['speaker_or_model'] for m in split_data if m['source_type'] != 'real')
            if models:
                print(f"  AI Models: {len(models)} unique ({', '.join(sorted(models)[:5])}...)")
        
        # Total
        total_files = len(self.train_metadata) + len(self.dev_metadata) + len(self.eval_metadata)
        total_duration = sum(m['duration'] for m in self.train_metadata + self.dev_metadata + self.eval_metadata) / 3600
        total_size = sum(m['file_size'] for m in self.train_metadata + self.dev_metadata + self.eval_metadata) / (1024 * 1024)
        
        print(f"\n{'TOTAL':<10}")
        print(f"  Files:    {total_files}")
        print(f"  Duration: {total_duration:.2f} hours")
        print(f"  Size:     {total_size:.2f} MB")
        print("="*70)
    
    def build(self):
        """Main build process"""
        print("="*70)
        print("🎯 AUDIO DEEPFAKE DETECTION DATASET BUILDER")
        print("="*70)
        print(f"Target Sample Rate: {TARGET_SR} Hz")
        print(f"Max Duration: {MAX_DURATION} seconds (files > 12s will be skipped)")
        print(f"Output Format: WAV (16-bit PCM)")
        print(f"Output Directory: {OUTPUT_DIR}")
        print(f"Split Ratios: Train={TRAIN_RATIO:.0%}, Dev={DEV_RATIO:.0%}, Eval={EVAL_RATIO:.0%}")
        
        # Create output directory
        if os.path.exists(OUTPUT_DIR):
            response = input(f"\n⚠ Output directory '{OUTPUT_DIR}' exists. Overwrite? (yes/no): ")
            if response.lower() != 'yes':
                print("Aborted.")
                return
            shutil.rmtree(OUTPUT_DIR)
        
        os.makedirs(OUTPUT_DIR)
        
        # Step 1: Scan source folders
        print("\n" + "="*70)
        print("STEP 1: SCANNING SOURCE FOLDERS")
        print("="*70)
        all_files = self.scan_source_folders()
        
        if not all_files:
            print("❌ No audio files found!")
            return
        
        print(f"\n✓ Found {len(all_files)} audio files")
        
        # Step 2: Split files
        print("\n" + "="*70)
        print("STEP 2: SPLITTING INTO TRAIN/DEV/EVAL")
        print("="*70)
        train_files, dev_files, eval_files = self.split_files(all_files)
        
        # Step 3: Process each split
        print("\n" + "="*70)
        print("STEP 3: PROCESSING AND CONVERTING AUDIO FILES")
        print("="*70)
        print("Converting all files to WAV format, filtering by duration...")
        
        train_count = self.process_split(train_files, 'train')
        dev_count = self.process_split(dev_files, 'dev')
        eval_count = self.process_split(eval_files, 'eval')
        
        # Step 4: Save metadata
        print("\n" + "="*70)
        print("STEP 4: SAVING METADATA")
        print("="*70)
        self.save_metadata()
        
        # Step 5: Print statistics
        self.print_statistics()
        
        print("\n✅ Dataset creation complete!")
        print(f"📁 Output location: {os.path.abspath(OUTPUT_DIR)}")
        print(f"\n📋 Naming Format: {{file_id}}_{{split}}_{{source_type}}_{{gender}}_{{identifier}}.wav")
        print(f"   Example: 10001_train_real_male_spk_001.wav")
        print(f"   Example: 10002_dev_AI_female_azure_aarohi.wav")


def main():
    """Entry point"""
    # Set random seed for reproducibility
    random.seed(42)
    np.random.seed(42)
    
    # Build dataset
    builder = DatasetBuilder()
    builder.build()


if __name__ == "__main__":
    main()
