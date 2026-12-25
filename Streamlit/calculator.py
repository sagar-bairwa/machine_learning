import streamlit as st

# 1. Page configuration
st.set_page_config(page_title="CalcPro | Minimal Calculator", page_icon="🧮", layout="centered")

# 2. Custom CSS for calculator chassis, display screen, and buttons
st.markdown("""
<style>
    .block-container {
        max-width: 440px;
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Digital Display Screen */
    .calc-screen {
        background: linear-gradient(180deg, #111827 0%, #1f2937 100%);
        border: 1px solid #374151;
        border-radius: 14px;
        padding: 18px 20px;
        margin-bottom: 14px;
        text-align: right;
        box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.45);
        font-family: 'Courier New', Courier, monospace;
    }
    .calc-expression {
        color: #9ca3af;
        font-size: 15px;
        min-height: 22px;
        margin-bottom: 4px;
        letter-spacing: 0.5px;
    }
    .calc-main {
        color: #f9fafb;
        font-size: 34px;
        font-weight: 700;
        overflow-x: auto;
        white-space: nowrap;
    }
    .calc-error {
        color: #f87171;
        font-size: 20px;
        font-weight: 600;
    }

    /* Keypad Button Styling */
    div.stButton > button {
        height: 54px;
        border-radius: 10px;
        font-size: 18px;
        font-weight: 600;
        border: 1px solid #e5e7eb;
        transition: all 0.12s ease;
    }
    div.stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 3px 6px rgba(0, 0, 0, 0.08);
    }
</style>
""", unsafe_allow_html=True)

# 3. Initialize Session State variables
if "current_input" not in st.session_state:
    st.session_state.current_input = "0"
if "first_num" not in st.session_state:
    st.session_state.first_num = None
if "operator" not in st.session_state:
    st.session_state.operator = None
if "last_equation" not in st.session_state:
    st.session_state.last_equation = ""
if "reset_next" not in st.session_state:
    st.session_state.reset_next = False
if "error_msg" not in st.session_state:
    st.session_state.error_msg = ""
if "history" not in st.session_state:
    st.session_state.history = []

# 4. Safe Arithmetic Engine
def compute(a, b, op):
    if op == "+":
        return a + b, ""
    elif op == "-":
        return a - b, ""
    elif op == "×":
        return a * b, ""
    elif op == "÷":
        if b == 0:
            return None, "Cannot divide by zero"
        return a / b, ""
    elif op == "^":
        try:
            res = a ** b
            if abs(res) > 1e15:
                return None, "Number too large"
            return res, ""
        except OverflowError:
            return None, "Overflow error"
    return b, ""

def format_number(val):
    if val is None:
        return "0"
    if isinstance(val, float) and val.is_integer():
        return str(int(val))
    return str(round(val, 6)) if isinstance(val, float) else str(val)

# 5. Button Handler Functions
def press_digit(digit):
    st.session_state.error_msg = ""
    if st.session_state.reset_next:
        st.session_state.current_input = digit
        st.session_state.last_equation = ""
        st.session_state.reset_next = False
    else:
        if st.session_state.current_input == "0":
            st.session_state.current_input = digit
        else:
            if len(st.session_state.current_input) < 14:
                st.session_state.current_input += digit

def press_decimal():
    st.session_state.error_msg = ""
    if st.session_state.reset_next:
        st.session_state.current_input = "0."
        st.session_state.last_equation = ""
        st.session_state.reset_next = False
    elif "." not in st.session_state.current_input:
        st.session_state.current_input += "."

def press_clear():
    st.session_state.current_input = "0"
    st.session_state.first_num = None
    st.session_state.operator = None
    st.session_state.last_equation = ""
    st.session_state.reset_next = False
    st.session_state.error_msg = ""

def press_backspace():
    st.session_state.error_msg = ""
    if st.session_state.reset_next:
        return
    if len(st.session_state.current_input) > 1:
        st.session_state.current_input = st.session_state.current_input[:-1]
    else:
        st.session_state.current_input = "0"

