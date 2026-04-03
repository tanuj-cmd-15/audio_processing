# Disjoint Splits Explained

## What Are Disjoint Splits?

**Disjoint splits** mean that speakers and AI models in the training set do NOT appear in the dev or eval sets. This ensures proper generalization testing.

## Why Is This Important?

### ❌ Without Disjoint Splits (Bad)
```
Train:  Speaker A (100 files), Model X (50 files)
Dev:    Speaker A (20 files), Model X (10 files)  ← SAME speakers/models!
Eval:   Speaker A (30 files), Model X (15 files)  ← SAME speakers/models!
```

**Problem:** The model has seen these speakers/models during training, so it's not truly testing generalization.

### ✅ With Disjoint Splits (Good)
```
Train:  Speaker A (100 files), Model X (50 files)
Dev:    Speaker B (20 files), Model Y (10 files)  ← DIFFERENT speakers/models!
Eval:   Speaker C (30 files), Model Z (15 files)  ← DIFFERENT speakers/models!
```

**Benefit:** The model must generalize to completely unseen speakers and AI models.

## How It Works

### Step 1: Group by Speaker/Model

**Real Audio:**
```
Speaker 1: [file1.wav, file2.wav, file3.wav, ...]
Speaker 2: [file10.wav, file11.wav, ...]
Speaker 3: [file20.wav, file21.wav, ...]
...
```

**AI Audio:**
```
azure_aarohi: [file100.wav, file101.wav, ...]
azure_manohar: [file200.wav, file201.wav, ...]
coqui_xtts: [file300.wav, file301.wav, ...]
...
```

### Step 2: Split Speakers/Models (Not Files)

Instead of randomly splitting files, we split entire speaker/model groups:

```
Train Speakers: [Speaker 1, Speaker 2, Speaker 5, ...]
Dev Speakers:   [Speaker 3, Speaker 6, ...]
Eval Speakers:  [Speaker 4, Speaker 7, ...]

Train Models: [azure_aarohi, coqui_xtts, ...]
Dev Models:   [azure_manohar, meta_mms, ...]
Eval Models:  [elevenlabs, sarvam_ai, ...]
```

### Step 3: Assign All Files from Each Speaker/Model

```
Train: All files from Speaker 1, 2, 5 + All files from azure_aarohi, coqui_xtts
Dev:   All files from Speaker 3, 6 + All files from azure_manohar, meta_mms
Eval:  All files from Speaker 4, 7 + All files from elevenlabs, sarvam_ai
```

### Step 4: Verify No Overlap

```python
assert train_speakers ∩ dev_speakers = ∅  # Empty set
assert train_speakers ∩ eval_speakers = ∅
assert dev_speakers ∩ eval_speakers = ∅

assert train_models ∩ dev_models = ∅
assert train_models ∩ eval_models = ∅
assert dev_models ∩ eval_models = ∅
```

## Split Ratio Flexibility

### Target Ratios vs Actual Ratios

**Target:** 70% train, 10% dev, 20% eval

**Actual:** May vary slightly (e.g., 68% / 12% / 20%) because we split by speakers/models, not individual files.

**Example:**
```
Speaker A has 1000 files
Speaker B has 500 files
Speaker C has 300 files

If we assign:
- Train: Speaker A (1000 files) = 55.6%
- Dev:   Speaker B (500 files) = 27.8%
- Eval:  Speaker C (300 files) = 16.7%

This is different from 70/10/20, but ensures disjoint splits!
```

### Greedy Assignment Algorithm

The script uses a greedy algorithm to get as close as possible to target ratios:

```python
for each speaker/model:
    calculate how much each split needs
    assign to the split that needs the most files
```

This balances between:
- Maintaining disjoint splits (priority)
- Getting close to target ratios (best effort)

## Benefits

### 1. True Generalization Testing
- Model must work on completely unseen speakers
- Model must detect completely unseen AI models
- More realistic evaluation

### 2. Prevents Overfitting
- Can't memorize specific speaker characteristics
- Can't memorize specific model artifacts
- Forces learning of general patterns

### 3. Better Research
- More rigorous evaluation
- Publishable results
- Industry-standard practice

### 4. Real-World Performance
- Simulates deployment scenario
- New speakers will appear in production
- New AI models will appear in production

## Example Output

```
📊 dataset1 Speaker/Model Groups:
  Real speakers: 150
  AI models: 10

📊 dataset1 Disjoint Split:
  Train: 17234 files (68.9%)
    - Real speakers: 105
    - AI models: 7
  Dev:   3012 files (12.1%)
    - Real speakers: 22 (UNSEEN)
    - AI models: 2 (UNSEEN)
  Eval:  4754 files (19.0%)
    - Real speakers: 23 (UNSEEN)
    - AI models: 1 (UNSEEN)

✅ Verified: All splits are DISJOINT (no speaker/model overlap)
```

## Verification

