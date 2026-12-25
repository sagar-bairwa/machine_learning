import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="SketchFlow Studio | Whiteboard",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Tighten Streamlit's default top padding so the studio board fills the screen cleanly
st.markdown("""
<style>
    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 0.5rem;
        padding-left: 1.5rem;
        padding-right: 1.5rem;
        max-width: 100%;
    }
    header[data-testid="stHeader"] {
        background: transparent;
    }
</style>
""", unsafe_allow_html=True)

studio_html = """
<!DOCTYPE html>
<html>
<head>
<style>
  * {
    box-sizing: border-box;
    user-select: none;
    -webkit-user-select: none;
  }
  body {
    margin: 0;
    padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: transparent;
    overflow: hidden;
  }

  /* Main Studio Viewport */
  .studio-wrapper {
    position: relative;
    width: 100%;
    height: 640px;
    border-radius: 16px;
    border: 1px solid #cbd5e1;
    overflow: hidden;
    box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
    background: #ffffff;
  }

  /* Dual Stacked Canvases: Background Layer + Transparent Ink Layer */
  canvas {
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    display: block;
    touch-action: none;
  }
  #bgCanvas { z-index: 1; pointer-events: none; }
  #drawCanvas { z-index: 2; cursor: crosshair; }

  /* Floating Glassmorphic HUD Bars */
  .hud-pill {
    position: absolute;
    z-index: 10;
    background: rgba(255, 255, 255, 0.92);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(203, 213, 225, 0.9);
    border-radius: 14px;
    box-shadow: 0 6px 20px rgba(15, 23, 42, 0.08);
    display: flex;
    align-items: center;
    padding: 6px 10px;
    gap: 6px;
  }

  /* Top Center: Primary Tool Dock */
  .top-dock {
    top: 14px;
    left: 50%;
    transform: translateX(-50%);
    max-width: 96%;
    flex-wrap: wrap;
    justify-content: center;
  }

  /* Left Floating Dock: Colors, Stroke & Fill */
  .left-dock {
    top: 84px;
    left: 14px;
    flex-direction: column;
    padding: 10px 8px;
    gap: 10px;
  }

  /* Bottom Left: Board Paper Themes */
  .bottom-left-dock {
    bottom: 14px;
    left: 14px;
    gap: 4px;
  }

  /* Bottom Right: History, Image Import & Export */
  .bottom-right-dock {
    bottom: 14px;
    right: 14px;
    gap: 6px;
  }

  .divider-v {
    width: 1px;
    height: 22px;
    background: #e2e8f0;
    margin: 0 2px;
  }
  .divider-h {
    width: 24px;
    height: 1px;
    background: #e2e8f0;
    margin: 2px 0;
  }

  /* Tool Buttons */
  .tool-btn {
    border: none;
    background: transparent;
    color: #334155;
    padding: 7px 10px;
    border-radius: 9px;
    font-size: 12.5px;
    font-weight: 600;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 5px;
    transition: all 0.14s ease;
  }
  .tool-btn:hover {
    background: #f1f5f9;
    color: #0f172a;
  }
  .tool-btn.active {
    background: #2563eb;
    color: #ffffff;
    box-shadow: 0 2px 6px rgba(37, 99, 235, 0.3);
  }
  .tool-btn:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }

  /* Color Swatches */
  .swatch {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    border: 2px solid #ffffff;
    box-shadow: 0 0 0 1px #cbd5e1;
    cursor: pointer;
    transition: transform 0.12s ease;
  }
  .swatch:hover { transform: scale(1.12); }
  .swatch.active {
    transform: scale(1.2);
    box-shadow: 0 0 0 2px #2563eb;
  }

  /* Stroke Thickness Presets */
  .stroke-btn {
    width: 30px;
    height: 28px;
    border-radius: 7px;
    border: 1px solid transparent;
    background: transparent;
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
  }
  .stroke-btn:hover { background: #f1f5f9; }
  .stroke-btn.active {
    background: #eff6ff;
    border-color: #93c5fd;
  }
  .stroke-dot {
    background: #1e293b;
    border-radius: 50%;
    display: block;
  }

  /* Fill Toggle Chip */
  .chip-btn {
    font-size: 11px;
    font-weight: 600;
    padding: 4px 7px;
    border-radius: 6px;
    border: 1px solid #cbd5e1;
    background: #ffffff;
    color: #475569;
    cursor: pointer;
  }
  .chip-btn.active {
    background: #dbeafe;
    border-color: #2563eb;
    color: #1d4ed8;
  }

  /* Inline Floating Text Input for Canvas Annotations */
  #floatingTextInput {
    position: absolute;
    z-index: 20;
    display: none;
    background: rgba(255, 255, 255, 0.95);
    border: 2px solid #2563eb;
    border-radius: 6px;
    padding: 4px 8px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 18px;
    font-weight: 600;
    outline: none;
    min-width: 140px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.12);
  }

  /* Subtle Shortcut Hint Badge */
  .shortcut-badge {
    position: absolute;
    top: 18px;
    right: 16px;
    z-index: 9;
    font-size: 11px;
    color: #64748b;
    background: rgba(255,255,255,0.8);
    padding: 4px 9px;
    border-radius: 8px;
    border: 1px solid #e2e8f0;
  }
</style>
</head>
<body>

<div class="studio-wrapper" id="studioWrapper">
  <!-- Dual Canvas Layers -->
  <canvas id="bgCanvas" width="1280" height="640"></canvas>
  <canvas id="drawCanvas" width="1280" height="640"></canvas>

  <!-- Floating Text Input Box -->
  <input type="text" id="floatingTextInput" placeholder="Type & press Enter..." />

  <!-- Top Center Floating Toolbar -->
  <div class="hud-pill top-dock">
    <button class="tool-btn active" id="tool-pen" onclick="setTool('pen')" title="Pen (1)">✏️ Pen</button>
    <button class="tool-btn" id="tool-highlighter" onclick="setTool('highlighter')" title="Highlighter (2)">🖍️ Marker</button>
    <div class="divider-v"></div>
    <button class="tool-btn" id="tool-arrow" onclick="setTool('arrow')" title="Arrow (3)">↗️ Arrow</button>
    <button class="tool-btn" id="tool-line" onclick="setTool('line')" title="Line (4)">📏 Line</button>
    <button class="tool-btn" id="tool-rect" onclick="setTool('rect')" title="Rectangle (5)">⬜ Rect</button>
    <button class="tool-btn" id="tool-diamond" onclick="setTool('diamond')" title="Decision Diamond (6)">💠 Diamond</button>
    <button class="tool-btn" id="tool-circle" onclick="setTool('circle')" title="Circle (7)">⭕ Circle</button>
    <div class="divider-v"></div>
    <button class="tool-btn" id="tool-text" onclick="setTool('text')" title="Add Text Label (8)">🔤 Text</button>
    <button class="tool-btn" id="tool-eraser" onclick="setTool('eraser')" title="True Pixel Eraser (9)">🧽 Eraser</button>
  </div>

  <!-- Shortcut Hint -->
  <div class="shortcut-badge" id="statusPill">Pen • 3px • Ctrl+Z Undo</div>

  <!-- Left Floating Style Dock -->
  <div class="hud-pill left-dock">
    <button class="swatch active" id="swatch-black" onclick="selectColor('#111827', this)" style="background:#111827;" title="Ink Black"></button>
    <button class="swatch" id="swatch-white" onclick="selectColor('#f8fafc', this)" style="background:#f8fafc;" title="Chalk White"></button>
    <button class="swatch" onclick="selectColor('#ef4444', this)" style="background:#ef4444;" title="Crimson"></button>
    <button class="swatch" onclick="selectColor('#2563eb', this)" style="background:#2563eb;" title="Royal Blue"></button>
    <button class="swatch" onclick="selectColor('#10b981', this)" style="background:#10b981;" title="Emerald"></button>
    <button class="swatch" onclick="selectColor('#f59e0b', this)" style="background:#f59e0b;" title="Amber"></button>
    <button class="swatch" onclick="selectColor('#8b5cf6', this)" style="background:#8b5cf6;" title="Violet"></button>
    <input type="color" id="customColor" value="#111827" onchange="selectColor(this.value, null)" title="Custom Color"
           style="width:24px; height:24px; border:none; background:transparent; cursor:pointer; padding:0;">

    <div class="divider-h"></div>

    <!-- Stroke Width Presets -->
    <button class="stroke-btn active" id="size-3" onclick="setSize(3, this)" title="Fine (3px)">
      <span class="stroke-dot" style="width:4px; height:4px;"></span>
    </button>
    <button class="stroke-btn" id="size-6" onclick="setSize(6, this)" title="Medium (6px)">
      <span class="stroke-dot" style="width:8px; height:8px;"></span>
    </button>
    <button class="stroke-btn" id="size-12" onclick="setSize(12, this)" title="Bold (12px)">
      <span class="stroke-dot" style="width:13px; height:13px;"></span>
    </button>

    <div class="divider-h"></div>

    <!-- Shape Tint Fill Toggle -->
    <button class="chip-btn" id="fillToggleBtn" onclick="toggleFill()" title="Toggle soft color fill inside shapes">
      Fill: Off
    </button>
  </div>

  <!-- Bottom Left: Paper / Board Theme Selector -->
  <div class="hud-pill bottom-left-dock">
    <button class="tool-btn active" id="bg-blank" onclick="setBoardTheme('blank')">Plain</button>
    <button class="tool-btn" id="bg-dots" onclick="setBoardTheme('dots')">Dots</button>
    <button class="tool-btn" id="bg-grid" onclick="setBoardTheme('grid')">Grid</button>
    <button class="tool-btn" id="bg-ruled" onclick="setBoardTheme('ruled')">Ruled</button>
    <button class="tool-btn" id="bg-dark" onclick="setBoardTheme('dark')">Dark Slate</button>
  </div>

  <!-- Bottom Right: History, Image Import & PNG Export -->
  <div class="hud-pill bottom-right-dock">
    <button class="tool-btn" id="undoBtn" onclick="undo()" disabled title="Undo (Ctrl+Z)">↩️ Undo</button>
    <button class="tool-btn" id="redoBtn" onclick="redo()" disabled title="Redo (Ctrl+Y)">↪️ Redo</button>
    <div class="divider-v"></div>
    <input type="file" id="imgUpload" accept="image/*" style="display:none;" onchange="importImage(event)">
    <button class="tool-btn" onclick="document.getElementById('imgUpload').click()" title="Insert Image onto Board">🖼️ Image</button>
    <button class="tool-btn" onclick="clearBoard()" style="color:#dc2626;" title="Clear Drawing Layer">🗑️ Clear</button>
    <button class="tool-btn active" onclick="downloadPNG()" style="background:#0f172a;" title="Export High-Res PNG">📥 Export PNG</button>
  </div>
</div>

<script>
  const wrapper = document.getElementById("studioWrapper");
  const bgCanvas = document.getElementById("bgCanvas");
  const bgCtx = bgCanvas.getContext("2d");
  const drawCanvas = document.getElementById("drawCanvas");
  const ctx = drawCanvas.getContext("2d", { willReadFrequently: true });
  const textInput = document.getElementById("floatingTextInput");

  let drawing = false;
  let currentTool = "pen";
  let currentColor = "#111827";
  let currentSize = 3;
  let fillShapes = false;
  let boardTheme = "blank";

  let startX = 0;
  let startY = 0;
  let snapshot = null;
  let strokePoints = [];
  let pendingTextCoords = null;

  let undoStack = [];
  let redoStack = [];
  const MAX_HISTORY = 30;

  // Render Background Surface on Layer 1 (Never interferes with Layer 2 ink)
  function setBoardTheme(theme) {
    boardTheme = theme;
    document.querySelectorAll(".bottom-left-dock .tool-btn").forEach(b => b.classList.remove("active"));
    document.getElementById("bg-" + theme).classList.add("active");

    const w = bgCanvas.width;
    const h = bgCanvas.height;
    bgCtx.clearRect(0, 0, w, h);

    if (theme === "dark") {
      bgCtx.fillStyle = "#1e293b";
      bgCtx.fillRect(0, 0, w, h);
      // Subtle dark grid dots
      bgCtx.fillStyle = "rgba(148, 163, 184, 0.18)";
      for (let x = 24; x < w; x += 24) {
        for (let y = 24; y < h; y += 24) {
          bgCtx.fillRect(x, y, 1.5, 1.5);
        }
      }
      // Auto-switch black ink to chalk white for visibility
      if (currentColor === "#111827") {
        selectColor("#f8fafc", document.getElementById("swatch-white"));
      }
    } else {
      bgCtx.fillStyle = "#ffffff";
      bgCtx.fillRect(0, 0, w, h);
      if (currentColor === "#f8fafc") {
        selectColor("#111827", document.getElementById("swatch-black"));
      }

      if (theme === "dots") {
        bgCtx.fillStyle = "#cbd5e1";
        for (let x = 24; x < w; x += 24) {
          for (let y = 24; y < h; y += 24) {
            bgCtx.beginPath();
            bgCtx.arc(x, y, 1.3, 0, Math.PI * 2);
            bgCtx.fill();
          }
        }
      } else if (theme === "grid") {
        bgCtx.strokeStyle = "#f1f5f9";
        bgCtx.lineWidth = 1;
        for (let x = 0; x <= w; x += 28) {
          bgCtx.beginPath(); bgCtx.moveTo(x, 0); bgCtx.lineTo(x, h); bgCtx.stroke();
        }
        for (let y = 0; y <= h; y += 28) {
          bgCtx.beginPath(); bgCtx.moveTo(0, y); bgCtx.lineTo(w, y); bgCtx.stroke();
        }
      } else if (theme === "ruled") {
        bgCtx.strokeStyle = "#e2e8f0";
        bgCtx.lineWidth = 1;
        for (let y = 40; y <= h; y += 34) {
          bgCtx.beginPath(); bgCtx.moveTo(0, y); bgCtx.lineTo(w, y); bgCtx.stroke();
        }
        // Classic margin line
        bgCtx.strokeStyle = "#fecaca";
        bgCtx.beginPath(); bgCtx.moveTo(84, 0); bgCtx.lineTo(84, h); bgCtx.stroke();
      }
    }
  }

  // Initialize white plain board
  setBoardTheme("blank");

  function updateStatusPill() {
    const label = currentTool.charAt(0).toUpperCase() + currentTool.slice(1);
    document.getElementById("statusPill").innerText = `${label} • ${currentSize}px • Ctrl+Z Undo`;
  }

  function updateHistoryButtons() {
    document.getElementById("undoBtn").disabled = undoStack.length === 0;
    document.getElementById("redoBtn").disabled = redoStack.length === 0;
  }

  function saveState() {
    if (undoStack.length >= MAX_HISTORY) undoStack.shift();
    undoStack.push(ctx.getImageData(0, 0, drawCanvas.width, drawCanvas.height));
    redoStack = [];
    updateHistoryButtons();
  }

  function undo() {
    if (undoStack.length === 0) return;
    redoStack.push(ctx.getImageData(0, 0, drawCanvas.width, drawCanvas.height));
    ctx.putImageData(undoStack.pop(), 0, 0);
    updateHistoryButtons();
  }

  function redo() {
    if (redoStack.length === 0) return;
    undoStack.push(ctx.getImageData(0, 0, drawCanvas.width, drawCanvas.height));
    ctx.putImageData(redoStack.pop(), 0, 0);
    updateHistoryButtons();
  }

  function selectColor(color, btnEl) {
    currentColor = color;
    document.getElementById("customColor").value = color;
    document.querySelectorAll(".swatch").forEach(el => el.classList.remove("active"));
    if (btnEl) btnEl.classList.add("active");
    if (currentTool === "eraser") setTool("pen");
  }

  function setSize(size, btnEl) {
    currentSize = size;
    document.querySelectorAll(".stroke-btn").forEach(el => el.classList.remove("active"));
    if (btnEl) btnEl.classList.add("active");
    updateStatusPill();
  }

  function toggleFill() {
    fillShapes = !fillShapes;
    const btn = document.getElementById("fillToggleBtn");
    btn.classList.toggle("active", fillShapes);
    btn.innerText = fillShapes ? "Fill: On" : "Fill: Off";
  }

  function setTool(tool) {
    commitPendingText();
    currentTool = tool;
    document.querySelectorAll(".top-dock .tool-btn").forEach(btn => btn.classList.remove("active"));
    const targetBtn = document.getElementById("tool-" + tool);
    if (targetBtn) targetBtn.classList.add("active");
    drawCanvas.style.cursor = (tool === "text") ? "text" : "crosshair";
    updateStatusPill();
  }

  // Scaled Coordinate Mapper (1:1 precision regardless of screen size)
  function getPos(e) {
    const rect = drawCanvas.getBoundingClientRect();
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const clientY = e.touches ? e.touches[0].clientY : e.clientY;
    const scaleX = drawCanvas.width / rect.width;
    const scaleY = drawCanvas.height / rect.height;
    return {
      x: (clientX - rect.left) * scaleX,
      y: (clientY - rect.top) * scaleY,
      rawX: clientX - rect.left,
      rawY: clientY - rect.top
    };
  }

  // Floating Text Annotation Handlers
  function openTextBox(pos) {
    commitPendingText();
    pendingTextCoords = { x: pos.x, y: pos.y };
    textInput.style.left = Math.min(pos.rawX, wrapper.clientWidth - 180) + "px";
    textInput.style.top = Math.max(65, Math.min(pos.rawY - 14, wrapper.clientHeight - 60)) + "px";
    textInput.style.color = currentColor;
    textInput.style.background = (boardTheme === "dark") ? "rgba(30, 41, 59, 0.95)" : "rgba(255, 255, 255, 0.95)";
    textInput.value = "";
    textInput.style.display = "block";
    setTimeout(() => textInput.focus(), 10);
  }

  function commitPendingText() {
    if (textInput.style.display === "block" && pendingTextCoords) {
      const val = textInput.value.trim();
      if (val) {
        saveState();
        ctx.save();
        ctx.globalCompositeOperation = "source-over";
        ctx.globalAlpha = 1.0;
        const fontSize = Math.max(18, currentSize * 4);
        ctx.font = `600 ${fontSize}px -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`;
        ctx.fillStyle = currentColor;
        ctx.textBaseline = "middle";
        ctx.fillText(val, pendingTextCoords.x, pendingTextCoords.y);
        ctx.restore();
      }
    }
    textInput.style.display = "none";
    textInput.value = "";
    pendingTextCoords = null;
  }

  textInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      commitPendingText();
    } else if (e.key === "Escape") {
      textInput.style.display = "none";
      pendingTextCoords = null;
    }
  });

  // Geometry Drawing Helpers
  function drawArrow(fromX, fromY, toX, toY) {
    const headLen = Math.max(14, currentSize * 3.8);
    const angle = Math.atan2(toY - fromY, toX - fromX);
    ctx.beginPath();
    ctx.moveTo(fromX, fromY);
    ctx.lineTo(toX, toY);
    ctx.stroke();

    ctx.beginPath();
    ctx.moveTo(toX, toY);
    ctx.lineTo(toX - headLen * Math.cos(angle - Math.PI / 6), toY - headLen * Math.sin(angle - Math.PI / 6));
    ctx.lineTo(toX - headLen * Math.cos(angle + Math.PI / 6), toY - headLen * Math.sin(angle + Math.PI / 6));
    ctx.closePath();
    ctx.fillStyle = currentColor;
    ctx.fill();
  }

  function applyShapeFill() {
    if (fillShapes) {
      ctx.save();
      ctx.globalAlpha = 0.16;
      ctx.fillStyle = currentColor;
      ctx.fill();
      ctx.restore();
    }
  }

  function startDraw(e) {
    const pos = getPos(e);

    if (currentTool === "text") {
      openTextBox(pos);
      return;
    }

    commitPendingText();
    drawing = true;
    startX = pos.x;
    startY = pos.y;
    strokePoints = [pos];

    saveState();
    snapshot = ctx.getImageData(0, 0, drawCanvas.width, drawCanvas.height);

    ctx.lineCap = "round";
    ctx.lineJoin = "round";

    if (currentTool === "eraser") {
      ctx.globalCompositeOperation = "destination-out";
      ctx.globalAlpha = 1.0;
      ctx.lineWidth = currentSize * 4;
      ctx.beginPath();
      ctx.moveTo(startX, startY);
      ctx.lineTo(startX, startY);
      ctx.stroke();
    } else if (currentTool === "pen") {
      ctx.globalCompositeOperation = "source-over";
      ctx.globalAlpha = 1.0;
      ctx.strokeStyle = currentColor;
      ctx.lineWidth = currentSize;
      ctx.beginPath();
      ctx.moveTo(startX, startY);
      ctx.lineTo(startX, startY);
      ctx.stroke();
    }
  }

  function draw(e) {
    if (!drawing) return;
    const pos = getPos(e);

    if (currentTool === "pen" || currentTool === "eraser") {
      ctx.lineTo(pos.x, pos.y);
      ctx.stroke();
    } else if (currentTool === "highlighter") {
      // Single-pass translucent rendering prevents dark overlapping joints
      strokePoints.push(pos);
      ctx.putImageData(snapshot, 0, 0);
      ctx.save();
      ctx.globalCompositeOperation = "source-over";
      ctx.globalAlpha = 0.32;
      ctx.strokeStyle = currentColor;
      ctx.lineWidth = currentSize * 5;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      ctx.moveTo(strokePoints[0].x, strokePoints[0].y);
      for (let i = 1; i < strokePoints.length; i++) {
        ctx.lineTo(strokePoints[i].x, strokePoints[i].y);
      }
      ctx.stroke();
      ctx.restore();
    } else {
      // Live Geometric Shape Preview
      ctx.putImageData(snapshot, 0, 0);
      ctx.save();
      ctx.globalCompositeOperation = "source-over";
      ctx.globalAlpha = 1.0;
      ctx.strokeStyle = currentColor;
      ctx.lineWidth = currentSize;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";

      if (currentTool === "line") {
        ctx.beginPath();
        ctx.moveTo(startX, startY);
        ctx.lineTo(pos.x, pos.y);
        ctx.stroke();
      } else if (currentTool === "arrow") {
        drawArrow(startX, startY, pos.x, pos.y);
      } else if (currentTool === "rect") {
        ctx.beginPath();
        ctx.rect(startX, startY, pos.x - startX, pos.y - startY);
        applyShapeFill();
        ctx.stroke();
      } else if (currentTool === "diamond") {
        const midX = (startX + pos.x) / 2;
        const midY = (startY + pos.y) / 2;
        ctx.beginPath();
        ctx.moveTo(midX, startY);
        ctx.lineTo(pos.x, midY);
        ctx.lineTo(midX, pos.y);
        ctx.lineTo(startX, midY);
        ctx.closePath();
        applyShapeFill();
        ctx.stroke();
      } else if (currentTool === "circle") {
        const radius = Math.hypot(pos.x - startX, pos.y - startY);
        ctx.beginPath();
        ctx.arc(startX, startY, radius, 0, Math.PI * 2);
        applyShapeFill();
        ctx.stroke();
      }
      ctx.restore();
    }
  }

  function stopDraw() {
    if (!drawing) return;
    drawing = false;
    ctx.globalCompositeOperation = "source-over";
    ctx.globalAlpha = 1.0;
    ctx.beginPath();
  }

  function clearBoard() {
    commitPendingText();
    saveState();
    ctx.clearRect(0, 0, drawCanvas.width, drawCanvas.height);
  }

  // Import an image onto the whiteboard for annotation
  function importImage(event) {
    const file = event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function(evt) {
      const img = new Image();
      img.onload = function() {
        saveState();
        const maxW = drawCanvas.width * 0.65;
        const maxH = drawCanvas.height * 0.65;
        const ratio = Math.min(maxW / img.width, maxH / img.height, 1);
        const w = img.width * ratio;
        const h = img.height * ratio;
        const x = (drawCanvas.width - w) / 2;
        const y = (drawCanvas.height - h) / 2;
        ctx.drawImage(img, x, y, w, h);
      };
      img.src = evt.target.result;
    };
    reader.readAsDataURL(file);
    event.target.value = "";
  }

  // Merge Background Layer + Drawing Layer for Crisp PNG Export
  function downloadPNG() {
    commitPendingText();
    const exportCanvas = document.createElement("canvas");
    exportCanvas.width = drawCanvas.width;
    exportCanvas.height = drawCanvas.height;
    const exCtx = exportCanvas.getContext("2d");

    exCtx.drawImage(bgCanvas, 0, 0);
    exCtx.drawImage(drawCanvas, 0, 0);

    const link = document.createElement("a");
    const stamp = new Date().toISOString().slice(0, 19).replace(/[:T]/g, "-");
    link.download = `sketchflow-${stamp}.png`;
    link.href = exportCanvas.toDataURL("image/png");
    link.click();
  }

  // Keyboard Shortcuts (Undo, Redo, and Number Keys 1-9 for Tools)
  window.addEventListener("keydown", (e) => {
    if (document.activeElement === textInput) return;

    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") {
      e.preventDefault();
      if (e.shiftKey) redo();
      else undo();
    } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y") {
      e.preventDefault();
      redo();
    } else {
      const keyMap = {
        "1": "pen", "2": "highlighter", "3": "arrow",
        "4": "line", "5": "rect", "6": "diamond",
        "7": "circle", "8": "text", "9": "eraser"
      };
      if (keyMap[e.key]) setTool(keyMap[e.key]);
    }
  });

  drawCanvas.addEventListener("mousedown", startDraw);
  drawCanvas.addEventListener("mousemove", draw);
  drawCanvas.addEventListener("mouseup", stopDraw);
  drawCanvas.addEventListener("mouseleave", stopDraw);

  drawCanvas.addEventListener("touchstart", startDraw);
  drawCanvas.addEventListener("touchmove", draw);
  drawCanvas.addEventListener("touchend", stopDraw);
</script>
</body>
</html>
"""

components.html(studio_html, height=660)