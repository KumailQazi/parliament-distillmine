---
name: maya2-tts
description: Voice generation, multilingual audio narration, and zero-shot speech synthesis using Maya 2 Native (maya-research/maya2-native) and Maya3. Use when producing app product videos, voiceovers, streaming narration, or localized speech across 12 Indic and English languages.
---

# Maya 2 Native TTS Global Skill & Runbook

**Maya 2 Native** (`maya-research/maya2-native`) is a state-of-the-art open-weights, open-inference multilingual speech foundation model released by **Maya Research** under Apache-2.0. It delivers real-time streaming speech generation across 12 languages (11 Indic languages and English), featuring 20 built-in synthetic voice personas and cross-lingual zero-shot voice cloning.

---

## 1. Technical Architecture & Specifications

| Component | Technical Detail |
| :--- | :--- |
| **Model Repository** | `maya-research/maya2-native` (Hugging Face) |
| **Inference Library** | `maya3` (Python package & server) |
| **Backbone Architecture** | Transformer initialized from `Qwen/Qwen3-1.7B-Base` (28 layers, hidden size 2048, 16 attention heads, 8 KV heads) |
| **Depth Decoder** | Autoregressive depth decoder (~555M params) predicting codebooks 1–31 after backbone predicts codebook 0 (`cb0`) |
| **Audio Codec** | Kyutai Mimi (32 codebooks × 2,048 entries at 12.5 Hz / 80 ms audio frames) |
| **Audio Output** | 24 kHz, 16-bit / 32-bit mono speech |
| **Speaker Conditioning** | 192-dimensional SpeechBrain ECAPA-TDNN embedding + prompt-based in-context conditioning |
| **Total Parameter Count** | 2.50 Billion unique parameters (~5.0 GB weights in BF16 safetensors) |
| **Licensing** | Apache-2.0 (weights and inference engine) |
| **Benchmark Status** | Ranked **#2 on VoiceArena** for real-time Hindi TTS (Elo 1047 ± 11) |
| **Latency & Serving** | Single-stream TTFA: ~14 ms (RTF 0.137); Up to 224 concurrent streams on 1x H100 with p99 TTFA < 250 ms |

---

## 2. Supported Languages & Voice Personas

### Supported Languages (12 Languages)
`as` (Assamese) · `bn` (Bengali) · `en` (English) · `gu` (Gujarati) · `hi` (Hindi) · `kn` (Kannada) · `ml` (Malayalam) · `mr` (Marathi) · `or` (Odia) · `pa` (Punjabi) · `ta` (Tamil) · `te` (Telugu).

### Recommended Voices for Product Videos & Calm Focus

| Voice Name | Gender / Profile | Training Languages (>=1h) | Optimal Product Video Use Case |
| :--- | :--- | :--- | :--- |
| **`Vaidehi`** | Adult Female, calm & gentle | 11 languages (`bn en gu hi kn ml mr or pa ta te`) | **Calm UX, Mindful Focus, Anxiety-Free Onboarding**: Gentle guidance, ambient privacy prompts, peaceful meditation timers. |
| **`Siddhant`** | Adult Male, clear & professional | 11 languages (`bn en gu hi kn ml mr or pa ta te`) | **Tech Explainer, App Store Showcase & Architecture**: Crisp, authoritative narration for tech features, zero-telemetry USP, and product demos. |
| **`Malini`** | Mature Female, steady narrator | 11 languages (`bn en gu hi kn ml mr or pa ta te`) | Long-form audiobooks, user installation runbooks, accessibility guides. |
| **`Anirban`** | Adult Male, steady narrator | 11 languages (`bn en gu hi kn ml mr or pa ta te`) | Deep-dive feature walk-throughs, educational explainers. |
| **`Ahana`** | Young Female, bright & youthful | 11 languages (`bn en gu hi kn ml mr or pa ta te`) | Upbeat social media announcements, reels, TikTok quick tips. |
| **`Abhay`** | Adult Male, natural conversational | `en hi` | Casual, relatable peer-to-peer dialogues. |
| **`Nivedita`** | Adult Female, natural conversational | `en hi` | Relatable conversational companion check-ins. |

---

## 3. Deployment & Environment Setup

Maya 2 Native uses Triton CUDA graphs for continuous batching and low-latency decoding.
- **Hardware Requirement**: Linux with NVIDIA GPU (CUDA 12.8 driver).
  - Single seat (`max_seats=1`): ~7.7 GB steady VRAM (loading peak ~9.2 GB). Fits on 12GB+ GPUs (RTX 3060/4070/4090, A10, T4 with capacity limits, or cloud A100/H100/L4).
  - Production server (`max_seats=16-64`): 12GB - 24GB VRAM.