The script automatically verifies disjoint splits:

```python
# Check real speakers
train_speakers = {spk1, spk2, spk3, ...}
dev_speakers = {spk10, spk11, ...}
eval_speakers = {spk20, spk21, ...}

assert len(train_speakers & dev_speakers) == 0  ✅
assert len(train_speakers & eval_speakers) == 0  ✅
assert len(dev_speakers & eval_speakers) == 0  ✅

# Check AI models
train_models = {azure_aarohi, coqui_xtts, ...}
dev_models = {azure_manohar, meta_mms, ...}
eval_models = {elevenlabs, sarvam_ai, ...}

assert len(train_models & dev_models) == 0  ✅
assert len(train_models & eval_models) == 0  ✅
assert len(dev_models & eval_models) == 0  ✅
```

## Voice Cloning Handling

Voice cloning files are treated as separate "models":

```
voice_clone_1: [files from voice clone folder 1]
voice_clone_2: [files from voice clone folder 2]
...
```

Each voice clone instance is treated as a unique model and split accordingly.

## Comparison: File-Level vs Speaker-Level Splits

### File-Level Split (❌ Not Used)
```
All files: [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10]
           (Speaker A: f1-f5, Speaker B: f6-f10)

Random split:
Train: [f1, f3, f6, f8, f10]  ← Mix of A and B
Dev:   [f2, f7]               ← Mix of A and B
Eval:  [f4, f5, f9]           ← Mix of A and B

Problem: Both speakers appear in all splits!
```

### Speaker-Level Split (✅ Used)
```
Speakers: [Speaker A, Speaker B]

Split speakers:
Train: Speaker A → [f1, f2, f3, f4, f5]
Dev:   Speaker B → [f6, f7, f8]
Eval:  (need more speakers)

Benefit: Speaker B never seen during training!
```

## Impact on Model Training

### Without Disjoint Splits
```
Training: Model learns Speaker A's voice characteristics
Testing:  Model sees Speaker A again → Easy! → Overestimated performance
```

### With Disjoint Splits
```
Training: Model learns Speaker A's voice characteristics
Testing:  Model sees Speaker B (never seen before) → Harder! → True performance
```

## Best Practices

1. **Always use disjoint splits** for research and production
2. **Accept ratio flexibility** - exact 70/10/20 is less important than disjoint property
3. **Verify after creation** - check the statistics output
4. **Document in papers** - mention that splits are speaker/model disjoint
5. **Test generalization** - this is the whole point!

## Common Questions

### Q: Why not exactly 70/10/20?
**A:** Because we split by speakers/models, not files. A speaker might have 1000 files, so we can't split them. We get as close as possible while maintaining disjoint property.

### Q: What if I have very few speakers?
**A:** You might get unbalanced splits. Consider:
- Collecting more data
- Using cross-validation
- Accepting the imbalance

### Q: Can I manually control which speakers go where?
**A:** Yes, but the script does it automatically. You can modify the code if needed.

### Q: What about gender balance?
**A:** The script tries to maintain gender balance within the overall real/AI ratio, but disjoint property takes priority.

### Q: How do I know it worked?
**A:** Check the output:
```
✅ Verified: All splits are DISJOINT (no speaker/model overlap)
```

## Technical Details

### Speaker Key Format

```python
speaker_key = f"{source_type}_{gender}_{identifier}"

Examples:
- "real_male_spk_speaker_001"
- "ai_tts_female_azure_aarohi"
- "voice_clone_male_voice_clone"
```

### Grouping Logic

```python
speaker_groups = defaultdict(list)
for file_info in files:
    speaker_groups[file_info['speaker_key']].append(file_info)
```

### Greedy Assignment

```python
for speaker in speakers:
    file_count = speaker_file_counts[speaker]
    
    # Calculate need for each split
    train_need = target_train - train_count
    dev_need = target_dev - dev_count
    eval_need = target_eval - eval_count
    
    # Assign to split with highest need
    if train_need >= dev_need and train_need >= eval_need:
        train_speakers.append(speaker)
        train_count += file_count
    elif dev_need >= eval_need:
        dev_speakers.append(speaker)
        dev_count += file_count
    else:
        eval_speakers.append(speaker)
        eval_count += file_count
```

## Summary

**Disjoint splits ensure:**
- ✅ Speakers in train ≠ speakers in dev/eval
- ✅ AI models in train ≠ AI models in dev/eval
- ✅ True generalization testing
- ✅ Realistic performance evaluation
- ✅ Research-grade dataset quality

**Trade-off:**
- ⚠️ Split ratios may vary from exact targets
- ⚠️ Acceptable variation: ±5-10% from target

**Result:**
- 🎯 High-quality dataset for deepfake detection research
- 🎯 Proper evaluation of model generalization
- 🎯 Industry-standard best practices

---

**This is the correct way to create train/dev/eval splits for speaker-dependent tasks!**
