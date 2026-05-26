# Nexus AI - Grok & ElevenLabs Powered Assistant

Nexus is an advanced, low-latency AI assistant that combines the power of Grok (via Groq) for intelligence, DuckDuckGo for live research, and ElevenLabs for human-like emotional speech. It features a custom "Violet Firewall" animation and intelligent command routing.

## Features

- **Low Latency Brain**: Uses Groq's `llama-3.1-8b-instant` for near-instant responses.
- **Emotional Voice**: Integrated with ElevenLabs for high-quality, human-like verbal interaction.
- **Intelligent Routing**:
    - Say **"research [topic]"** to trigger a live web search synthesized by the LLM.
    - Say **"open [app]"**, **"close"**, **"minimize"**, **"maximize"**, or **"type [text]"** to control your local system via `pyautogui`.
- **Violet Firewall**: A dynamic particle animation UI built with Tkinter.

## Prerequisites

- Python 3.10+
- A Groq API Key
- An ElevenLabs API Key

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/mohitnigahcanada-collab/gitagt.git
   cd gitagt
   ```

2. Install the required dependencies:
   ```bash
   pip install groq duckduckgo-search elevenlabs SpeechRecognition pyautogui sounddevice soundfile playsound
   ```

   *Note: On Linux, you may need additional system libraries for audio and display, such as `portaudio19-dev`, `python3-tk`, and `libx11-dev`.*

## Configuration

Set your API keys as environment variables to keep them secure:

### Windows (PowerShell)
```powershell
$env:GROQ_API_KEY = "your_groq_key_here"
$env:ELEVENLABS_API_KEY = "your_elevenlabs_key_here"
```

### Linux / macOS
```bash
export GROQ_API_KEY="your_groq_key_here"
export ELEVENLABS_API_KEY="your_elevenlabs_key_here"
```

## How to Test and Run

1. Run the main application:
   ```bash
   python grok_nexus_gui.py
   ```

2. The "Violet Firewall" interface will appear.
3. Say **"Nexus"** to wake up the assistant.
4. Try these commands:
   - *"Nexus, research the latest breakthrough in quantum computing"*
   - *"Nexus, open Notepad"*
   - *"Nexus, type Hello World in the search bar"*
   - *"Nexus, minimize the window"*

## Secure Design

This version of Nexus has been cleaned of all hardcoded secrets. It strictly follows best practices by using environment variables for authentication.