def press_operator(op):
    st.session_state.error_msg = ""
    st.session_state.last_equation = ""
    current_val = float(st.session_state.current_input)

    if st.session_state.first_num is not None and st.session_state.operator and not st.session_state.reset_next:
        res, err = compute(st.session_state.first_num, current_val, st.session_state.operator)
        if err:
            st.session_state.error_msg = err
            st.session_state.first_num = None
            st.session_state.operator = None
            st.session_state.reset_next = True
            return
        st.session_state.first_num = res
        st.session_state.current_input = format_number(res)
    else:
        st.session_state.first_num = current_val

    st.session_state.operator = op
    st.session_state.reset_next = True

def press_equals():
    if st.session_state.first_num is None or st.session_state.operator is None:
        return

    a = st.session_state.first_num
    b = float(st.session_state.current_input)
    op = st.session_state.operator

    res, err = compute(a, b, op)
    if err:
        st.session_state.error_msg = err
        st.session_state.current_input = "0"
        st.session_state.last_equation = ""
    else:
        formatted_res = format_number(res)
        # Equation ko screen ke top par dikhane ke liye save karna
        st.session_state.last_equation = f"{format_number(a)} {op} {format_number(b)} ="
        
        record = f"{format_number(a)} {op} {format_number(b)} = {formatted_res}"
        st.session_state.history.insert(0, record)
        st.session_state.current_input = formatted_res

    st.session_state.first_num = None
    st.session_state.operator = None
    st.session_state.reset_next = True

# 6. Header & Digital Display Rendering
st.markdown("#### 🧮 CalcPro")

# Agar calculation chal rahi hai toh pending operator dikhao, warna complete hui last_equation dikhao
if st.session_state.first_num is not None and st.session_state.operator:
    expression_text = f"{format_number(st.session_state.first_num)} {st.session_state.operator}"
else:
    expression_text = st.session_state.last_equation

display_body = (
    f'<div class="calc-error">{st.session_state.error_msg}</div>'
    if st.session_state.error_msg
    else f'<div class="calc-main">{st.session_state.current_input}</div>'
)

st.markdown(f"""
<div class="calc-screen">
    <div class="calc-expression">{expression_text}</div>
    {display_body}
</div>
""", unsafe_allow_html=True)

# 7. Tactile 4x5 Keypad Grid
r1 = st.columns(4)
r1[0].button("C", on_click=press_clear, use_container_width=True)
r1[1].button("⌫", on_click=press_backspace, use_container_width=True)
r1[2].button("^", on_click=press_operator, args=("^",), use_container_width=True)
r1[3].button("÷", on_click=press_operator, args=("÷",), type="primary", use_container_width=True)

r2 = st.columns(4)
r2[0].button("7", on_click=press_digit, args=("7",), use_container_width=True)
r2[1].button("8", on_click=press_digit, args=("8",), use_container_width=True)
r2[2].button("9", on_click=press_digit, args=("9",), use_container_width=True)
r2[3].button("×", on_click=press_operator, args=("×",), type="primary", use_container_width=True)

r3 = st.columns(4)
r3[0].button("4", on_click=press_digit, args=("4",), use_container_width=True)
r3[1].button("5", on_click=press_digit, args=("5",), use_container_width=True)
r3[2].button("6", on_click=press_digit, args=("6",), use_container_width=True)
r3[3].button("-", on_click=press_operator, args=("-",), type="primary", use_container_width=True)

r4 = st.columns(4)
r4[0].button("1", on_click=press_digit, args=("1",), use_container_width=True)
r4[1].button("2", on_click=press_digit, args=("2",), use_container_width=True)
r4[2].button("3", on_click=press_digit, args=("3",), use_container_width=True)
r4[3].button("+", on_click=press_operator, args=("+",), type="primary", use_container_width=True)

r5 = st.columns([2, 1, 1])
r5[0].button("0", on_click=press_digit, args=("0",), use_container_width=True)
r5[1].button(".", on_click=press_decimal, use_container_width=True)
r5[2].button("=", on_click=press_equals, type="primary", use_container_width=True)

# 8. Collapsible Recent History Tape
if st.session_state.history:
    with st.expander("🕒 Recent Calculations", expanded=False):
        for item in st.session_state.history[:5]:
            st.code(item, language="text")
        if st.button("Clear History", use_container_width=True):
            st.session_state.history = []
            st.rerun()