# Installation Guide

Step-by-step setup for Ubuntu 24.04 on Raspberry Pi 5 (and other ARM64/x86 hosts).

## One-command setup

To install system packages (libportaudio2) and Python deps (including llama-cpp-python):

```bash
bash scripts/install_deps.sh
```

Then run tests: `bash scripts/run_tests.sh`.

## System packages

Run the setup script or install manually:

```bash
sudo apt update
sudo apt install -y \
  python3-venv python3-pip \
  v4l-utils alsa-utils \
  libportaudio2 \
  build-essential cmake pkg-config git curl
```

### PortAudio (sounddevice)

`sounddevice` uses PortAudio for audio I/O. On Ubuntu/Debian:

```bash
sudo apt install libportaudio2
```

If `pip install sounddevice` fails with "PortAudio library not found", ensure `libportaudio2` is installed. On Fedora/Rocky: `libportaudio`.

## Python venv and requirements

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## llama-cpp-python (ARM / Raspberry Pi)

`llama-cpp-python` compiles C++ code and may need special handling on ARM/RPi:

### Option 1: PyPI binary (if available for your platform)

```bash
pip install llama-cpp-python
```

### Option 2: Build from source (recommended for ARM64/RPi 5)

Install build dependencies:

```bash
sudo apt install -y build-essential cmake
```

Then install with CPU-only backend (no CUDA/Metal on RPi):

```bash
pip install llama-cpp-python --no-cache-dir
```

### Option 3: Pre-built wheels for ARM

Check [llama-cpp-python releases](https://github.com/abetlen/llama-cpp-python/releases) for ARM wheels. Or use:

```bash
CMAKE_ARGS="-DGGML_NATIVE=ON" pip install llama-cpp-python --no-cache-dir
```

### Option 4: BLAS acceleration (optional, for speed)

For OpenBLAS on RPi:

```bash
sudo apt install libopenblas-dev
CMAKE_ARGS="-DGGML_OPENBLAS=ON" pip install llama-cpp-python --no-cache-dir
```

### Troubleshooting

- **ImportError: No module named 'llama_cpp'** — ensure venv is activated and `pip list | grep llama` shows the package.
- **Build fails** — ensure `cmake` and `build-essential` are installed.
- **Slow inference** — reduce `LLM_MAX_TOKENS`, use smaller quantization (Q4_K_M), or enable OpenBLAS.

## Models

See [Models download and placement](#models-download-and-placement) in README or `docs/06-models-upload-service.md`.
