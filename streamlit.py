import streamlit as st

# st.title("Hello Welcome")
# st.write("this is my first streamlit web app")

# ## input widget
# name = st.text_input("Enter your name: ")
# age = st.slider("Enter you age ", 18,60)

# if st.button("Submit"):
#     st.write(f"Hello {name}, you are {age} years old")

# import pandas as pd

# names = ["Aarav", "Priya", "Rohan"]
# scores = [88, 94, 79]

# df = pd.DataFrame({
#     "Name": names,
#     "Score": scores
# })

# st.dataframe(df)

# Student Result app

# App ka main title set karne ke liye
st.title("Student Result App")

# User se student ka naam lene ke liye text input box
name = st.text_input("Enter student name:", placeholder="e.g., Rahul Sharma")

# User se marks lene ke liye number input box
# min_value=1 aur max_value=100 lagane se user 1 se 100 ke beech hi number daal payega
# value=None rakhne se shuruat mein box khali rahega (0 default nahi aayega)
# step=1 se marks integer (poora number) mein badhenge
marks = st.number_input(
    "Enter marks (1 - 100):",
    min_value=1,
    max_value=100,
    value=None,
    step=1,
    placeholder="Enter marks between 1 and 100"
)

# .strip() aage-peeche ke faltu spaces hata deta hai (taaki koi sirf spacebar dabakar submit na kar de)
clean_name = name.strip()

# Check karna ki dono fields sahi se bhari hain ya nahi
# Agar naam khali hai, ya naam mein numbers hain, ya marks khali hain toh button disabled rahega
is_invalid_input = (not clean_name) or (not clean_name.replace(" ", "").isalpha()) or (marks is None)

# Agar user ne naam mein number ya special character daal diya toh turant warning dikhana
if clean_name and not clean_name.replace(" ", "").isalpha():
    st.warning("Naam mein sirf alphabets (A-Z) allowed hain, numbers nahi.")

# Submit button: 'disabled=is_invalid_input' ki wajah se jab tak valid naam aur marks nahi dalenge, button click nahi hoga
if st.button("Show Result", disabled=is_invalid_input):
    
    # Result logic check karna
    if marks > 50:
        st.success(f"Congratulations! {clean_name} has passed with {marks} marks.")
    else:
        st.error(f"Sorry, {clean_name} has failed with {marks} marks.")