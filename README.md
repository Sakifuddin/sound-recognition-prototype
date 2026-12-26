# Math Fair Sound Recognition

A Python math-fair project showing how sound can be turned into numbers and recognized. It uses **MFCC features** and a **K-nearest-neighbors (KNN) classifier** for a small set of recorded sounds, and includes a separate offline speech assistant built with Vosk.

The project is educational and experimental. Its recording set is small and uneven, so the saved model is not a dependable general-purpose speech or sound recognizer.

[![License: MIT](https://img.shields.io/badge/License-MIT-3b82f6.svg)](LICENSE)
[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?logo=python&logoColor=white)](requirements.txt)

**Project page:** <https://sakifuddin.github.io/sound-recognition-prototype/> · **Research notes:** <https://sakifuddin.github.io/sound-recognition-prototype/notes/> · **Source:** <https://github.com/Sakifuddin/sound-recognition-prototype>

![Live sound-recognition dashboard](plots/dashboard.png)

## Results

Running `scripts/train_sound_classifier.py` on the included feature table (424 clips, 13 labels, 20 averaged MFCC features per clip) gives:

- **75.3% accuracy** on a random 20% held-out split: 339 training clips and 85 test clips (stratified, `random_state=42`).
- **Macro F1 score: 0.70.**
- Strongest labels on this split: `hum` (F1 1.00, 2 test clips), `stop` (0.95), `hello` (0.94), `right` (0.86), `go` (0.82).
- Weakest labels: `whistle` (F1 0.00, 2 test clips), `no` (0.50, 12 clips), `clap` (0.53, 4 clips).

The split is random and the dataset is small and uneven, so these numbers describe this dataset only. They do not show how well the model would work for new speakers, microphones, rooms, or environments. The "top class probability" printed by the live programs is the KNN vote share, **not calibrated confidence**.

## What it does

- Records short examples of 13 labels: clap, snap, whistle, hum, yes, no, hello, stop, go, up, down, left, and right.
- Extracts 20 Mel-frequency cepstral coefficients (MFCCs) from each recording and saves them in a CSV file.
- Trains a KNN classifier and saves the classifier and its feature scaler.
- Records microphone input and shows a predicted label. The live programs first try Vosk for spoken words, then use the KNN model if Vosk does not match one of the expected words.
- Draws waveforms, frequency spectra, and spectrograms so the sound-processing steps can be explored visually.
- Includes a separate assistant that answers project questions, accepts typed or spoken questions, and can speak its responses.

## Start here

The project was developed with Python 3.12. Install Python 3.12 or a compatible version supported by the pinned packages. Microphone programs need a working input device. Speech output also depends on a text-to-speech engine available on your operating system.

From the project folder, create and activate a virtual environment, then install the listed Python packages:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate` instead of the `source` command. Some systems may also need PortAudio or other operating-system audio support for `sounddevice` and `pyttsx3`.

### Check the microphone and installation

```bash
python scripts/list_audio_devices.py
python scripts/check_python_dependencies.py
```

Recording scripts use the operating system's default microphone. Set the desired input device as your system default before running them.

### Rebuild the custom sound classifier

The trained model (`model/`) and the feature table (`features/dataset.csv`) are included, but the raw voice recordings are **not** published with this repository (see "Data, privacy, and network behavior"). Training from the included features works right away:

```bash
python scripts/train_sound_classifier.py
```

To regenerate the feature table from audio, first record your own samples (see "Record more examples") so that `recordings/<label>/` contains WAV files, then run:

```bash
python scripts/extract_mfcc_features.py
python scripts/train_sound_classifier.py
```

Feature extraction rewrites `features/dataset.csv`. Training rewrites `model/classifier.pkl` and `model/scaler.pkl`.

On the shared feature table, the training script prints `Accuracy: 75.3%` (a random train/test split) and saves the new model.

### Run the live sound programs

```bash
python scripts/run_live_sound_recognition.py
python scripts/run_live_sound_dashboard.py
```

Press Enter when prompted, then make a sound. The dashboard saves its latest image to `plots/dashboard.png`.

The displayed KNN probability is the model's top class probability; it is **not calibrated confidence**. Vosk word matches do not have a comparable confidence value.

### Record more examples

```bash
python scripts/record_new_audio_samples.py
```

The program asks for a label and number of samples. It appends new numbered WAV files under `recordings/<label>/` without overwriting existing recordings. After recording, rerun feature extraction and training to include the new samples.

The shared model recognizes all 13 labels, so record at least a few samples for every label if you want to rebuild a full 13-label model. Your recordings stay on your machine: `recordings/.gitignore` excludes the WAV files from Git.

### Make individual plots

The three plotting scripts currently use the label `yes` or `clap` selected inside each script. Change its `label` variable to another existing label if needed. They read WAV files from `recordings/<label>/`, so you need your own recordings of that label first. Then run:

```bash
python scripts/plot_sample_waveform.py
python scripts/plot_sample_spectrum.py
python scripts/plot_sample_spectrogram.py
```

Outputs go into the matching subfolder of `plots/`.

### Run the assistant

Run one of these from the project folder:

```bash
python CAPSTONE/run_text_and_voice_assistant.py
python CAPSTONE/run_voice_assistant.py
python CAPSTONE/run_visual_assistant.py
```

The first offers typed and spoken questions in a terminal. The second is voice-only. The third opens a Pygame window: press **V** to speak, **T** to type, and **Esc** to quit. The assistant uses the Vosk model in `vosk-model/` for offline speech recognition and `pyttsx3` for speech output.

For basic checks of the assistant's speech and graphical libraries, run:

```bash
python CAPSTONE/check_assistant_audio_and_window.py
```

That check speaks a test phrase and opens a window; it is interactive, not an automated test suite.

## Project map

### Python scripts

| File | Purpose |
|---|---|
| `scripts/check_python_dependencies.py` | Imports the main scientific and audio libraries and reports whether they load. |
| `scripts/extract_mfcc_features.py` | Reads WAV files from `recordings/`, computes 20 MFCC averages per file, and writes `features/dataset.csv`. |
| `scripts/train_sound_classifier.py` | Splits the feature data, scales it, trains a 3-neighbor KNN classifier, prints evaluation results, and saves the classifier and scaler in `model/`. |
| `scripts/run_live_sound_recognition.py` | Records microphone audio, tries Vosk for the expected spoken words, then uses the custom classifier as a fallback. |
| `scripts/run_live_sound_dashboard.py` | Does live recognition and saves a dashboard with waveform, spectrum, spectrogram, and result to `plots/dashboard.png`. |
| `scripts/record_new_audio_samples.py` | Records new labeled WAV files under `recordings/<label>/`. |
| `scripts/test_microphone_recording.py` | Records a short microphone sample and prints basic sample information. |
| `scripts/record_and_plot_microphone_audio.py` | Records a short sample, prints its amplitude range, and saves a waveform image to `plots/waveforms/microphone_test_waveform.png`. |
| `scripts/list_audio_devices.py` | Lists audio devices known to `sounddevice`. |
| `scripts/plot_sample_waveform.py` | Draws a waveform for one selected sample. |
| `scripts/plot_sample_spectrum.py` | Draws a frequency spectrum for one selected sample using Welch's method. |
| `scripts/plot_sample_spectrogram.py` | Draws a time-frequency spectrogram for one selected sample. |
| `CAPSTONE/assistant_responses.py` | Holds the assistant's local answers, time/date/weather responses, and optional web-search fallback. |
| `CAPSTONE/run_text_and_voice_assistant.py` | Terminal assistant with typed and microphone questions plus spoken responses. |
| `CAPSTONE/run_voice_assistant.py` | Voice-only terminal assistant. |
| `CAPSTONE/run_visual_assistant.py` | Pygame assistant window with voice and typing controls. |
| `CAPSTONE/check_assistant_audio_and_window.py` | Interactive check for text-to-speech and Pygame. |

### Data, saved models, and images

| Path | What it contains |
|---|---|
| `recordings/` | **Not included in this repository** (voice privacy). The original project used 424 mono WAV recordings (44.1 kHz, about 1.5 s each) organized by label: clap 20, snap 8, whistle 9, hum 12, yes 30, no 59, hello 44, stop 52, go 40, up 32, down 49, left 32, right 37. `recordings/.gitignore` keeps newly recorded audio out of Git. |
| `features/dataset.csv` | One row per original recording: the label plus 20 averaged MFCC feature columns. Built from the original recordings and included so the model can be retrained without the raw audio. |
| `model/classifier.pkl` | Saved scikit-learn KNN classifier used by the live sound programs. |
| `model/scaler.pkl` | Saved `StandardScaler` paired with that classifier. |
| `plots/waveforms/` | One waveform image for each of the 13 labels, generated from the original recordings by `plot_sample_waveform.py`. |
| `plots/spectrums/` | One frequency-spectrum image for each label, generated from the original recordings by `plot_sample_spectrum.py`. |
| `plots/spectrograms/` | One spectrogram image for each label, generated from the original recordings by `plot_sample_spectrogram.py`. |
| `plots/dashboard.png` | Example dashboard image from the live dashboard; running the dashboard replaces it. |
| `vosk-model/` | Offline English speech-recognition model (see below). |
| `docs/` | Static project showcase page published with GitHub Pages. |
| `LICENSE` | MIT license for this project's code and documentation. |
| `requirements.txt` | Pinned Python package dependencies for the project. |
| `.gitignore` | Keeps the local virtual environment, generated Python cache files, and recordings out of Git. |
| `.venv/` | Local Python environment; machine-specific and intentionally ignored by Git. Recreate it using the setup steps above. |

The bundled `vosk-model/` files are the **vosk-model-small-en-us-0.15** model from Alpha Cephei's Vosk project:

- `vosk-model/README`: model description and reported evaluation metrics (kept as shipped with the model).
- `vosk-model/LICENSE`: the Apache License 2.0 text that covers the model.
- `vosk-model/am/final.mdl`: acoustic model parameters.
- `vosk-model/conf/mfcc.conf` and `vosk-model/conf/model.conf`: audio-feature and decoder settings.
- `vosk-model/graph/Gr.fst` and `vosk-model/graph/HCLr.fst`: finite-state decoding graphs.
- `vosk-model/graph/disambig_tid.int`: graph disambiguation symbols.
- `vosk-model/graph/phones/word_boundary.int`: phone-to-word boundary metadata.
- `vosk-model/ivector/final.dubm`, `final.ie`, `final.mat`, `global_cmvn.stats`, `online_cmvn.conf`, and `splice.conf`: speaker-adaptation model data and settings.

## Data, privacy, and network behavior

- **Recordings stay private.** The raw `recordings/` audio is not part of this repository or its commit history, because it contains real human voices. Only derived data is published: the averaged MFCC feature table (`features/dataset.csv`), the trained scikit-learn model, and the example plots generated from the recordings. Average MFCC vectors are not enough to reconstruct speech, but they are still derived from the original clips.
- Speech recognition in the project runs locally with Vosk.
- The assistant's optional online fallback sends an unmatched question to DuckDuckGo or Wikipedia; its weather feature sends a city search to Open-Meteo and defaults to Dhaka. Review `CAPSTONE/assistant_responses.py` before using the assistant with private questions.
- The saved `.pkl` files use Python pickle. Only load them from a source you trust; loading a malicious pickle can execute code.

## Known limitations

- The dataset is small and uneven across labels, so predictions may be unreliable, especially for labels with few samples.
- Training reports a random train/test split from this dataset. That score does not establish performance on new speakers, microphones, rooms, or environments.
- The custom classifier is trained on all 13 labels. The live programs use Vosk first for the expected speech words, but the fallback classifier can return any trained label.
- The assistant's online answers depend on external services and an internet connection; its fixed local answers work offline.
- There is no automated test suite yet. The microphone, speaker, and visual checks need suitable hardware and, for the visual assistant, a graphical desktop.

## License and attribution

This project's code and documentation are released under the [MIT License](LICENSE) © 2026 Sakif Uddin Ahmed.

Third-party material:

- `vosk-model/` — **vosk-model-small-en-us-0.15** by Alpha Cephei Inc., licensed under the [Apache License 2.0](vosk-model/LICENSE). Source and license list: <https://alphacephei.com/vosk/models>. The model files are redistributed unmodified.
- The Python packages in `requirements.txt` (librosa, NumPy, SciPy, scikit-learn, Matplotlib, SoundDevice, Vosk, Pygame, pyttsx3, and others) are distributed under their own licenses; see each package for details.

## Author

Sakif Uddin Ahmed — [@Sakifuddin](https://github.com/Sakifuddin) · [sakifuddin.github.io](https://sakifuddin.github.io/)
