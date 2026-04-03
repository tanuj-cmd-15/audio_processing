import os
import json

def analyze_folder_detailed(folder_path):
    """Analyze audio files with gender and speaker information"""
    if not os.path.exists(folder_path):
        return {
            'total': 0,
            'male': 0,
            'female': 0,
            'unknown': 0,
            'subfolders': [],
            'speakers': set()
        }
    
    audio_extensions = {'.wav', '.mp3', '.flac', '.ogg', '.m4a'}
    result = {
        'total': 0,
        'male': 0,
        'female': 0,
        'unknown': 0,
        'subfolders': [],
        'speakers': set()
    }
    
    # Get all subfolders
    subfolders = [d for d in os.listdir(folder_path) 
                  if os.path.isdir(os.path.join(folder_path, d))]
    
    for subfolder in subfolders:
        subfolder_path = os.path.join(folder_path, subfolder)
        subfolder_lower = subfolder.lower()
        
        # Count audio files in subfolder
        audio_count = 0
        for file in os.listdir(subfolder_path):
            if os.path.splitext(file)[1].lower() in audio_extensions:
                audio_count += 1
        
        # Determine gender
        if 'female' in subfolder_lower or 'aarohineural' in subfolder_lower:
            gender = 'female'
            result['female'] += audio_count
        elif 'male' in subfolder_lower or 'manoharneural' in subfolder_lower:
            gender = 'male'
            result['male'] += audio_count
        else:
            gender = 'unknown'
            result['unknown'] += audio_count
        
        result['total'] += audio_count
        result['speakers'].add(subfolder)
        
        result['subfolders'].append({
            'name': subfolder,
            'gender': gender,
            'count': audio_count
        })
    
    return result

def analyze_real_recordings(folder_path):
    """Analyze real recordings folder"""
    print("\n" + "="*80)
    print("REAL RECORDINGS - DETAILED ANALYSIS")
    print("="*80)
    
    if not os.path.exists(folder_path):
        print(f"Folder not found: {folder_path}")
        return
    
    result = analyze_folder_detailed(folder_path)
    
    print(f"\nTotal Audio Files: {result['total']}")
    print(f"Male: {result['male']}")
    print(f"Female: {result['female']}")
    print(f"Unknown: {result['unknown']}")
    print(f"Number of Speakers/Models: {len(result['speakers'])}")
    
    print("\n" + "-"*80)
    print(f"{'Subfolder/Speaker':<50} {'Gender':<10} {'Count':>10}")
    print("-"*80)
    
    for sub in sorted(result['subfolders'], key=lambda x: x['count'], reverse=True):
        print(f"{sub['name']:<50} {sub['gender']:<10} {sub['count']:>10}")
    
    return result

def analyze_ai_generated(folder_path):
    """Analyze AI generated audio folder"""
    print("\n" + "="*80)
    print("AI GENERATED AUDIO - DETAILED ANALYSIS")
    print("="*80)
    
    if not os.path.exists(folder_path):
        print(f"Folder not found: {folder_path}")
        return
    
    result = analyze_folder_detailed(folder_path)
    
    print(f"\nTotal Audio Files: {result['total']}")
    print(f"Male: {result['male']}")
    print(f"Female: {result['female']}")
    print(f"Unknown: {result['unknown']}")
    print(f"Number of Models/Speakers: {len(result['speakers'])}")
    
    print("\n" + "-"*80)
    print(f"{'Model/Speaker':<50} {'Gender':<10} {'Count':>10}")
    print("-"*80)
    
    for sub in sorted(result['subfolders'], key=lambda x: x['count'], reverse=True):
        print(f"{sub['name']:<50} {sub['gender']:<10} {sub['count']:>10}")
    
    return result

