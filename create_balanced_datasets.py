#!/usr/bin/env python3
"""
Enhanced Audio Deepfake Detection Dataset Creator
- Trims silence from beginning and end of audio
- Creates two datasets with different real/AI ratios
- Dataset1: 60% real, 40% AI (train: 70%, dev: 10%, eval: 20%)
- Dataset2: 40% real, 60% AI (train: 70%, dev: 10%, eval: 20%)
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
    from pydub.silence import detect_leading_silence
except ImportError:
    print("ERROR: Required libraries not found. Install with:")
    print("pip install librosa soundfile numpy pydub")
    exit(1)


# Configuration
TARGET_SR = 22000  # 22kHz for speech
MAX_DURATION = 12.0  # Only include files <= 12 seconds
SILENCE_THRESH = -40  # dB threshold for silence detection
MIN_SILENCE_LEN = 100  # Minimum silence length in ms

# Dataset configurations
DATASETS = {
    'dataset1': {
        'real_ratio': 0.60,
        'ai_ratio': 0.40,
        'train_ratio': 0.60,
        'dev_ratio': 0.15,
        'eval_ratio': 0.25
    },
    'dataset2': {
        'real_ratio': 0.40,
        'ai_ratio': 0.60,
        'train_ratio': 0.60,
        'dev_ratio': 0.15,
        'eval_ratio': 0.25
    }
}


class AudioProcessor:
    """Handles audio loading, silence trimming, and conversion"""
    
    @staticmethod
    def trim_silence(audio_segment):
        """
        Trim silence from beginning and end of audio
        Returns trimmed AudioSegment
        """
        # Detect leading silence
        start_trim = detect_leading_silence(audio_segment, silence_threshold=SILENCE_THRESH)
        
        # Detect trailing silence by reversing
        end_trim = detect_leading_silence(audio_segment.reverse(), silence_threshold=SILENCE_THRESH)
        
        # Calculate duration
        duration = len(audio_segment)
        
        # Trim audio (keep at least 100ms)
        if start_trim + end_trim < duration - 100:
            trimmed = audio_segment[start_trim:duration-end_trim]
        else:
            trimmed = audio_segment
        
        return trimmed
    
    @staticmethod
    def validate_and_convert(input_path: str, output_path: str) -> Tuple[bool, float, int]:
        """
        Validate, trim silence, convert to WAV, and return metadata
        Returns: (success, duration, file_size)
        """
        try:
            # Load with pydub first for silence trimming
            audio_segment = AudioSegment.from_file(input_path)
            
            # Trim silence from beginning and end
            audio_segment = AudioProcessor.trim_silence(audio_segment)
            
            # Convert to mono
            if audio_segment.channels > 1:
                audio_segment = audio_segment.set_channels(1)
            
            # Convert to target sample rate
            audio_segment = audio_segment.set_frame_rate(TARGET_SR)
            
            # Get duration after trimming
            duration = len(audio_segment) / 1000.0  # milliseconds to seconds
            
            # Filter by duration
            if duration > MAX_DURATION:
                return False, 0, 0
            
            # Skip very short files (< 0.5 seconds after trimming)
            if duration < 0.5:
                return False, 0, 0
            
            # Export as WAV
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            audio_segment.export(output_path, format='wav')
            
            # Verify with librosa and normalize
            audio, sr = librosa.load(output_path, sr=TARGET_SR)
            
            # Check for valid audio data
            if audio is None or len(audio) == 0:
                return False, 0, 0
            
            if np.isnan(audio).any() or np.isinf(audio).any():
                return False, 0, 0
            
            # Normalize audio
            if np.abs(audio).max() > 0:
                audio = audio / np.abs(audio).max() * 0.95
            
            # Save normalized audio
            sf.write(output_path, audio, TARGET_SR, subtype='PCM_16')
            
            # Get final file size
            file_size = os.path.getsize(output_path)
            
            # Get final duration
            final_duration = len(audio) / TARGET_SR
            
            return True, final_duration, file_size
            
        except Exception as e:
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
        """
        path_lower = path.lower()
        
        # Check for real recordings
        if 'real' in path_lower or 'recording' in path_lower:
            folder_name = Path(path).name
            speaker_id = f"spk_{folder_name[:20]}"
            return 'real', 'real', speaker_id
        
        # Check for voice clone
        if 'voice' in path_lower and 'clone' in path_lower:
            return 'voice_clone', 'voice_clone', 'voice_clone'
        
        # Otherwise, it's AI-generated TTS
        model_name = SourceTypeDetector.extract_model_name(path_lower)
        return 'ai_tts', 'AI', model_name
    
    @staticmethod
    def extract_model_name(path_lower: str) -> str:
        """Extract AI model name from path"""
        if 'aarohi' in path_lower:
            return 'azure_aarohi'
        if 'manohar' in path_lower:
            return 'azure_manohar'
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
        if 'colab' in path_lower or 'dataset' in path_lower:
            return 'custom_tts'
        
        return 'unknown_model'


