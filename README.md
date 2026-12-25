# **H.A.V.E. 🎬**

**Harshad's Automated Video Engine**  
A script-driven video editing and rendering pipeline built entirely in Python.  
![Main UI](assets/images/main_ui.png)

## **🛑 The "Why" (Why I built this)**

I got tired of the manual editing grind. If you've ever made heavily scripted, caption-heavy videos, you know the pain: chopping up audio, perfectly aligning visuals to spoken words, and manually keyframing zoom effects. It takes hours.  
I realized I didn't need another traditional timeline editor like Premiere or DaVinci; I needed a workflow automation tool.  
So, I built H.A.V.E.. You give it a script and a master voiceover track, and the engine uses OpenAI's Whisper to figure out exactly when you said what. It automatically maps your media to those timestamps, adds dynamic camera movements, and burns word-by-word highlighted captions into the final render. What used to take hours now takes minutes.

## **🧠 Under the Hood (The Tech Stack Flex)**

I didn't just string together a few basic Python libraries. This thing is heavily optimized for speed and performance:

* **FFmpeg CLI subprocess filter graphs (Goodbye MoviePy):** I originally tried using moviepy, but Python-based frame-by-frame rendering is painfully slow. I ripped it out and wrote a custom rendering engine (video\_renderer.py) that constructs massive, complex lavfi filter graphs and passes them to FFmpeg's zoompan and overlay filters via subprocess calls.  
* **RapidFuzz Optimized Syncing:** The two-pass anchoring algorithm that matches your script to Whisper's output uses rapidfuzz under the hood. It’s exponentially faster than standard difflib for text alignment.  
* **Ultra-Fast .ass Caption Generation:** Instead of drawing text onto image frames in Python, the captions\_engine.py dynamically generates an optimized Advanced SubStation Alpha (.ass) file. It handles styling, drop shadows, and that viral "current-word orange highlight" effect, allowing FFmpeg to burn the text instantly during the final merge.

## **✨ The "Pro" Features**

![Word Editor](assets/images/word_editor.png)

* **Granular Word-Boundary Editor:** AI transcription isn't always perfect. I built a custom dialog (word\_editor\_dialog.py) that lets you literally pull and push specific words between clips to fix timing boundaries without touching a traditional timeline.  
* **AI Viral Shorts Generator:** Hooked up to the OpenRouter API (supports LLaMA, Gemini, Mistral). It analyzes your full transcript and automatically finds high-retention 30-60 second segments to spin off as YT-Shorts/Instagram-Reels.  
* **Non-Destructive Media Editing:** Custom PySide6 widgets for aspect-ratio-locked image cropping and dual-handle video trimming.  
* **Dynamic Camera Motions:** Automatically applies Ken Burns, Pendulum, and Panning animations to static images based on clip duration to keep viewer retention high.

## **⚙️ The Workflow (1-2-3-4)**

1. **Load Audio:** Import your master voiceover track (.mp3, .wav, .m4a).  
2. **Load Script:** Import a basic CSV containing your script lines and intended media files.  
3. **Sync Whisper:** Hit the sync button. The app transcribes the audio and maps the exact start/end times of every word to your script segments.  
4. **Inspect & Render:** Use the right-hand Inspector Panel to swap media or change animations. When it looks good, hit Render Final.

## **🛠️ Installation & Setup**

* Python 3.9+ is required.  
* FFmpeg is strictly required. It must be installed on your system and accessible in your system's PATH.

### **Installation**

Use the provided installation scripts depending on your operating system. They will automatically set up a virtual environment and install the required dependencies (including PySide6, Whisper, Torch, etc.).

**Windows:**
Run `install_windows.bat`

**Linux:**
Run `./install_linux.sh`

**Note:** Installing torch with CUDA support is highly recommended if using an Nvidia GPU. It makes Whisper transcription near-instant.

### **Run the app:**

You can launch the app via the desktop shortcut created by the installer, or manually by running:
```bash
python main.py
```

## **⌨️ Headless CLI (New)**

Everything the GUI does is now scriptable — no Qt required:

```bash
python cli.py info my_project.csv              # project summary
python cli.py clips list my_project.csv        # timeline table
python cli.py clips trim my_project.csv 2 --end 12.5
python cli.py clips move my_project.csv 3 0    # reorder
python cli.py sync my_project.csv -m base      # Whisper sync
python cli.py render my_project.csv -o out.mp4 # foreground render w/ progress bar
python cli.py render my_project.csv -o out.mp4 --background   # tracked job
python cli.py job-status <job_id>
python cli.py shorts my_project.csv            # top segments heuristic
```

