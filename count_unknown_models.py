#!/usr/bin/env python3
"""
Count audio files that would be classified as 'unknown_model'
Scans AI Generated audio folders and identifies unrecognized models
"""

import os
from pathlib import Path
from collections import defaultdict


class ModelDetector:
    """Detects AI model names from folder paths"""
    
    KNOWN_MODELS = [
        'aarohi', 'manohar',  # Azure TTS
        'elevenlabs',
        'gtts',
        'sarvam',
        'camb',
        'notebook', 'lm',
        'indic', 'tts',
        'coqui', 'xtts', 'vc',
        'mms', 'meta',
        'edge'
    ]
    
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
    
    @staticmethod
    def has_known_keyword(path_lower: str) -> bool:
        """Check if path contains any known model keyword"""
        return any(keyword in path_lower for keyword in ModelDetector.KNOWN_MODELS)


def count_audio_files_by_model():
    """Count audio files grouped by detected model"""
    
    source_folder = 'AI Genrated audio'
    
    if not os.path.exists(source_folder):
        print(f"❌ Folder not found: {source_folder}")
        return
    
    print("="*70)
    print("🔍 SCANNING AI GENERATED AUDIO FOLDERS")
    print("="*70)
    print(f"\nSource: {source_folder}\n")
    
    # Statistics
    model_counts = defaultdict(int)
    model_folders = defaultdict(list)
    unknown_folders = []
    total_files = 0
    
    # Walk through all subdirectories
    for root, dirs, files in os.walk(source_folder):
        audio_files = [f for f in files if f.lower().endswith(('.wav', '.mp3', '.flac', '.ogg', '.m4a'))]
        
        if not audio_files:
            continue
        
        # Detect model from path
        path_lower = root.lower()
        model_name = ModelDetector.extract_model_name(path_lower)
        
        # Count files
        file_count = len(audio_files)
        model_counts[model_name] += file_count
        model_folders[model_name].append({
            'path': root,
            'count': file_count
        })
        total_files += file_count
        
        # Track unknown folders
        if model_name == 'unknown_model':
            unknown_folders.append({
                'path': root,
                'count': file_count,
                'sample_files': audio_files[:3]  # First 3 files as examples
            })
    
    # Print results
    print("📊 MODEL DETECTION RESULTS")
    print("="*70)
    
    # Sort by count (descending)
    sorted_models = sorted(model_counts.items(), key=lambda x: x[1], reverse=True)
    
    print(f"\n{'Model Name':<30} {'Files':>10} {'Percentage':>12}")
    print("-"*70)
    
    for model, count in sorted_models:
        percentage = (count / total_files * 100) if total_files > 0 else 0
        marker = "⚠️ " if model == 'unknown_model' else "✓ "
        print(f"{marker}{model:<28} {count:>10,} {percentage:>11.1f}%")
    
    print("-"*70)
    print(f"{'TOTAL':<30} {total_files:>10,} {100.0:>11.1f}%")
    
    # Detailed unknown model information
    if unknown_folders:
        print("\n" + "="*70)
        print("⚠️  UNKNOWN MODEL FOLDERS (Detailed)")
        print("="*70)
        print(f"\nFound {len(unknown_folders)} folder(s) with unknown models:")
        print(f"Total unknown model files: {model_counts['unknown_model']:,}\n")
        
        for i, folder_info in enumerate(unknown_folders, 1):
            print(f"\n{i}. Folder: {folder_info['path']}")
            print(f"   Files: {folder_info['count']}")
            print(f"   Sample files:")
            for sample_file in folder_info['sample_files']:
                print(f"     - {sample_file}")
            
            # Suggest possible model name
            folder_name = Path(folder_info['path']).name.lower()
            print(f"   Folder name: '{Path(folder_info['path']).name}'")
            
            # Check for any keywords
            has_keywords = ModelDetector.has_known_keyword(folder_info['path'].lower())
            if has_keywords:
                print(f"   ⚠️  Contains known keywords but not matched properly")
            else:
                print(f"   ℹ️  No known model keywords found")
    
    # Known models summary
    known_count = total_files - model_counts['unknown_model']
    unknown_count = model_counts['unknown_model']
    
    print("\n" + "="*70)
    print("📈 SUMMARY")
    print("="*70)
    print(f"\nTotal audio files: {total_files:,}")
    print(f"Known models: {known_count:,} files ({known_count/total_files*100:.1f}%)")
    print(f"Unknown models: {unknown_count:,} files ({unknown_count/total_files*100:.1f}%)")
    print(f"\nUnique models detected: {len(model_counts)}")
    print(f"  - Known: {len([m for m in model_counts.keys() if m != 'unknown_model'])}")
    print(f"  - Unknown: {1 if 'unknown_model' in model_counts else 0}")
    
    # Recommendations
    if unknown_count > 0:
        print("\n" + "="*70)
        print("💡 RECOMMENDATIONS")
        print("="*70)
        print("\nTo properly classify unknown model files:")
        print("1. Review the folder names listed above")
        print("2. Identify the AI model/service used")
        print("3. Update the ModelDetector.extract_model_name() method in:")
        print("   - create_deepfake_dataset.py")
        print("   - Add detection logic for the new model")
        print("\nExample:")
        print("   if 'your_model_name' in path_lower:")
        print("       return 'your_model_name'")
    
    print("\n" + "="*70)


def scan_all_folders():
    """Scan all potential AI audio folders"""
    
    folders_to_check = [
        'AI Genrated audio',
        'voice clone'
    ]
    
    print("="*70)
    print("🔍 COMPREHENSIVE SCAN")
    print("="*70)
    
    all_unknown = []
    
    for folder in folders_to_check:
        if not os.path.exists(folder):
            print(f"\n⚠️  Folder not found: {folder}")
            continue
        
        print(f"\n📂 Scanning: {folder}")
        print("-"*70)
        
        folder_unknown = 0
        folder_total = 0
        
        for root, dirs, files in os.walk(folder):
            audio_files = [f for f in files if f.lower().endswith(('.wav', '.mp3', '.flac', '.ogg', '.m4a'))]
            
            if not audio_files:
                continue
            
            path_lower = root.lower()
            model_name = ModelDetector.extract_model_name(path_lower)
            
            file_count = len(audio_files)
            folder_total += file_count
            
            if model_name == 'unknown_model':
                folder_unknown += file_count
                all_unknown.append({
                    'folder': folder,
                    'path': root,
                    'count': file_count
                })
                print(f"  ⚠️  {Path(root).name}: {file_count} files (UNKNOWN)")
            else:
                print(f"  ✓  {Path(root).name}: {file_count} files ({model_name})")
        
        if folder_total > 0:
            unknown_pct = (folder_unknown / folder_total * 100)
            print(f"\n  Summary: {folder_unknown}/{folder_total} unknown ({unknown_pct:.1f}%)")
    
    # Overall summary
    if all_unknown:
        total_unknown = sum(x['count'] for x in all_unknown)
        print("\n" + "="*70)
        print(f"⚠️  TOTAL UNKNOWN MODEL FILES: {total_unknown:,}")
        print("="*70)


def main():
    """Main function"""
    print("\n" + "="*70)
    print("🎯 UNKNOWN MODEL AUDIO FILE COUNTER")
    print("="*70)
    
    # Check if AI Generated audio folder exists
    if not os.path.exists('AI Genrated audio'):
        print("\n❌ 'AI Genrated audio' folder not found!")
        print("Please ensure you're in the correct directory.")
        return
    
    # Count by model
    count_audio_files_by_model()
    
    # Comprehensive scan
    print("\n\n")
    scan_all_folders()


if __name__ == "__main__":
    main()
