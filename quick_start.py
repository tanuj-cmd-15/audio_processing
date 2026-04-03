#!/usr/bin/env python3
"""
Quick start script - Interactive guide for dataset creation
"""

import os
import sys
import subprocess


def check_dependencies():
    """Check if required packages are installed"""
    print("🔍 Checking dependencies...")
    
    required = ['librosa', 'soundfile', 'numpy', 'pydub']
    missing = []
    
    for package in required:
        try:
            __import__(package)
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} (missing)")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages: {', '.join(missing)}")
        response = input("\nInstall missing packages? (yes/no): ")
        if response.lower() == 'yes':
            print("\nInstalling packages...")
            subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing)
            print("\n✅ Packages installed!")
        else:
            print("\n❌ Cannot proceed without required packages.")
            print("Install manually with: pip install " + " ".join(missing))
            return False
    else:
        print("\n✅ All dependencies installed!")
    
    return True


def check_source_folders():
    """Check if source folders exist"""
    print("\n🔍 Checking source folders...")
    
    folders = ['real recordings', 'AI Genrated audio', 'voice clone']
    found = []
    
    for folder in folders:
        if os.path.exists(folder):
            # Count audio files
            count = 0
            for root, dirs, files in os.walk(folder):
                count += len([f for f in files if f.lower().endswith(('.wav', '.mp3', '.flac', '.ogg', '.m4a'))])
            
            if count > 0:
                print(f"  ✓ {folder} ({count} audio files)")
                found.append(folder)
            else:
                print(f"  ⚠ {folder} (no audio files found)")
        else:
            print(f"  ✗ {folder} (not found)")
    
    if not found:
        print("\n❌ No source folders with audio files found!")
        print("\nPlease organize your audio files in these folders:")
        print("  - real recordings/")
        print("  - AI Genrated audio/")
        print("  - voice clone/ (optional)")
        return False
    
    print(f"\n✅ Found {len(found)} source folder(s) with audio files")
    return True


def show_menu():
    """Show interactive menu"""
    print("\n" + "="*70)
    print("🎯 AUDIO DEEPFAKE DETECTION DATASET - QUICK START")
    print("="*70)
    
    print("\nWhat would you like to do?")
    print("\n1. Create new dataset")
    print("2. Validate existing dataset")
    print("3. View dataset statistics")
    print("4. Run example usage")
    print("5. Check dependencies")
    print("6. Exit")
    
    choice = input("\nEnter your choice (1-6): ").strip()
    return choice


def create_dataset():
    """Run dataset creation"""
    print("\n" + "="*70)
    print("📦 CREATING DATASET")
    print("="*70)
    
    if not check_source_folders():
        return
    
    print("\nThis will:")
    print("  • Scan all source folders")
    print("  • Convert audio to WAV format (16kHz, mono)")
    print("  • Filter files by duration (≤ 12 seconds)")
    print("  • Remove corrupt files")
    print("  • Split into train/dev/eval (70%/15%/15%)")
    print("  • Generate metadata files")
    
    response = input("\nProceed with dataset creation? (yes/no): ")
    
    if response.lower() == 'yes':
        print("\n🚀 Starting dataset creation...\n")
        subprocess.run([sys.executable, 'create_deepfake_dataset.py'])
    else:
        print("\n❌ Dataset creation cancelled.")


def validate_dataset():
    """Run dataset validation"""
    print("\n" + "="*70)
    print("🔍 VALIDATING DATASET")
    print("="*70)
    
    if not os.path.exists('deepfake_detection_dataset'):
        print("\n❌ Dataset not found: deepfake_detection_dataset/")
        print("Please create the dataset first (option 1).")
        return
    
    print("\n🚀 Starting validation...\n")
    subprocess.run([sys.executable, 'validate_dataset.py'])


def view_statistics():
    """View dataset statistics"""
    print("\n" + "="*70)
    print("📊 DATASET STATISTICS")
    print("="*70)
    
    if not os.path.exists('deepfake_detection_dataset'):
        print("\n❌ Dataset not found: deepfake_detection_dataset/")
        print("Please create the dataset first (option 1).")
        return
    
    print("\n")
    subprocess.run([sys.executable, 'view_statistics.py'])


def run_example():
    """Run example usage"""
    print("\n" + "="*70)
    print("💡 EXAMPLE USAGE")
    print("="*70)
    
    if not os.path.exists('deepfake_detection_dataset'):
        print("\n❌ Dataset not found: deepfake_detection_dataset/")
        print("Please create the dataset first (option 1).")
        return
    
    print("\n🚀 Running example...\n")
    subprocess.run([sys.executable, 'example_usage.py'])


def main():
    """Main function"""
    print("\n" + "="*70)
    print("👋 WELCOME TO AUDIO DEEPFAKE DETECTION DATASET BUILDER")
    print("="*70)
    
    # Check dependencies first
    if not check_dependencies():
        return
    
    # Interactive menu loop
    while True:
        choice = show_menu()
        
        if choice == '1':
            create_dataset()
        elif choice == '2':
            validate_dataset()
        elif choice == '3':
            view_statistics()
        elif choice == '4':
            run_example()
        elif choice == '5':
            check_dependencies()
        elif choice == '6':
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid choice. Please enter 1-6.")
        
        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
