import streamlit as st
import edge_tts
import asyncio
import io
import re
from datetime import datetime

# Optional document parsers and fallback TTS
try:
    from pypdf import PdfReader
    HAS_PDF = True
except ImportError:
    HAS_PDF = False

try:
    import docx
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

try:
    from gtts import gTTS
    HAS_GTTS = True
except ImportError:
    HAS_GTTS = False

st.set_page_config(
    page_title="VoxStudio Pro | Neural TTS",
    page_icon="🎙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 1. Neural Voice Catalog
NEURAL_VOICES = {
    "🇮🇳 English (India) — Neerja (Female, Natural)": "en-IN-NeerjaNeural",
    "🇮🇳 English (India) — Prabhat (Male, Clear)": "en-IN-PrabhatNeural",
    "🇮🇳 Hindi (हिन्दी) — Swara (Female, Warm)": "hi-IN-SwaraNeural",
    "🇮🇳 Hindi (हिन्दी) — Madhur (Male, Deep)": "hi-IN-MadhurNeural",
    "🇺🇸 English (US) — Aria (Female, Expressive)": "en-US-AriaNeural",
    "🇺🇸 English (US) — Guy (Male, Conversational)": "en-US-GuyNeural",
    "🇬🇧 English (UK) — Sonia (Female, Crisp)": "en-GB-SoniaNeural",
    "🇬🇧 English (UK) — Ryan (Male, Narrative)": "en-GB-RyanNeural",
}

VOICE_LABELS = list(NEURAL_VOICES.keys())

# 2. Initialize Session State
if "tts_text" not in st.session_state:
    st.session_state.tts_text = ""
if "selected_voice" not in st.session_state:
    st.session_state.selected_voice = VOICE_LABELS[0]
if "last_uploaded_file" not in st.session_state:
    st.session_state.last_uploaded_file = None
if "audio_history" not in st.session_state:
    st.session_state.audio_history = []

MAX_CHARS = 5000

# 3. Helper Functions
def contains_devanagari(text):
    """Checks if text contains Hindi/Devanagari characters."""
    return bool(re.search(r"[\u0900-\u097F]", text))

def clean_script_for_speech(raw_text):
    """Strips markdown symbols, URLs, and extra whitespace for natural narration."""
    text = re.sub(r"http\S+|www\.\S+", "link", raw_text)
    text = re.sub(r"[#*_`~>\[\]]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def extract_text_from_file(uploaded_file):
    """Extracts text from .txt, .pdf, or .docx files safely."""
    file_name = uploaded_file.name.lower()
    if file_name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8", errors="ignore")
    elif file_name.endswith(".pdf") and HAS_PDF:
        reader = PdfReader(uploaded_file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    elif file_name.endswith(".docx") and HAS_DOCX:
        doc = docx.Document(uploaded_file)
        return "\n".join(p.text for p in doc.paragraphs)
    return ""

async def synthesize_neural_audio(text, voice_id, rate_str, pitch_str):
    """Streams high-definition neural audio into an in-memory bytes buffer."""
    communicate = edge_tts.Communicate(text=text, voice=voice_id, rate=rate_str, pitch=pitch_str)
    audio_stream = io.BytesIO()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio_stream.write(chunk["data"])
    audio_stream.seek(0)
    return audio_stream.getvalue()

def set_preset(sample_text, voice_label):
    st.session_state.tts_text = sample_text
    st.session_state.selected_voice = voice_label

def clear_workspace():
    st.session_state.tts_text = ""
    st.session_state.last_uploaded_file = None

# 4. SIDEBAR: Neural Voice Engine & Document Import
with st.sidebar:
    st.header("🎛️ Neural Voice Controls")

    selected_voice_label = st.selectbox(
        "Select Neural Voice:",
        VOICE_LABELS,
        key="selected_voice"
    )
    voice_id = NEURAL_VOICES[selected_voice_label]

    rate_pct = st.slider(
        "Speaking Speed (%):",
        min_value=-30,
        max_value=60,
        value=10,
        step=5,
        help="0% is default neural speed. +10% to +20% sounds crisp and energetic."
    )
    rate_str = f"{rate_pct:+d}%"

    pitch_hz = st.slider(
        "Voice Pitch (Hz):",
        min_value=-15,
        max_value=15,
        value=0,
        step=1,
        help="Adjust vocal tone deeper (-) or brighter (+)."
    )
    pitch_str = f"{pitch_hz:+d}Hz"

    auto_clean = st.checkbox(
        "Smart Text Cleanup",
        value=True,
        help="Strips markdown formatting (#, *, _) and raw URLs before speaking."
    )

    st.divider()

    # Multi-format Document Uploader
    st.subheader("📂 Import Document")
    allowed_types = ["txt"] + (["pdf"] if HAS_PDF else []) + (["docx"] if HAS_DOCX else [])
    uploaded_file = st.file_uploader(
        f"Upload ({', '.join('.' + ext for ext in allowed_types)}):",
        type=allowed_types
    )

    if uploaded_file is not None:
        file_id = f"{uploaded_file.name}_{uploaded_file.size}"
        if st.session_state.last_uploaded_file != file_id:
            extracted = extract_text_from_file(uploaded_file)
            if extracted.strip():
                st.session_state.tts_text = extracted[:MAX_CHARS]
                st.session_state.last_uploaded_file = file_id
                # Auto-switch voice if uploaded document is in Hindi
                if contains_devanagari(extracted):
                    st.session_state.selected_voice = VOICE_LABELS[2]
                if len(extracted) > MAX_CHARS:
                    st.warning(f"Document trimmed to the first {MAX_CHARS} characters.")
                st.rerun()
            else:
                st.error("Could not extract readable text from this file.")

# 5. MAIN WORKSPACE
st.title("🎙️ VoxStudio Pro — Neural Text-to-Speech (v5/5)")
st.caption("Studio-grade neural speech synthesis with customizable speed, pitch, document import, and clip history.")

# Sample Presets & Clear Bar (Now auto-switches the matching voice too!)
p1, p2, p3 = st.columns([2, 2, 1])
p1.button(
    "✨ Sample: Indian English",
    on_click=set_preset,
    args=(
        "Hello! Welcome to VoxStudio Pro. Unlike older robotic engines, this neural voice sounds natural, crisp, and effortless to listen to—even at faster speeds.",
        VOICE_LABELS[0]
    ),
    use_container_width=True
)
p2.button(
    "✨ Sample: Natural Hindi",
    on_click=set_preset,
    args=(
        "नमस्ते! अब यह आवाज़ बिल्कुल इंसानों जैसी नेचुरल लगती है। आप बाईं तरफ दिए गए स्लाइडर से बोलने की स्पीड और पिच को अपने हिसाब से सेट कर सकते हैं।",
        VOICE_LABELS[2]
    ),
    use_container_width=True
)
p3.button("🗑️ Clear", on_click=clear_workspace, use_container_width=True)

# Script Editor
text = st.text_area(
    "Script Editor:",
    key="tts_text",
    height=210,
    max_chars=MAX_CHARS,
    placeholder="Type or paste your script here, click a preset above, or upload a file from the sidebar..."
)

# Live Script Metrics
raw_stripped = text.strip()
char_count = len(raw_stripped)
word_count = len(raw_stripped.split()) if raw_stripped else 0
base_wpm = 150 * (1 + rate_pct / 100)
est_seconds = round((word_count / base_wpm) * 60) if word_count else 0

m1, m2, m3, m4 = st.columns(4)
m1.metric("Characters", f"{char_count} / {MAX_CHARS}")
m2.metric("Words", word_count)
m3.metric("Playback Speed", f"{rate_str} ({pitch_str})")
m4.metric("Est. Duration", f"~{est_seconds} sec")

# Generate Button
if st.button("🔊 Synthesize Neural Speech", type="primary", use_container_width=True, disabled=(char_count == 0)):
    speech_text = clean_script_for_speech(raw_stripped) if auto_clean else raw_stripped

    if not speech_text:
        st.warning("No readable text left after cleanup. Please add words to synthesize.")
    else:
        active_voice_label = selected_voice_label
        active_voice_id = voice_id

        # Auto-protect against Hindi text paired with an English-only voice
        if contains_devanagari(speech_text) and not active_voice_id.startswith("hi-IN"):
            if "(Male" in active_voice_label:
                active_voice_label = VOICE_LABELS[3]  # Madhur (Hindi Male)
            else:
                active_voice_label = VOICE_LABELS[2]  # Swara (Hindi Female)
            active_voice_id = NEURAL_VOICES[active_voice_label]
            st.info(f"Hindi script detected — automatically switched voice to **{active_voice_label}**.")

        audio_data = None
        engine_used = "Neural"

        with st.spinner("Rendering neural voice..."):
            try:
                audio_data = asyncio.run(
                    synthesize_neural_audio(speech_text, active_voice_id, rate_str, pitch_str)
                )
            except Exception as neural_err:
                # Fallback to gTTS if edge-tts is temporarily unreachable
                if HAS_GTTS:
                    try:
                        fallback_lang = "hi" if active_voice_id.startswith("hi-IN") else "en"
                        tts = gTTS(text=speech_text, lang=fallback_lang, slow=(rate_pct < -10))
                        buf = io.BytesIO()
                        tts.write_to_fp(buf)
                        buf.seek(0)
                        audio_data = buf.getvalue()
                        engine_used = "Standard Fallback"
                        st.warning("Neural server unavailable — generated using standard fallback engine.")
                    except Exception:
                        st.error(f"Synthesis failed on both engines. Check your internet connection. ({neural_err})")
                else:
                    st.error(f"Neural synthesis error: {neural_err}\n\nTip: Run `pip install -U edge-tts` in terminal if this persists.")

        if audio_data:
            timestamp = datetime.now().strftime("%I:%M:%S %p")
            file_stamp = datetime.now().strftime("%H%M%S")
            snippet = speech_text[:60] + ("..." if len(speech_text) > 60 else "")
            short_voice = active_voice_label.split("—")[1].split("(")[0].strip()

            new_clip = {
                "id": file_stamp,
                "snippet": snippet,
                "voice_full": active_voice_label,
                "voice_short": short_voice,
                "settings": f"{engine_used} • Speed {rate_str} | Pitch {pitch_str}",
                "time": timestamp,
                "filename": f"vox_{short_voice.lower()}_{file_stamp}.mp3",
                "bytes": audio_data
            }
            st.session_state.audio_history.insert(0, new_clip)
            st.session_state.audio_history = st.session_state.audio_history[:6]

# 6. TABBED OUTPUT: Active Player & Session History
if st.session_state.audio_history:
    st.divider()
    tab_now, tab_hist = st.tabs([
        "▶️ Active Studio Player",
        f"🕒 Session Clip History ({len(st.session_state.audio_history)})"
    ])

    with tab_now:
        latest = st.session_state.audio_history[0]
        with st.container(border=True):
            c_left, c_right = st.columns([3, 1])
            with c_left:
                st.markdown(f"### {latest['voice_full']}")
                st.caption(f"{latest['settings']} • Generated at `{latest['time']}`")
                st.write(f"*\"{latest['snippet']}\"*")
            with c_right:
                st.download_button(
                    label="📥 Download MP3",
                    data=latest["bytes"],
                    file_name=latest["filename"],
                    mime="audio/mp3",
                    key=f"dl_active_{latest['id']}",
                    type="primary",
                    use_container_width=True
                )
            st.audio(latest["bytes"], format="audio/mp3", autoplay=True)

    with tab_hist:
        for idx, clip in enumerate(st.session_state.audio_history):
            with st.container(border=True):
                h1, h2 = st.columns([3, 1])
                with h1:
                    st.markdown(f"**#{idx + 1} • {clip['voice_full']}** (`{clip['settings']}`)")
                    st.caption(f"{clip['time']} — \"{clip['snippet']}\"")
                    st.audio(clip["bytes"], format="audio/mp3")
                with h2:
                    st.download_button(
                        label="📥 Download MP3",
                        data=clip["bytes"],
                        file_name=clip["filename"],
                        mime="audio/mp3",
                        key=f"dl_hist_{clip['id']}_{idx}",
                        use_container_width=True
                    )

        if st.button("🗑️ Clear All Session Clips", use_container_width=True):
            st.session_state.audio_history = []
            st.rerun()