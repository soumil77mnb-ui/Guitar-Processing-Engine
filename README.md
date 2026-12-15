# Guitar Tone Matching Engine

Give it a reference guitar tone and a clean guitar recording. It searches for pedal settings (drive, EQ, cabinet, reverb) that make the clean guitar sound like the reference, using an LLM agent, local search, or both.

Built as a hands-on project after the DeepLearning.AI *Agentic AI* course, to test where an LLM agent actually helps and where a simple algorithm does better.

## How it works

```
reference audio ──> fingerprint ──┐
                                  ├─> distance score ──> search (agent / local search) ──> best knobs
clean audio ──> effects chain ────┘                                ▲                         │
                  ▲                                                └──── feedback loop ──────┘
                  └──────────────────── knobs ────────────────────────────────────────────────┘
```

1. **Effects chain** (`effects.py`): compressor, drive, EQ, cabinet, reverb, built with Spotify's `pedalboard`. Pedal order is data, so chains can be reordered.
2. **Fingerprint** (`fingerprint.py`): describes a tone with numbers: a 24-band mel spectrum shape, brightness (spectral centroid), noisiness (spectral flatness) and squash (crest factor).
3. **Distance** (`distance.py`): one weighted score for how far two tones are. Lower is closer.
4. **Search methods**
   - **Random search** (`baseline.py`): try random settings, keep the best.
   - **LLM agent** (`agent.py`, `loop.py`): Gemini proposes knob values, sees the result and the score breakdown, and adjusts (reflection loop).
   - **Local search** (`refine.py`): small random nudges around the current best, kept only if the score improves.
   - **Hybrid**: agent for direction, local search for precision.

## Results

Evaluated on synthetic targets: the clean clip processed with random hidden settings, so the correct answer is known.

| Method | Avg. score (lower is better) | LLM calls |
|---|---|---|
| Random search, 50 tries | 1.96 | 0 |
| Random search, 200 tries | 1.47 | 0 |
| LLM agent alone | 5.81 | ~5 |
| Hybrid (agent + local search) | 1.43 | ~5 |
| **Local search alone** | **1.09** | **0** |

*3 targets. See `results/eval_results.json`.*

## Findings

1. **For continuous knobs with a smooth score, plain local search beat the LLM.** It needed no API calls and scored best. The agent alone struggled to fine-tune numbers from six summary measurements.
2. **The LLM was useful for intent, not precision.** On a real reference that plays different notes, numbers alone reached a lower score by faking the tone with extreme EQ (drive 11.5, bass -12, treble +11). A four-word hint ("crunchy, driven rhythm tone") led the agent to the right drive (about 21). Distortion and dynamics then matched almost exactly (noisiness 0.05, squash 0.09). **A lower score did not mean a better sound.**
3. **A rounding bug was hiding the most important clue.** Noisiness values were around 0.00002 and rounded to 0.0 in the prompt, so the agent could not see distortion. Scaling it fixed the single-target score from 5.99 to 1.28.
4. **Some knobs are nearly invisible to the score.** Sweeping each knob across its range (`sensitivity.py`):

   | Knob | Max score change |
   |---|---|
   | treble | 16.4 |
   | drive | 12.6 |
   | mid | 10.9 |
   | cabinet | 6.4 |
   | bass | 3.5 |
   | reverb | 0.4 |

   A listening check suggested reverb and low bass also change the sound only slightly after heavy drive in this chain, so the method is judged on how close the sound is, not on recovering exact knob values.
5. **Different notes confuse the match.** Two halves of the same clean recording, with no effects, already score 5.2 apart. When the reference plays different notes, the search uses EQ to compensate for the notes, and the correct settings can score worse than wrong ones.

## Limitations

- Simple chain: one generic distortion, a 3-band EQ and a low-pass "cabinet". Real amps, cabinets and microphones add colour this chain cannot reproduce.
- The fingerprint averages over the whole clip, so time-based effects like reverb are barely measured.
- Works best when the reference and the clean clip play similar material.
- Small evaluation (3 synthetic targets, 1 real reference).

## Project structure

```
src/
  config.py          paths and constants
  audio_io.py        load, normalize and save audio
  effects.py         effects chain (any pedal order)
  fingerprint.py     tone description as numbers
  distance.py        weighted distance score
  targets.py         synthetic targets with known settings
  baseline.py        random search
  llm.py             LLM wrapper (Gemini), with retries
  agent.py           prompts and parsing for the agent
  loop.py            reflection loop with early stopping
  refine.py          local search
  logger.py          saves every run as JSON
  evaluate.py        compares all methods
  sensitivity.py     how much each knob moves the score
  demo.py            match a real reference tone
```

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
python -m pip install -r requirements.txt
```

Add a `.env` file in the project folder:
```
GEMINI_API_KEY=your-key
```

Put a clean guitar clip at `data/dry/audio.mp3` and a reference at `data/reference/patch.wav`, then from `src/`:

```bash
python targets.py      # build synthetic targets
python evaluate.py     # compare methods
python demo.py         # match the real reference
```

## Future work

- Richer chain: amp and cabinet models (VST plugins or impulse responses through `pedalboard`).
- Time-based features (decay, echo) so reverb and delay become measurable.
- Let the agent choose **which pedals and in what order**, where an LLM's judgment should matter more than for fine-tuning numbers.
- Compensate for note differences between the reference and the clean clip.

## Contributing

There is no user interface yet. If you would like to build one (upload a reference and a clean clip, press a button, hear the result and tweak the knobs), contributions are very welcome. Open an issue or a pull request.