class DatasetBuilder:
    """Main class for building balanced datasets"""
    
    def __init__(self, dataset_name: str, config: Dict):
        self.dataset_name = dataset_name
        self.config = config
        self.train_metadata = []
        self.dev_metadata = []
        self.eval_metadata = []
        self.file_id_counter = 10000
    
    def scan_source_folders(self) -> Tuple[List[Dict], List[Dict]]:
        """
        Scan all source folders and collect audio file information
        Returns: (real_files, ai_files)
        """
        source_folders = ['real recordings', 'AI Genrated audio', 'voice clone']
        real_files = []
        ai_files = []
        
        for source_folder in source_folders:
            if not os.path.exists(source_folder):
                print(f"⚠ Warning: Source folder not found: {source_folder}")
                continue
            
            print(f"\n📂 Scanning: {source_folder}")
            
            for root, dirs, files in os.walk(source_folder):
                audio_files = [f for f in files if f.lower().endswith(('.wav', '.mp3', '.flac', '.ogg', '.m4a'))]
                
                if not audio_files:
                    continue
                
                gender = GenderDetector.detect_gender(root)
                if gender == 'unknown':
                    print(f"  ⚠ Unknown gender for: {root}")
                    continue
                
                source_type, source_code, identifier = SourceTypeDetector.detect_source_info(root)
                speaker_key = f"{source_type}_{gender}_{identifier}"
                
                for audio_file in audio_files:
                    file_path = os.path.join(root, audio_file)
                    file_info = {
                        'path': file_path,
                        'original_filename': audio_file,
                        'gender': gender,
                        'source_type': source_type,
                        'source_code': source_code,
                        'identifier': identifier,
                        'speaker_key': speaker_key
                    }
                    
                    if source_type == 'real':
                        real_files.append(file_info)
                    else:
                        ai_files.append(file_info)
                
                print(f"  ✓ {Path(root).name}: {len(audio_files)} files ({gender}, {identifier})")
        
        return real_files, ai_files
    
    def group_by_speaker(self, files: List[Dict]) -> Dict[str, List[Dict]]:
        """
        Group files by speaker/model to ensure disjoint splits
        """
        speaker_groups = defaultdict(list)
        for file_info in files:
            speaker_groups[file_info['speaker_key']].append(file_info)
        return speaker_groups
    
    def split_speakers_disjoint(self, speaker_groups: Dict, target_ratios: Tuple[float, float, float], 
                               is_ai: bool = False) -> Tuple[List, List, List]:
        """
        Split speakers into train/dev/eval ensuring no overlap
        For AI models: ensures dev and eval each get exactly 2 models
        Returns lists of speaker keys for each split
        """
        train_ratio, dev_ratio, eval_ratio = target_ratios
        
        # Get all speaker keys and shuffle
        speakers = list(speaker_groups.keys())
        random.shuffle(speakers)
        
        # Calculate file counts per speaker
        speaker_file_counts = {spk: len(files) for spk, files in speaker_groups.items()}
        total_files = sum(speaker_file_counts.values())
        
        # For AI models, use fixed allocation
        if is_ai:
            # Ensure we have at least 6 models (2 for dev, 2 for eval, rest for train)
            if len(speakers) < 6:
                print(f"  ⚠️ Warning: Only {len(speakers)} AI models available. Need at least 6 for optimal split.")
                # Fallback to proportional split
                return self._proportional_split(speakers, speaker_file_counts, target_ratios)
            
            # Sort models by file count (descending) to balance distribution
            speakers_sorted = sorted(speakers, key=lambda s: speaker_file_counts[s], reverse=True)
            
            # For 60/15/25 split: 
            # - Train should get MOST models (60% of models, minimum 4)
            # - Dev gets 2 models (15%)
            # - Eval gets remaining models (25%)
            
            total_models = len(speakers_sorted)
            
            # Calculate model allocation
            if total_models >= 8:
                # Ideal case: 60% to train, 15% to dev, 25% to eval
                train_model_count = max(4, int(total_models * 0.60))
                dev_model_count = 2
                eval_model_count = total_models - train_model_count - dev_model_count
            elif total_models >= 6:
                # Minimum case: ensure train gets most
                train_model_count = total_models - 4  # Leave 2 for dev, 2 for eval
                dev_model_count = 2
                eval_model_count = 2
            else:
                # Fallback
                return self._proportional_split(speakers, speaker_file_counts, target_ratios)
            
            # Allocate models
            # Strategy: Alternate large and small models to balance file counts
            train_speakers = []
            dev_speakers = []
            eval_speakers = []
            
            # Assign models in round-robin fashion to balance file counts
            for i, model in enumerate(speakers_sorted):
                if len(train_speakers) < train_model_count:
                    train_speakers.append(model)
                elif len(dev_speakers) < dev_model_count:
                    dev_speakers.append(model)
                elif len(eval_speakers) < eval_model_count:
                    eval_speakers.append(model)
                else:
                    train_speakers.append(model)  # Any remaining go to train
            
            # Calculate actual file counts
            train_count = sum(speaker_file_counts[s] for s in train_speakers)
            dev_count = sum(speaker_file_counts[s] for s in dev_speakers)
            eval_count = sum(speaker_file_counts[s] for s in eval_speakers)
            total_count = train_count + dev_count + eval_count
            
            print(f"  AI Models allocation (target 60/15/25):")
            print(f"    Train: {len(train_speakers)} models ({train_count} files, {train_count/total_count*100:.1f}%)")
            print(f"    Dev:   {len(dev_speakers)} models ({dev_count} files, {dev_count/total_count*100:.1f}%)")
            print(f"    Eval:  {len(eval_speakers)} models ({eval_count} files, {eval_count/total_count*100:.1f}%)")
            
            # Verify train has most files
            if train_count < dev_count or train_count < eval_count:
                print(f"  ⚠️ Warning: Train doesn't have most files. Adjusting...")
                # Swap if needed to ensure train has most
                if dev_count > train_count:
                    train_speakers, dev_speakers = dev_speakers, train_speakers
                    train_count, dev_count = dev_count, train_count
            
            return train_speakers, dev_speakers, eval_speakers
        
        # For real speakers, use proportional allocation
        return self._proportional_split(speakers, speaker_file_counts, target_ratios)
    
    def _proportional_split(self, speakers: List, speaker_file_counts: Dict, 
                           target_ratios: Tuple[float, float, float]) -> Tuple[List, List, List]:
        """
        Proportional split based on target ratios
        """
        train_ratio, dev_ratio, eval_ratio = target_ratios
        total_files = sum(speaker_file_counts.values())
        
        # Target file counts for each split
        target_train = int(total_files * train_ratio)
        target_dev = int(total_files * dev_ratio)
        target_eval = total_files - target_train - target_dev
        
        # Greedy assignment to get close to target ratios
        train_speakers = []
        dev_speakers = []
        eval_speakers = []
        
        train_count = 0
        dev_count = 0
        eval_count = 0
        
        for speaker in speakers:
            file_count = speaker_file_counts[speaker]
            
            # Assign to split that needs more files
            train_need = target_train - train_count
            dev_need = target_dev - dev_count
            eval_need = target_eval - eval_count
            
            if train_need >= dev_need and train_need >= eval_need:
                train_speakers.append(speaker)
                train_count += file_count
            elif dev_need >= eval_need:
                dev_speakers.append(speaker)
                dev_count += file_count
            else:
                eval_speakers.append(speaker)
                eval_count += file_count
        
        return train_speakers, dev_speakers, eval_speakers
    
    def create_balanced_dataset(self, real_files: List[Dict], ai_files: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        """
        Create balanced dataset according to configuration
        Returns: (selected_real_files, selected_ai_files)
        """
        # Calculate target counts
        real_ratio = self.config['real_ratio']
        ai_ratio = self.config['ai_ratio']
        
        # Determine limiting factor
        max_real = len(real_files)
        max_ai = len(ai_files)
        
        # Calculate based on the limiting category
        if max_real * ai_ratio / real_ratio <= max_ai:
            # Real is limiting
            target_real = max_real
            target_ai = int(max_real * ai_ratio / real_ratio)
        else:
            # AI is limiting
            target_ai = max_ai
            target_real = int(max_ai * real_ratio / ai_ratio)
        
        # Group by speaker/model
        real_speakers = self.group_by_speaker(real_files)
        ai_speakers = self.group_by_speaker(ai_files)
        
        # Select speakers to reach target counts
        selected_real_speakers = []
        selected_ai_speakers = []
        
        real_count = 0
        ai_count = 0
        
        # Shuffle speaker lists
        real_speaker_list = list(real_speakers.keys())
        ai_speaker_list = list(ai_speakers.keys())
        random.shuffle(real_speaker_list)
        random.shuffle(ai_speaker_list)
        
        # Select real speakers
        for speaker in real_speaker_list:
            if real_count >= target_real:
                break
            selected_real_speakers.append(speaker)
            real_count += len(real_speakers[speaker])
        
        # Select AI speakers
        for speaker in ai_speaker_list:
            if ai_count >= target_ai:
                break
            selected_ai_speakers.append(speaker)
            ai_count += len(ai_speakers[speaker])
        
        # Get files for selected speakers
        selected_real = [f for spk in selected_real_speakers for f in real_speakers[spk]]
        selected_ai = [f for spk in selected_ai_speakers for f in ai_speakers[spk]]
        
        print(f"\n📊 {self.dataset_name} Balance:")
        print(f"  Real: {len(selected_real)} files from {len(selected_real_speakers)} speakers ({len(selected_real)/(len(selected_real)+len(selected_ai))*100:.1f}%)")
        print(f"  AI: {len(selected_ai)} files from {len(selected_ai_speakers)} models ({len(selected_ai)/(len(selected_real)+len(selected_ai))*100:.1f}%)")
        print(f"  Total: {len(selected_real) + len(selected_ai)} files")
        
        return selected_real, selected_ai
    
    def split_files_disjoint(self, real_files: List[Dict], ai_files: List[Dict]) -> Tuple[List, List, List]:
        """
        Split files into train/dev/eval ensuring speakers/models are disjoint
        """
        train_ratio = self.config['train_ratio']
        dev_ratio = self.config['dev_ratio']
        eval_ratio = self.config['eval_ratio']
        
        # Group by speaker/model
        real_speakers = self.group_by_speaker(real_files)
        ai_speakers = self.group_by_speaker(ai_files)
        
        print(f"\n📊 {self.dataset_name} Speaker/Model Groups:")
        print(f"  Real speakers: {len(real_speakers)}")
        print(f"  AI models: {len(ai_speakers)}")
        
        # Split real speakers
        real_train_spk, real_dev_spk, real_eval_spk = self.split_speakers_disjoint(
            real_speakers, (train_ratio, dev_ratio, eval_ratio), is_ai=False
        )
        
        # Split AI models (ensure 2 models for dev and 2 for eval)
        ai_train_spk, ai_dev_spk, ai_eval_spk = self.split_speakers_disjoint(
            ai_speakers, (train_ratio, dev_ratio, eval_ratio), is_ai=True
        )
        
        # Get files for each split
        train_files = []
        train_files.extend([f for spk in real_train_spk for f in real_speakers[spk]])
        train_files.extend([f for spk in ai_train_spk for f in ai_speakers[spk]])
        
        dev_files = []
        dev_files.extend([f for spk in real_dev_spk for f in real_speakers[spk]])
        dev_files.extend([f for spk in ai_dev_spk for f in ai_speakers[spk]])
        
        eval_files = []
        eval_files.extend([f for spk in real_eval_spk for f in real_speakers[spk]])
        eval_files.extend([f for spk in ai_eval_spk for f in ai_speakers[spk]])
        
        # Shuffle within each split
        random.shuffle(train_files)
        random.shuffle(dev_files)
        random.shuffle(eval_files)
        
        total = len(train_files) + len(dev_files) + len(eval_files)
        
        print(f"\n📊 {self.dataset_name} Disjoint Split:")
        print(f"  Train: {len(train_files)} files ({len(train_files)/total*100:.1f}%)")
        print(f"    - Real speakers: {len(real_train_spk)}")
        print(f"    - AI models: {len(ai_train_spk)}")
        print(f"  Dev:   {len(dev_files)} files ({len(dev_files)/total*100:.1f}%)")
        print(f"    - Real speakers: {len(real_dev_spk)} (UNSEEN)")
        print(f"    - AI models: {len(ai_dev_spk)} (UNSEEN)")
        print(f"  Eval:  {len(eval_files)} files ({len(eval_files)/total*100:.1f}%)")
        print(f"    - Real speakers: {len(real_eval_spk)} (UNSEEN)")
        print(f"    - AI models: {len(ai_eval_spk)} (UNSEEN)")
        
        # Verify no overlap
        train_real_set = set(real_train_spk)
        dev_real_set = set(real_dev_spk)
        eval_real_set = set(real_eval_spk)
        
        train_ai_set = set(ai_train_spk)
        dev_ai_set = set(ai_dev_spk)
        eval_ai_set = set(ai_eval_spk)
        
        assert len(train_real_set & dev_real_set) == 0, "Real speakers overlap between train and dev!"
        assert len(train_real_set & eval_real_set) == 0, "Real speakers overlap between train and eval!"
        assert len(dev_real_set & eval_real_set) == 0, "Real speakers overlap between dev and eval!"
        
        assert len(train_ai_set & dev_ai_set) == 0, "AI models overlap between train and dev!"
        assert len(train_ai_set & eval_ai_set) == 0, "AI models overlap between train and eval!"
        assert len(dev_ai_set & eval_ai_set) == 0, "AI models overlap between dev and eval!"
        
        print(f"\n✅ Verified: All splits are DISJOINT (no speaker/model overlap)")
        
        return train_files, dev_files, eval_files
    
    def generate_filename(self, file_id: int, split: str, source_code: str, 
                         gender: str, identifier: str) -> str:
        """Generate standardized filename"""
        identifier_clean = identifier.replace(' ', '_').replace('-', '_')
        identifier_clean = ''.join(c for c in identifier_clean if c.isalnum() or c == '_')
        return f"{file_id:05d}_{split}_{source_code}_{gender}_{identifier_clean}.wav"
    
    def process_split(self, files: List[Dict], split_name: str) -> int:
        """Process files for a given split"""
        print(f"\n🔄 Processing {split_name.upper()} split...")
        
        processed_count = 0
        skipped_count = 0
        too_long_count = 0
        corrupt_count = 0
        
        split_dir = os.path.join(self.dataset_name, split_name)
        
        for file_info in files:
            self.file_id_counter += 1
            file_id = self.file_id_counter
            
            filename = self.generate_filename(
                file_id,
                split_name,
                file_info['source_code'],
                file_info['gender'],
                file_info['identifier']
            )
            
            if file_info['source_type'] == 'real':
                subdir = 'real_audio'
            else:
                subdir = 'AI_generated_audio'
            
            output_path = os.path.join(split_dir, subdir, filename)
            
            # Process audio with silence trimming
            success, duration, file_size = AudioProcessor.validate_and_convert(
                file_info['path'], output_path
            )
            
            if success:
                metadata_entry = {
                    'filename': filename,
                    'file_id': file_id,
                    'source_type': file_info['source_code'],
                    'gender': file_info['gender'],
                    'speaker_or_model': file_info['identifier'],
                    'duration': round(duration, 2)
                }
                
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
        train_path = os.path.join(self.dataset_name, 'train', 'train_metadata.json')
        os.makedirs(os.path.dirname(train_path), exist_ok=True)
        with open(train_path, 'w', encoding='utf-8') as f:
            json.dump(self.train_metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Train metadata: {len(self.train_metadata)} entries")
        
        # Save dev metadata
        dev_path = os.path.join(self.dataset_name, 'dev', 'dev_metadata.json')
        os.makedirs(os.path.dirname(dev_path), exist_ok=True)
        with open(dev_path, 'w', encoding='utf-8') as f:
            json.dump(self.dev_metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Dev metadata: {len(self.dev_metadata)} entries")
        
        # Save eval metadata
        eval_path = os.path.join(self.dataset_name, 'eval', 'eval_metadata.json')
        os.makedirs(os.path.dirname(eval_path), exist_ok=True)
        with open(eval_path, 'w', encoding='utf-8') as f:
            json.dump(self.eval_metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Eval metadata: {len(self.eval_metadata)} entries")
        
        # Create distribution statistics for combined metadata
        def get_distribution(metadata):
            """Calculate distribution statistics"""
            total = len(metadata)
            
            # Gender distribution
            male = len([m for m in metadata if m['gender'] == 'male'])
            female = len([m for m in metadata if m['gender'] == 'female'])
            
            # Source distribution
            real = len([m for m in metadata if m['source_type'] == 'real'])
            ai = len([m for m in metadata if m['source_type'] == 'AI'])
            voice_clone = len([m for m in metadata if m['source_type'] == 'voice_clone'])
            
            # Unique speakers by gender (for real audio only)
            male_speakers = set()
            female_speakers = set()
            for m in metadata:
                if m['source_type'] == 'real':
                    if m['gender'] == 'male':
                        male_speakers.add(m['speaker_or_model'])
                    elif m['gender'] == 'female':
                        female_speakers.add(m['speaker_or_model'])
            
            # Model distribution (for AI/voice_clone)
            models = {}
            male_models = {}
            female_models = {}
            for m in metadata:
                if m['source_type'] != 'real':
                    model = m['speaker_or_model']
                    models[model] = models.get(model, 0) + 1
                    
                    # Track by gender
                    if m['gender'] == 'male':
                        male_models[model] = male_models.get(model, 0) + 1
                    elif m['gender'] == 'female':
                        female_models[model] = female_models.get(model, 0) + 1
            
            # Duration statistics
            durations = [m['duration'] for m in metadata]
            total_duration = sum(durations)
            
            return {
                'total_files': total,
                'total_duration_hours': round(total_duration / 3600, 2),
                'gender': {
                    'male': male,
                    'female': female
                },
                'source': {
                    'real': real,
                    'AI': ai,
                    'voice_clone': voice_clone
                },
                'speakers': {
                    'male_speakers': len(male_speakers),
                    'female_speakers': len(female_speakers),
                    'total_speakers': len(male_speakers) + len(female_speakers)
                },
                'models_used': models,
                'models_by_gender': {
                    'male': male_models,
                    'female': female_models
                },
                'duration': {
                    'min': round(min(durations), 2) if durations else 0,
                    'max': round(max(durations), 2) if durations else 0,
                    'mean': round(total_duration / total, 2) if total > 0 else 0
                }
            }
        
        # Save combined metadata with distributions only
        combined_metadata = {
            'dataset_name': self.dataset_name,
            'sample_rate': TARGET_SR,
            'max_duration': MAX_DURATION,
            'silence_trimmed': True,
            'disjoint_splits': True,
            'configuration': {
                'real_ratio': self.config['real_ratio'],
                'ai_ratio': self.config['ai_ratio'],
                'target_train_ratio': self.config['train_ratio'],
                'target_dev_ratio': self.config['dev_ratio'],
                'target_eval_ratio': self.config['eval_ratio']
            },
            'splits': {
                'train': get_distribution(self.train_metadata),
                'dev': get_distribution(self.dev_metadata),
                'eval': get_distribution(self.eval_metadata)
            },
            'total': {
                'files': len(self.train_metadata) + len(self.dev_metadata) + len(self.eval_metadata),
                'duration_hours': round(
                    (sum(m['duration'] for m in self.train_metadata) +
                     sum(m['duration'] for m in self.dev_metadata) +
                     sum(m['duration'] for m in self.eval_metadata)) / 3600, 2
                )
            }
        }
        
        combined_path = os.path.join(self.dataset_name, 'combined_metadata.json')
        with open(combined_path, 'w', encoding='utf-8') as f:
            json.dump(combined_metadata, f, indent=2, ensure_ascii=False)
        print(f"  ✓ Combined metadata with distributions saved")
    
    def print_statistics(self):
        """Print final dataset statistics"""
        print("\n" + "="*70)
        print(f"📈 {self.dataset_name.upper()} STATISTICS")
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
            ai_count = len([m for m in split_data if m['source_type'] != 'real'])
            
            # Count unique speakers/models
            unique_speakers = len(set(m['speaker_or_model'] for m in split_data if m['source_type'] == 'real'))
            unique_models = len(set(m['speaker_or_model'] for m in split_data if m['source_type'] != 'real'))
            
            print(f"\n{split_name.upper()}:")
            print(f"  Files:    {len(split_data)}")
            print(f"  Duration: {duration_hours:.2f} hours")
            print(f"  Size:     {total_size_mb:.2f} MB")
            print(f"  Gender:   Male={male_count}, Female={female_count}")
            print(f"  Source:   Real={real_count} ({real_count/len(split_data)*100:.1f}%), AI={ai_count} ({ai_count/len(split_data)*100:.1f}%)")
            print(f"  Speakers: {unique_speakers} real speakers, {unique_models} AI models")
        
        total_files = len(self.train_metadata) + len(self.dev_metadata) + len(self.eval_metadata)
        total_duration = sum(m['duration'] for m in self.train_metadata + self.dev_metadata + self.eval_metadata) / 3600
        
        # Verify disjoint property
        all_data = self.train_metadata + self.dev_metadata + self.eval_metadata
        train_real_speakers = set(m['speaker_or_model'] for m in self.train_metadata if m['source_type'] == 'real')
        dev_real_speakers = set(m['speaker_or_model'] for m in self.dev_metadata if m['source_type'] == 'real')
        eval_real_speakers = set(m['speaker_or_model'] for m in self.eval_metadata if m['source_type'] == 'real')
        
        train_ai_models = set(m['speaker_or_model'] for m in self.train_metadata if m['source_type'] != 'real')
        dev_ai_models = set(m['speaker_or_model'] for m in self.dev_metadata if m['source_type'] != 'real')
        eval_ai_models = set(m['speaker_or_model'] for m in self.eval_metadata if m['source_type'] != 'real')
        
        print(f"\n{'TOTAL':<10}")
        print(f"  Files:    {total_files}")
        print(f"  Duration: {total_duration:.2f} hours")
        
        print(f"\n{'DISJOINT VERIFICATION':<10}")
        print(f"  Real speakers in train: {len(train_real_speakers)}")
        print(f"  Real speakers in dev: {len(dev_real_speakers)} (all unseen)")
        print(f"  Real speakers in eval: {len(eval_real_speakers)} (all unseen)")
        print(f"  AI models in train: {len(train_ai_models)}")
        print(f"  AI models in dev: {len(dev_ai_models)} (all unseen)")
        print(f"  AI models in eval: {len(eval_ai_models)} (all unseen)")
        
        # Check for any overlap (should be zero)
        real_overlap_train_dev = len(train_real_speakers & dev_real_speakers)
        real_overlap_train_eval = len(train_real_speakers & eval_real_speakers)
        real_overlap_dev_eval = len(dev_real_speakers & eval_real_speakers)
        
        ai_overlap_train_dev = len(train_ai_models & dev_ai_models)
        ai_overlap_train_eval = len(train_ai_models & eval_ai_models)
        ai_overlap_dev_eval = len(dev_ai_models & eval_ai_models)
        
        if (real_overlap_train_dev == 0 and real_overlap_train_eval == 0 and real_overlap_dev_eval == 0 and
            ai_overlap_train_dev == 0 and ai_overlap_train_eval == 0 and ai_overlap_dev_eval == 0):
            print(f"  ✅ VERIFIED: All splits are completely disjoint!")
        else:
            print(f"  ⚠️ WARNING: Found overlaps!")
            if real_overlap_train_dev > 0:
                print(f"    - Real speakers overlap (train-dev): {real_overlap_train_dev}")
            if real_overlap_train_eval > 0:
                print(f"    - Real speakers overlap (train-eval): {real_overlap_train_eval}")
            if ai_overlap_train_dev > 0:
                print(f"    - AI models overlap (train-dev): {ai_overlap_train_dev}")
            if ai_overlap_train_eval > 0:
                print(f"    - AI models overlap (train-eval): {ai_overlap_train_eval}")
        
        print("="*70)
    
    def build(self, real_files: List[Dict], ai_files: List[Dict]):
        """Main build process"""
        print("\n" + "="*70)
        print(f"🎯 BUILDING {self.dataset_name.upper()}")
        print("="*70)
        print(f"Configuration:")
        print(f"  Real ratio: {self.config['real_ratio']*100:.0f}%")
        print(f"  AI ratio: {self.config['ai_ratio']*100:.0f}%")
        print(f"  Target Train: ~{self.config['train_ratio']*100:.0f}%")
        print(f"  Target Dev: ~{self.config['dev_ratio']*100:.0f}%")
        print(f"  Target Eval: ~{self.config['eval_ratio']*100:.0f}%")
        print(f"  Note: Actual splits may vary to ensure speaker/model disjoint sets")
        
        # Create output directory
        if os.path.exists(self.dataset_name):
            response = input(f"\n⚠ '{self.dataset_name}' exists. Overwrite? (yes/no): ")
            if response.lower() != 'yes':
                print("Skipped.")
                return
            shutil.rmtree(self.dataset_name)
        
        os.makedirs(self.dataset_name)
        
        # Create balanced dataset (select speakers/models)
        selected_real, selected_ai = self.create_balanced_dataset(real_files, ai_files)
        
        # Split files ensuring disjoint speakers/models
        train_files, dev_files, eval_files = self.split_files_disjoint(selected_real, selected_ai)
        
        # Process each split
        print("\n" + "="*70)
        print("PROCESSING AUDIO FILES (with silence trimming)")
        print("="*70)
        
        self.process_split(train_files, 'train')
        self.process_split(dev_files, 'dev')
        self.process_split(eval_files, 'eval')
        
        # Save metadata
        self.save_metadata()
        
        # Print statistics
        self.print_statistics()
        
        print(f"\n✅ {self.dataset_name} creation complete!")


def main():
    """Entry point"""
    random.seed(42)
    np.random.seed(42)
    
    print("="*70)
    print("🎯 BALANCED AUDIO DEEPFAKE DETECTION DATASET BUILDER")
    print("="*70)
    print(f"Features:")
    print(f"  • Silence trimming (beginning and end)")
    print(f"  • Two dataset configurations")
    print(f"  • WAV format (16kHz, mono, 16-bit PCM)")
    print(f"  • Duration filter (≤ 12 seconds)")
    print(f"  • Corrupt file removal")
    
    # Scan source folders once
    print("\n" + "="*70)
    print("STEP 1: SCANNING SOURCE FOLDERS")
    print("="*70)
    
    builder = DatasetBuilder('temp', DATASETS['dataset1'])
    real_files, ai_files = builder.scan_source_folders()
    
    if not real_files and not ai_files:
        print("❌ No audio files found!")
        return
    
    print(f"\n✓ Found {len(real_files)} real files and {len(ai_files)} AI files")
    
    # Build dataset1
    print("\n\n" + "="*70)
    print("STEP 2: BUILDING DATASET1 (60% Real, 40% AI)")
    print("="*70)
    
    builder1 = DatasetBuilder('dataset1', DATASETS['dataset1'])
    builder1.build(real_files.copy(), ai_files.copy())
    
    # Build dataset2
    print("\n\n" + "="*70)
    print("STEP 3: BUILDING DATASET2 (40% Real, 60% AI)")
    print("="*70)
    
    builder2 = DatasetBuilder('dataset2', DATASETS['dataset2'])
    builder2.build(real_files.copy(), ai_files.copy())
    
    print("\n" + "="*70)
    print("✅ ALL DATASETS CREATED SUCCESSFULLY!")
    print("="*70)
    print(f"\nOutput directories:")
    print(f"  • dataset1/ (60% real, 40% AI)")
    print(f"  • dataset2/ (40% real, 60% AI)")
    print(f"\nBoth datasets have:")
    print(f"  • Train: 70%, Dev: 10%, Eval: 20%")
    print(f"  • Silence trimmed from all audio")
    print(f"  • Standardized WAV format")


if __name__ == "__main__":
    main()