def analyze_voice_clone(folder_path):
    """Analyze voice clone folder"""
    print("\n" + "="*80)
    print("VOICE CLONE - DETAILED ANALYSIS")
    print("="*80)
    
    if not os.path.exists(folder_path):
        print(f"Folder not found: {folder_path}")
        return
    
    result = analyze_folder_detailed(folder_path)
    
    print(f"\nTotal Audio Files: {result['total']}")
    print(f"Male: {result['male']}")
    print(f"Female: {result['female']}")
    print(f"Unknown: {result['unknown']}")
    print(f"Number of Models/Speakers: {len(result['speakers'])}")
    
    print("\n" + "-"*80)
    print(f"{'Model/Speaker':<50} {'Gender':<10} {'Count':>10}")
    print("-"*80)
    
    for sub in sorted(result['subfolders'], key=lambda x: x['count'], reverse=True):
        print(f"{sub['name']:<50} {sub['gender']:<10} {sub['count']:>10}")
    
    return result

# Main execution
print("="*80)
print("COMPREHENSIVE AUDIO DATASET ANALYSIS")
print("="*80)

# Analyze each folder
real_data = analyze_real_recordings("real recordings")
ai_data = analyze_ai_generated("AI Genrated audio")
voice_data = analyze_voice_clone("voice clone")

# Summary
print("\n" + "="*80)
print("OVERALL SUMMARY")
print("="*80)

total_files = 0
total_male = 0
total_female = 0
total_unknown = 0
total_speakers = 0

if real_data:
    total_files += real_data['total']
    total_male += real_data['male']
    total_female += real_data['female']
    total_unknown += real_data['unknown']
    total_speakers += len(real_data['speakers'])

if ai_data:
    total_files += ai_data['total']
    total_male += ai_data['male']
    total_female += ai_data['female']
    total_unknown += ai_data['unknown']
    total_speakers += len(ai_data['speakers'])

if voice_data:
    total_files += voice_data['total']
    total_male += voice_data['male']
    total_female += voice_data['female']
    total_unknown += voice_data['unknown']
    total_speakers += len(voice_data['speakers'])

print(f"\nTotal Audio Files: {total_files}")
print(f"Total Male: {total_male}")
print(f"Total Female: {total_female}")
print(f"Total Unknown: {total_unknown}")
print(f"Total Speakers/Models: {total_speakers}")

print("\n" + "-"*80)
print(f"{'Category':<30} {'Files':>10} {'Male':>10} {'Female':>10} {'Unknown':>10} {'Speakers':>10}")
print("-"*80)

if real_data:
    print(f"{'Real Recordings':<30} {real_data['total']:>10} {real_data['male']:>10} {real_data['female']:>10} {real_data['unknown']:>10} {len(real_data['speakers']):>10}")

if ai_data:
    print(f"{'AI Generated Audio':<30} {ai_data['total']:>10} {ai_data['male']:>10} {ai_data['female']:>10} {ai_data['unknown']:>10} {len(ai_data['speakers']):>10}")

if voice_data:
    print(f"{'Voice Clone':<30} {voice_data['total']:>10} {voice_data['male']:>10} {voice_data['female']:>10} {voice_data['unknown']:>10} {len(voice_data['speakers']):>10}")

print("-"*80)
print(f"{'TOTAL':<30} {total_files:>10} {total_male:>10} {total_female:>10} {total_unknown:>10} {total_speakers:>10}")
print("="*80)

# Save to JSON
summary = {
    'real_recordings': real_data if real_data else {},
    'ai_generated': ai_data if ai_data else {},
    'voice_clone': voice_data if voice_data else {},
    'summary': {
        'total_files': total_files,
        'total_male': total_male,
        'total_female': total_female,
        'total_unknown': total_unknown,
        'total_speakers': total_speakers
    }
}

# Convert sets to lists for JSON serialization
for key in ['real_recordings', 'ai_generated', 'voice_clone']:
    if key in summary and 'speakers' in summary[key]:
        summary[key]['speakers'] = list(summary[key]['speakers'])

with open('detailed_audio_analysis.json', 'w', encoding='utf-8') as f:
    json.dump(summary, f, indent=2, ensure_ascii=False)

print("\n[SUCCESS] Detailed analysis saved to 'detailed_audio_analysis.json'")