## **🔌 MCP Server (Experimental)**

The MCP server is experimental. Drive H.A.V.E from an MCP client (Claude Desktop, Hermes, etc.):

```bash
python mcp_server.py        # stdio transport
# or: python cli.py mcp
```

Exposed tools: `load_project`, `get_project_state`, `list_clips`,
`update_clip_timing`, `move_clip`, `transcribe_and_sync`,
`generate_captions`, `start_render_job` (async, returns job_id),
`get_job_status`, `cancel_job`, `render_project_blocking`.

Example client config (Claude Desktop / Hermes `mcp add`):
```json
{
  "mcpServers": {
    "have": {
      "command": "python",
      "args": ["/path/to/H.A.V.E/mcp_server.py"]
    }
  }
}
```

Long renders never block the MCP request — they run as background jobs with
JSON status sidecars in `jobs/`, polled via `get_job_status`.

## **📐 Known Quirks & "Designed For"**

I built this specifically for my own content style, so it has some opinionated design choices:

* **Strict Cuts:** The app prefers tight pacing. If there is a massive gap of silence in your audio between script lines, the renderer is designed to trim the dead air automatically (adjustable via the "Gap" threshold).  
* **CSV Format:** It expects a very specific CSV structure for saving/loading projects (handled internally by project\_model.py).  
* **Fallback Fonts:** The caption engine looks for a local font/ folder. If it can't find your heavy/bold fonts, it will fall back to Arial.

## **🗺️ Roadmap**

* \[x\] Headless CLI + MCP Server: drive the entire engine programmatically (services layer, `cli.py`, `mcp_server.py`).
* \[ \] Auto Chapter Creator: Automatically analyze the script/transcription to generate timestamped YouTube chapters for seamless video navigation.
* \[ \] Custom Caption Styles: Allow different fonts, colors, background boxes, and dynamic entry animations beyond the current default preset.
* \[ \] Custom Effects Creator: Build a UI to let users create and save their own custom zoom/pan/transition presets.
* \[ \] UI Upgrades: Continue refining the PySide6 interface for an even smoother, more professional user experience.


## **🤖 AI Transparency Note**

I'm a big believer in using the best tools available. I used AI (LLMs) heavily during the development of this project to crush PySide6 UI boilerplate, debug absolute nightmare FFmpeg filter graph syntax, and structure the MVC architecture. Using AI allowed me to focus purely on the core logic, performance optimizations, and building a workflow that actually solves my editing problems.

## **📄 License**

This project is licensed under the **GNU General Public License v3.0 (GPLv3)**.  
You are free to use, modify, and distribute this software under the terms of the GPLv3 license. Any derivative work must also be distributed under the same license.  
See the LICENSE file for full details.

## **🎮 Full Agent Control (New)**

Every knob of a project is scriptable — an agent can build and steer the entire edit:

```bash
# create a project with voiceover attached
python cli.py create my_project.csv --audio voiceover.mp3 --aspect 9:16

# global settings (audio swap, fps, model, gap threshold, captions off)
python cli.py set my_project.csv -a new_take.mp3 --model small --gap 0.8

# timeline surgery
python cli.py clips add my_project.csv b_roll.mp4 "script line here" --at 2
python cli.py clips remove my_project.csv 5
python cli.py clips media my_project.csv 3 new_image.png     # swap clip's media
python cli.py clips text my_project.csv 3 "corrected line"    # re-sync after
python cli.py clips trim my_project.csv 3 --start 1.2 --end 9.7
python cli.py clips move my_project.csv 0 4                   # reorder
python cli.py clips effect my_project.csv 3 --anim "Ken Burns" --trans "Slide Left"
python cli.py clips caption my_project.csv 3 --y 0.85 --scale 1.2 --hide
```

MCP equivalents: `create_project`, `set_project_settings`, `add_clip`,
`remove_clip`, `update_clip_media`, `update_clip_text`, `update_clip_timing`,
`move_clip`, `set_clip_effect`, `set_caption_layout` — so an LLM agent can
execute the full workflow: *create → attach audio → sync with Whisper →
verify via list_clips → tweak anything → render as background job.*
