# Final Dataset Configuration

## Split Ratios: 60/15/25

The dataset uses a **60% / 15% / 25%** split ratio:

```
Train: 60% of data
Dev:   15% of data
Eval:  25% of data (LARGER than dev)
```

## Why Eval > Dev?

### Benefits of Larger Eval Set

1. **More Rigorous Testing**
   - Larger eval set = more reliable final metrics
   - Better statistical significance
   - More confident in reported performance

2. **Better Generalization Assessment**
   - More unseen data to test on
   - Reduces variance in final results
   - More representative of real-world performance

3. **Publication Ready**
   - Larger test sets are preferred in research
   - More credible results
   - Industry standard practice

4. **Efficient Dev Set**
   - 15% is sufficient for validation
   - Faster iteration during development
   - Still reliable for hyperparameter tuning

## Configuration Details

### Dataset1 (60% Real, 40% AI)
```python
{
    'real_ratio': 0.60,      # 60% real audio
    'ai_ratio': 0.40,        # 40% AI audio
    'train_ratio': 0.60,     # 60% train
    'dev_ratio': 0.15,       # 15% dev
    'eval_ratio': 0.25       # 25% eval (larger)
}
```

### Dataset2 (40% Real, 60% AI)
```python
{
    'real_ratio': 0.40,      # 40% real audio
    'ai_ratio': 0.60,        # 60% AI audio
    'train_ratio': 0.60,     # 60% train
    'dev_ratio': 0.15,       # 15% dev
    'eval_ratio': 0.25       # 25% eval (larger)
}
```

## Expected Distribution

### With 25,000 Total Files

```
Train: 15,000 files (60%)
Dev:   3,750 files (15%)
Eval:  6,250 files (25%) ← 1.67x larger than dev
```

### With 40,000 Total Files

```
Train: 24,000 files (60%)
Dev:   6,000 files (15%)
Eval:  10,000 files (25%) ← 1.67x larger than dev
```

## AI Model Allocation

With 10 AI models available:

```
Train: 5 models (50%)
Dev:   2 models (20%)
Eval:  3 models (30%) ← More models for comprehensive testing
```

**Note:** If 7+ models available, eval gets 3 models; otherwise 2 models.

## Real Speaker Allocation

With 150 real speakers:

```
Train: ~90 speakers (60%)
Dev:   ~22 speakers (15%)
Eval:  ~38 speakers (25%) ← More speakers for robust evaluation
```

## Comparison: Different Splits

| Split | 70/10/20 | 70/15/15 | 60/20/20 | **60/15/25** ✅ |
|-------|----------|----------|----------|-----------------|
| **Train** | 70% | 70% | 60% | 60% |
| **Dev** | 10% | 15% | 20% | 15% |
| **Eval** | 20% | 15% | 20% | **25%** ✅ |
| **Dev size** | Small | Medium | Large | Medium |
| **Eval size** | Medium | Medium | Large | **Largest** ✅ |
| **Use case** | Standard | Balanced | Equal dev/eval | **Rigorous eval** ✅ |

## Why This Configuration?

### 1. Sufficient Training (60%)
- Enough data for model learning
- Modern deep learning works well
- Quality over quantity

### 2. Efficient Dev (15%)
- Sufficient for validation
- Fast iteration
- Reliable hyperparameter tuning
- ~3,750-6,000 files is plenty

### 3. Rigorous Eval (25%)
- Largest split for final testing
- More reliable performance metrics
- Better statistical significance
- Publication-ready results
- ~6,250-10,000 files for robust evaluation

## Example Output

