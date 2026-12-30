import streamlit as st
import google.generativeai as genai

st.title(
    "मेरा AI असिस्टेंट"
)

user_input = st.text_input("अपना सवाल पूछें")

if st.button("जवाब पाएँ") and user_input:
  genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
  model = genai.GenerativeModel("gemini-3.5-flash-lite")
  response = model.generate_content(user_input)
  st.write(response.text)

