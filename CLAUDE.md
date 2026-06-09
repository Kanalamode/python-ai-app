# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run the app
streamlit run app.py

# Set API key via .env (copy from .env.example)
cp .env.example .env   # then edit GEMINI_API_KEY=...
```

No test suite or linter is configured for this project.

## Architecture

Single-file Streamlit app (`app.py`). All tool pages live in one file, routed by a sidebar `st.radio` widget stored in `tool`. There is no multipage setup — adding a new tool means adding an `elif tool == "..."` branch.

### Key patterns

**Streaming output** — All generation uses `stream_generate()`, a generator that calls `genai.GenerativeModel.generate_content(..., stream=True)` and yields chunk text. Passed directly to `st.write_stream()` which renders tokens as they arrive.

**API key lifecycle** — The key is read from `GEMINI_API_KEY` env var on startup, then overridable at runtime via a sidebar password input. `genai.configure(api_key=...)` is called each render cycle when a key is present. `st.session_state["api_configured"]` is the guard checked before any generation via `check_api()`.

**Copy helper** — `copy_expander(text)` wraps the full result in `st.expander` + `st.code` so users can copy plain text after streaming completes.

**Model selection** — The active Gemini model is chosen in the sidebar (`model_name`) and passed into every `stream_generate()` call. Default: `gemini-2.0-flash`.

### Adding a new tool

1. Add its label to the `st.radio` options list in the sidebar.
2. Add an `elif tool == "..."` block in the main body.
3. Build the prompt string, then call `st.write_stream(stream_generate(prompt, model_name))`.
