# Audio Specifications

## Current Configuration

All audio files in the dataset are processed with these specifications:

### Sample Rate
```python
TARGET_SR = 22000  # 22kHz
```
✅ **22,000 Hz (22 kHz)** - Configured and ready

### Audio Format
- **Format**: WAV (Waveform Audio File Format)
- **Encoding**: PCM 16-bit (Pulse Code Modulation)
- **Channels**: Mono (1 channel)
- **Bit Depth**: 16 bits

### Duration
- **Maximum**: 12 seconds
- **Minimum**: 0.5 seconds (after silence trimming)
- **Filter**: Files > 12 seconds are excluded

### Processing
- **Silence Trimming**: Yes (beginning and end)
- **Normalization**: Yes (0.95 peak amplitude)
- **Resampling**: Yes (to 22kHz if different)

## Why 22kHz?

### Benefits

1. **Good Quality for Speech**
   - Nyquist frequency: 11kHz
   - Covers human speech range (80Hz - 8kHz)
   - Captures most speech characteristics

2. **Balanced File Size**
   - Smaller than 44.1kHz (CD quality)
   - Larger than 16kHz (telephone quality)
   - Good compromise for ML training

3. **ML Framework Compatible**
   - Works with PyTorch, TensorFlow
   - Standard for speech processing
   - Many pre-trained models use 22kHz

4. **Efficient Processing**
   - Faster than 44.1kHz
   - More detail than 16kHz
   - Optimal for deepfake detection

## Comparison: Different Sample Rates

| Sample Rate | Quality | File Size | Use Case |
|-------------|---------|-----------|----------|
| 8 kHz | Low | Smallest | Telephone |
| 16 kHz | Good | Small | Speech recognition |
| **22 kHz** ✅ | **Very Good** | **Medium** | **Speech ML** |
| 44.1 kHz | Excellent | Large | Music (CD) |
| 48 kHz | Excellent | Larger | Professional audio |

## Technical Details

### Frequency Response
```
Sample Rate: 22,000 Hz
Nyquist Frequency: 11,000 Hz
Frequency Range: 0 - 11,000 Hz
```

### Human Speech Range
```
Fundamental Frequency: 80 - 250 Hz
Formants: 500 - 3,500 Hz
Fricatives: 2,000 - 8,000 Hz
```

**22kHz covers all speech frequencies** ✅

### File Size Calculation

For 10 seconds of audio:
```
Sample Rate: 22,000 Hz
Bit Depth: 16 bits = 2 bytes
Channels: 1 (mono)

Size = 22,000 × 2 × 10 = 440,000 bytes ≈ 430 KB
```

For comparison:
- 16 kHz: ~312 KB (10s)
- 22 kHz: ~430 KB (10s) ✅
- 44.1 kHz: ~860 KB (10s)

## Processing Pipeline

### Step 1: Load Audio
```python
audio_segment = AudioSegment.from_file(input_path)
```

### Step 2: Trim Silence
```python
audio_segment = AudioProcessor.trim_silence(audio_segment)
```

### Step 3: Convert to Mono
```python
if audio_segment.channels > 1:
    audio_segment = audio_segment.set_channels(1)
```

### Step 4: Resample to 22kHz
```python
audio_segment = audio_segment.set_frame_rate(22000)
```

### Step 5: Normalize
```python
audio = audio / np.abs(audio).max() * 0.95
```

### Step 6: Save as WAV
```python
sf.write(output_path, audio, 22000, subtype='PCM_16')
```

## Verification

After dataset creation, you can verify the sample rate:

### Using Python
```python
import librosa
import soundfile as sf

# Method 1: librosa
audio, sr = librosa.load('audio.wav', sr=None)
print(f"Sample rate: {sr} Hz")  # Should be 22000

# Method 2: soundfile
info = sf.info('audio.wav')
print(f"Sample rate: {info.samplerate} Hz")  # Should be 22000
```

### Using Command Line (ffprobe)
```bash
ffprobe -i audio.wav -show_streams -select_streams a:0 2>&1 | grep sample_rate
# Output: sample_rate=22000
```

### Using SoX
```bash
soxi audio.wav
# Sample Rate : 22000
```

## Metadata

The sample rate is stored in the combined metadata:

```json
{
  "dataset_name": "dataset1",
  "sample_rate": 22000,
  "max_duration": 12.0,
  "silence_trimmed": true
}
```

## Quality Assurance

All audio files are validated to ensure:
- ✅ Sample rate is exactly 22,000 Hz
- ✅ Format is WAV PCM 16-bit
- ✅ Channels are mono (1)
- ✅ No NaN or Inf values
- ✅ Duration ≤ 12 seconds
- ✅ Properly normalized

## ML Framework Usage

### PyTorch
```python
import torchaudio

# Load audio
waveform, sample_rate = torchaudio.load('audio.wav')
assert sample_rate == 22000  # Verify

# Resample if needed (shouldn't be necessary)
if sample_rate != 22000:
    resampler = torchaudio.transforms.Resample(sample_rate, 22000)
    waveform = resampler(waveform)
```

### TensorFlow
```python
import tensorflow as tf

# Load audio
audio_binary = tf.io.read_file('audio.wav')
audio, sample_rate = tf.audio.decode_wav(audio_binary)
# sample_rate will be 22000
```

### Librosa
```python
import librosa

# Load audio at 22kHz
audio, sr = librosa.load('audio.wav', sr=22000)
assert sr == 22000  # Verify
```

## Feature Extraction Examples

### MFCCs at 22kHz
```python
import librosa

audio, sr = librosa.load('audio.wav', sr=22000)
mfccs = librosa.feature.mfcc(
    y=audio, 
    sr=22000, 
    n_mfcc=40,
    n_fft=2048,
    hop_length=512
)
```

### Mel-Spectrogram at 22kHz
```python
mel_spec = librosa.feature.melspectrogram(
    y=audio,
    sr=22000,
    n_mels=128,
    fmax=11000  # Nyquist frequency
)
```

### Spectrogram at 22kHz
```python
D = librosa.stft(audio, n_fft=2048, hop_length=512)
S_db = librosa.amplitude_to_db(np.abs(D), ref=np.max)
```

## Summary

✅ **Sample Rate**: 22,000 Hz (22 kHz)
✅ **Format**: WAV PCM 16-bit
✅ **Channels**: Mono
✅ **Duration**: ≤ 12 seconds
✅ **Silence**: Trimmed
✅ **Normalized**: Yes (0.95 peak)
✅ **Quality**: Very good for speech
✅ **File Size**: Medium (~430 KB per 10s)
✅ **ML Ready**: Compatible with all frameworks

---

**The audio is configured correctly at 22kHz and ready for deepfake detection training!**
