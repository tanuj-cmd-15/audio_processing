# AI Model Allocation Strategy

## Overview

The dataset builder now uses a **fixed allocation strategy** for AI models to ensure proper evaluation:

- **Train**: Gets most AI models (remaining after dev/eval allocation)
- **Dev**: Gets exactly **2 AI models** (unseen during training)
- **Eval**: Gets exactly **2 AI models** (unseen during training)

## Why This Matters

### Problem with Proportional Split
```
If we have 10 AI models and split 70/10/20:
- Train: 7 models
- Dev: 1 model    ← Too few for robust validation
- Eval: 2 models  ← Limited evaluation
```

### Solution: Fixed Allocation
```
With 10 AI models:
- Train: 6 models  (60%)
- Dev: 2 models    (20%) ← Fixed, ensures diversity
- Eval: 2 models   (20%) ← Fixed, ensures diversity
```

## Allocation Strategy

### Step 1: Shuffle AI Models
```python
models = ['azure_aarohi', 'azure_manohar', 'coqui_xtts', 'meta_mms', 
          'elevenlabs', 'sarvam_ai', 'camb_ai', 'gtts', 'notebook_lm', 'indic_tts']
random.shuffle(models)
```

### Step 2: Fixed Allocation
```python
dev_models = models[0:2]    # First 2 models
eval_models = models[2:4]   # Next 2 models
train_models = models[4:]   # Remaining models
```

### Step 3: Verify Disjoint
```python
assert train_models ∩ dev_models = ∅
assert train_models ∩ eval_models = ∅
assert dev_models ∩ eval_models = ∅
```

## Example Allocation

### Scenario: 10 AI Models Available

**Available models:**
1. azure_aarohi (5090 files)
2. azure_manohar (5090 files)
3. meta_mms (5574 files)
4. camb_ai (3247 files)
5. sarvam_ai (2410 files)
6. elevenlabs (274 files)
7. coqui_xtts_vc (198 files)
8. gtts (193 files)
9. notebook_lm (166 files)
10. coqui_xtts (99 files)

**After shuffling and allocation:**

```
Train (6 models):
  - azure_aarohi: 5090 files
  - meta_mms: 5574 files
  - camb_ai: 3247 files
  - sarvam_ai: 2410 files
  - gtts: 193 files
  - coqui_xtts: 99 files
  Total: 16,613 files

Dev (2 models):
  - azure_manohar: 5090 files
  - elevenlabs: 274 files
  Total: 5,364 files

Eval (2 models):
  - coqui_xtts_vc: 198 files
  - notebook_lm: 166 files
  Total: 364 files
```

## Benefits

### 1. Robust Validation
- Dev has 2 different AI models
- Can test generalization across models
- More reliable hyperparameter tuning

### 2. Comprehensive Evaluation
- Eval has 2 different AI models
- Tests model's ability to detect unseen AI systems
- More credible performance metrics

### 3. Realistic Testing
- Simulates real-world scenario
- New AI models appear constantly
- Model must generalize to unseen systems

### 4. Balanced Coverage
- Each split has multiple models
- Reduces bias from single model
- Better statistical significance

## Real Speaker Allocation

Real speakers still use **proportional allocation** based on target ratios:

```
Target: 70% train, 10% dev, 20% eval

With 150 real speakers:
- Train: ~105 speakers (70%)
- Dev: ~22 speakers (10%)
- Eval: ~23 speakers (20%)
```

This ensures:
- Sufficient speakers in each split
- Proportional to target ratios
- Disjoint property maintained

## Minimum Requirements

### For AI Models
- **Minimum**: 6 AI models total
  - 2 for dev
  - 2 for eval
  - 2+ for train

- **Recommended**: 8+ AI models
  - Allows more models in train
  - Better training diversity

### Fallback Behavior

If fewer than 6 AI models available:
```python
if len(ai_models) < 6:
    print("Warning: Only X AI models available")
    # Falls back to proportional split
    # May result in 1 model per split
```

## Console Output

When running the script, you'll see:

```
📊 dataset1 Speaker/Model Groups:
  Real speakers: 150
  AI models: 10

  AI Models allocation:
    Train: 6 models (16613 files)
    Dev:   2 models (5364 files)
    Eval:  2 models (364 files)

📊 dataset1 Disjoint Split:
  Train: 17234 files (68.9%)
    - Real speakers: 105
    - AI models: 6
  Dev:   3012 files (12.1%)
    - Real speakers: 22 (UNSEEN)
    - AI models: 2 (UNSEEN)
  Eval:  4754 files (19.0%)
    - Real speakers: 23 (UNSEEN)
    - AI models: 2 (UNSEEN)

✅ Verified: All splits are DISJOINT (no speaker/model overlap)
```

## Impact on Split Ratios

### File Distribution May Vary

Because we allocate exactly 2 models to dev and eval, the file distribution depends on which models are selected:

**Example 1: Large models in dev/eval**
```
Train: 60% of files (6 small models)
Dev:   25% of files (2 large models)
Eval:  15% of files (2 medium models)
```

**Example 2: Small models in dev/eval**
```
Train: 85% of files (6 large models)
Dev:   8% of files (2 small models)
Eval:  7% of files (2 small models)
```

**This is acceptable** because:
- Disjoint property is maintained
- Each split has sufficient diversity
- Model generalization is properly tested

## Comparison: Old vs New

### Old Approach (Proportional)
```
10 models split 70/10/20:
- Train: 7 models
- Dev: 1 model    ← Limited
- Eval: 2 models
```

**Problems:**
- Dev has only 1 model
- Limited validation diversity
- May not catch overfitting

### New Approach (Fixed)
```
10 models with fixed allocation:
- Train: 6 models
- Dev: 2 models   ← Better
- Eval: 2 models
```

**Benefits:**
- Dev has 2 models for robust validation
- Eval has 2 models for comprehensive testing
- Better generalization assessment

## Configuration

The allocation is automatic, but you can modify it in the code:

```python
# In split_speakers_disjoint method
if is_ai:
    # Current: 2 models for dev, 2 for eval
    dev_speakers = speakers[:2]
    eval_speakers = speakers[2:4]
    train_speakers = speakers[4:]
    
    # To change to 3 models for dev, 3 for eval:
    # dev_speakers = speakers[:3]
    # eval_speakers = speakers[3:6]
    # train_speakers = speakers[6:]
```

## Best Practices

1. **Have 8+ AI models** for optimal results
2. **Accept ratio flexibility** - exact percentages less important than model diversity
3. **Verify disjoint property** - always check the console output
4. **Test on both dev and eval** - use dev for tuning, eval for final assessment
5. **Document which models** are in which split for reproducibility

## Summary

The fixed allocation strategy ensures:
- ✅ Dev gets exactly 2 AI models (unseen)
- ✅ Eval gets exactly 2 AI models (unseen)
- ✅ Train gets remaining models
- ✅ All splits are disjoint
- ✅ Proper generalization testing
- ✅ Robust validation and evaluation

This is the **correct approach** for building a deepfake detection dataset with proper model generalization testing!