```
======================================================================
🎯 BUILDING DATASET1
======================================================================
Configuration:
  Real ratio: 60%
  AI ratio: 40%
  Target Train: ~60%
  Target Dev: ~15%
  Target Eval: ~25%
  Note: Actual splits may vary to ensure speaker/model disjoint sets

📊 dataset1 Balance:
  Real: 15000 files from 150 speakers (60.0%)
  AI: 10000 files from 10 models (40.0%)
  Total: 25000 files

📊 dataset1 Speaker/Model Groups:
  Real speakers: 150
  AI models: 10

  AI Models allocation (target 60/15/25):
    Train: 5 models (5000 files, 50.0%)
    Dev:   2 models (2000 files, 20.0%)
    Eval:  3 models (3000 files, 30.0%)

📊 dataset1 Disjoint Split:
  Train: 15000 files (60.0%)
    - Real speakers: 90
    - AI models: 5
  Dev:   3750 files (15.0%)
    - Real speakers: 22 (UNSEEN)
    - AI models: 2 (UNSEEN)
  Eval:  6250 files (25.0%)
    - Real speakers: 38 (UNSEEN)
    - AI models: 3 (UNSEEN)

✅ Verified: All splits are DISJOINT (no speaker/model overlap)
```

## Best Practices

### Use Dev For:
- ✅ Hyperparameter tuning
- ✅ Model selection
- ✅ Early stopping
- ✅ Architecture decisions
- ✅ Quick validation during development

### Use Eval For:
- ✅ Final performance assessment
- ✅ Reporting results in papers
- ✅ Comparing different approaches
- ✅ Publication metrics
- ✅ Deployment decision

### Never:
- ❌ Use eval for hyperparameter tuning
- ❌ Use eval for model selection
- ❌ Look at eval during development
- ❌ Make any decisions based on eval

## Statistical Significance

### Sample Size Impact

| Split | Size (25k total) | Confidence Interval | Reliability |
|-------|------------------|---------------------|-------------|
| Dev (15%) | 3,750 files | ±1.6% | Good ✅ |
| Eval (25%) | 6,250 files | ±1.2% | **Excellent** ✅ |

**Larger eval set means:**
- Tighter confidence intervals
- More reliable final metrics
- Better statistical power
- More credible results

## Real-World Benefits

### Scenario 1: Research Paper
```
With 15% dev, 25% eval:
- Dev: Quick validation during experiments
- Eval: Robust final results for publication ✅
- Reviewers trust larger test set
```

### Scenario 2: Production Deployment
```
With 15% dev, 25% eval:
- Dev: Fast iteration during development
- Eval: Confident deployment decision ✅
- More data to verify performance
```

### Scenario 3: Model Comparison
```
With 25% eval:
- Model A: 85.3% ± 0.8%
- Model B: 86.1% ± 0.7%
- Clear winner with tight confidence intervals ✅
```

## Comparison with Common Splits

### 80/10/10 (Maximum Training)
```
Train: 80% ← More training data
Dev:   10% ← Too small
Eval:  10% ← Too small
Use: When data is very limited
```

### 70/15/15 (Balanced)
```
Train: 70%
Dev:   15% ← Good
Eval:  15% ← Could be larger
Use: General purpose
```

### 60/20/20 (Equal Dev/Eval)
```
Train: 60%
Dev:   20% ← Larger than needed
Eval:  20% ← Could be larger
Use: When dev needs to be very robust
```

### 60/15/25 (Rigorous Eval) ✅
```
Train: 60% ← Sufficient
Dev:   15% ← Efficient
Eval:  25% ← Rigorous ✅
Use: Research, production, publication
```

## Summary

The **60/15/25 split** provides:

✅ **Sufficient training** (60%)
- Enough for model learning
- Modern models work well
- Quality over quantity

✅ **Efficient dev** (15%)
- Fast iteration
- Reliable validation
- Good for hyperparameter tuning
- 3,750-6,000 files is plenty

✅ **Rigorous eval** (25%)
- Largest split for testing
- More reliable metrics
- Better statistical significance
- Publication-ready results
- 6,250-10,000 files for robust evaluation

✅ **Disjoint splits**
- Speakers don't overlap
- Models don't overlap
- True generalization

✅ **AI model allocation**
- Dev: 2 models (unseen)
- Eval: 3 models (unseen, more diversity)
- Train: Remaining models

---

**This is the optimal configuration for rigorous deepfake detection research with emphasis on reliable final evaluation!**
