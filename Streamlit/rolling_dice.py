import streamlit as st
import streamlit.components.v1 as components
import random
import time

# 1. Basic page setup
st.set_page_config(page_title="3D Dice Roller", page_icon="🎲", layout="centered")

st.title("🎲 3D Dice Roller")
st.write("Click the button below to roll the 3D dice and get a random number.")

# 2. Session state to remember the current dice face and roll count
if "dice_value" not in st.session_state:
    st.session_state.dice_value = 1
if "roll_count" not in st.session_state:
    st.session_state.roll_count = 0

# 3. Roll button
if st.button("Roll Dice", type="primary", use_container_width=True):
    # Generate a random integer between 1 and 6
    st.session_state.dice_value = random.randint(1, 6)
    st.session_state.roll_count += 1

result = st.session_state.dice_value
roll_id = st.session_state.roll_count

# 4. Target 3D rotation angles (in degrees) to bring each face to the front
# Adding extra 720 degrees ensures the dice tumbles smoothly on every click
spin_offset = 720 if roll_id > 0 else 0

face_rotations = {
    1: (0 + spin_offset, 0 + spin_offset),      # Front face
    2: (0 + spin_offset, 180 + spin_offset),    # Back face
    3: (0 + spin_offset, -90 + spin_offset),    # Right face
    4: (0 + spin_offset, 90 + spin_offset),     # Left face
    5: (-90 + spin_offset, 0 + spin_offset),    # Top face
    6: (90 + spin_offset, 0 + spin_offset),     # Bottom face
}

target_x, target_y = face_rotations[result]

# 5. HTML + CSS 3D Cube Stage
dice_html = f"""
<!DOCTYPE html>
<html>
<head>
<style>
  body {{
    display: flex;
    justify-content: center;
    align-items: center;
    height: 240px;
    margin: 0;
    background: transparent;
    font-family: sans-serif;
  }}

  /* 3D Perspective container */
  .scene {{
    width: 120px;
    height: 120px;
    perspective: 600px;
  }}

  /* The 3D Cube */
  .cube {{
    width: 100%;
    height: 100%;
    position: relative;
    transform-style: preserve-3d;
    /* Starting slight angle so 3D depth is visible before rolling */
    transform: rotateX(-25deg) rotateY(35deg);
    transition: transform 1.2s cubic-bezier(0.2, 0.85, 0.3, 1.05);
  }}

  /* Styling for all 6 faces of the dice */
  .face {{
    position: absolute;
    width: 120px;
    height: 120px;
    background: linear-gradient(145deg, #ffffff, #e6e9ef);
    border: 2px solid #d1d5db;
    border-radius: 18px;
    box-shadow: inset 0 0 15px rgba(0, 0, 0, 0.08);
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    grid-template-rows: repeat(3, 1fr);
    padding: 14px;
    box-sizing: border-box;
  }}

  /* 3D placement of each face in space */
  .front  {{ transform: rotateY(0deg) translateZ(60px); }}
  .back   {{ transform: rotateY(180deg) translateZ(60px); }}
  .right  {{ transform: rotateY(90deg) translateZ(60px); }}
  .left   {{ transform: rotateY(-90deg) translateZ(60px); }}
  .top    {{ transform: rotateX(90deg) translateZ(60px); }}
  .bottom {{ transform: rotateX(-90deg) translateZ(60px); }}

  /* Dice dots (pips) */
  .dot {{
    width: 20px;
    height: 20px;
    background: #1f2937;
    border-radius: 50%;
    align-self: center;
    justify-self: center;
    box-shadow: inset 0 2px 4px rgba(0,0,0,0.4);
  }}

  /* Red center dot for Face 1 (classic look) */
  .front .dot {{
    background: #ef4444;
    width: 24px;
    height: 24px;
  }}

  /* Grid positions for dots */
  .tl {{ grid-area: 1 / 1; }}
  .tr {{ grid-area: 1 / 3; }}
  .ml {{ grid-area: 2 / 1; }}
  .mc {{ grid-area: 2 / 2; }}
  .mr {{ grid-area: 2 / 3; }}
  .bl {{ grid-area: 3 / 1; }}
  .br {{ grid-area: 3 / 3; }}
</style>
</head>
<body>

<div class="scene">
  <div class="cube" id="diceCube">
    <!-- Face 1 -->
    <div class="face front">
      <span class="dot mc"></span>
    </div>
    <!-- Face 2 -->
    <div class="face back">
      <span class="dot tl"></span>
      <span class="dot br"></span>
    </div>
    <!-- Face 3 -->
    <div class="face right">
      <span class="dot tl"></span>
      <span class="dot mc"></span>
      <span class="dot br"></span>
    </div>
    <!-- Face 4 -->
    <div class="face left">
      <span class="dot tl"></span>
      <span class="dot tr"></span>
      <span class="dot bl"></span>
      <span class="dot br"></span>
    </div>
    <!-- Face 5 -->
    <div class="face top">
      <span class="dot tl"></span>
      <span class="dot tr"></span>
      <span class="dot mc"></span>
      <span class="dot bl"></span>
      <span class="dot br"></span>
    </div>
    <!-- Face 6 -->
    <div class="face bottom">
      <span class="dot tl"></span>
      <span class="dot tr"></span>
      <span class="dot ml"></span>
      <span class="dot mr"></span>
      <span class="dot bl"></span>
      <span class="dot br"></span>
    </div>
  </div>
</div>

<script>
  // Trigger the 3D rotation slightly after load so CSS transition animates smoothly
  const rollCount = {roll_id};
  if (rollCount > 0) {{
    setTimeout(() => {{
      const cube = document.getElementById("diceCube");
      cube.style.transform = "rotateX({target_x}deg) rotateY({target_y}deg)";
    }}, 50);
  }}
</script>

</body>
</html>
"""

# Render the 3D dice component
components.html(dice_html, height=250)

# 6. Display the final answer once the dice finishes rolling
if roll_id > 0:
    time.sleep(1.2)  # Wait for the 1.2s 3D spin animation to finish
    st.success(f"🎯 You rolled a **{result}**!")