### Installation

```bash
# In Python 3.10-3.12 environment
pip install "maya3[server] @ git+https://github.com/MayaResearch/maya2-native" \
  --extra-index-url https://download.pytorch.org/whl/cu128
```

For offline or cached environments:
```bash
export HF_HUB_OFFLINE=1
export MAYA3_MODEL="maya-research/maya2-native"
```

---

## 4. Integration Patterns

### Pattern A: Direct Python Engine (`Maya3TTS`)

```python
import soundfile as sf
from maya3 import Maya3TTS

# Load model (max_seats controls concurrency and GPU memory reservation)
tts = Maya3TTS.from_pretrained("maya-research/maya2-native", max_seats=1)

# Generate 24kHz mono float32 audio
audio = tts.generate(
    "Welcome to Study Steady. A small step is enough. No streaks, no guilt.",
    lang="en",
    voice="Vaidehi",
    normalize=True,  # Expands numbers, dates, currency symbols
    seed=42          # Deterministic generation
)

sf.write("narration_vaidehi.wav", audio, 24000)
tts.close()
```

### Pattern B: OpenAI-Compatible Speech API Service

Maya 2 Native provides a native microservice that mimics the OpenAI audio endpoint:

```bash
# Start server on GPU host
python -m maya3.server \
  --ckpt maya-research/maya2-native \
  --host 0.0.0.0 \
  --port 8080 \
  --max-seats 8
```

Client invocation (standard OpenAI Python SDK):
```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8080/v1", api_key="unused")

with client.audio.speech.with_streaming_response.create(
    model="maya3",
    voice="Siddhant",
    input="Study Steady respects your privacy. Zero telemetry, completely offline.",
    response_format="wav",
    extra_body={"language": "en"}
) as response:
    response.stream_to_file("product_demo_siddhant.wav")
```

### Pattern C: Real-Time WebSocket Streaming

```python
from maya3 import Maya3TTS

tts = Maya3TTS.from_pretrained("maya-research/maya2-native", max_seats=1)
try:
    with open("streaming_output.pcm", "wb") as f:
        # Yields signed 16-bit PCM chunks (80ms frames) as generated
        for chunk in tts.stream(
            "Your timer has finished. Take a gentle breath before your next step.",
            lang="en",
            voice="Vaidehi",
            normalize=True
        ):
            f.write(chunk.astype("<i2", copy=False).tobytes())
finally:
    tts.close()
```

### Pattern D: Zero-Shot Cross-Lingual Voice Cloning

1. Prepare a clean 3–10s reference audio (`.wav`) with exact transcript.
2. Register and generate:

```python
import soundfile as sf
from maya3 import Maya3TTS

tts = Maya3TTS.from_pretrained("maya-research/maya2-native", max_seats=1)

tts.register_voice(
    "custom_voice",
    ref_audio="reference.wav",
    ref_text="Welcome to our calm study experience.",
    lang="en",
    mode="icl_spk"  # Combines audio tokens with ECAPA speaker embedding
)

# Speak across languages (e.g., clone speaks Hindi or Tamil)
tamil_audio = tts.generate(
    "வணக்கம், உங்கள் படிப்பு அமர்வு தயாராக உள்ளது.",
    lang="ta",
    voice="custom_voice",
    normalize=True
)
sf.write("cloned_tamil.wav", tamil_audio, 24000)
tts.close()
```

---

## 5. Audio Production Pipeline for Product Videos

1. **Script Pacing & Breathing**:
   - Maya 2 Native supports natural pauses. Use ellipses (`...`) or commas for subtle breath marks.
   - Example: *"Take a deep breath... and let's begin."*
2. **Text Normalization**:
   - Always pass `normalize=True` in Python API (HTTP server does this automatically).
   - Numbers like "25 minutes", currency like "₹0", and dates are automatically expanded into natural spoken forms.
3. **Mastering & Mixing with FFmpeg**:
   - Convert 24 kHz mono output to 48 kHz stereo with ambient music ducking:
   ```bash
   ffmpeg -y -i raw_narration.wav -i ambient_bg.wav \
     -filter_complex "[0:a]aresample=48000,volume=1.0[v]; \
                      [1:a]aresample=48000,volume=0.18[m]; \
                      [v][m]amix=inputs=2:duration=first:dropout_transition=2[out]" \
     -map "[out]" -c:a aac -b:a 192k final_product_audio.m4a
   ```
