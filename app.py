import streamlit as st
import google.generativeai as genai

st.title("मेरा AI असिस्टेंट")

api_key = st.text_input("अपनी API Key डालें", type="password")
user_input = st.text_input("अपना सवाल पूछें")

if st.button("जवाब पाएँ") and api_key and user_input:
  try:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(user_input)
    st.write(response.text)
  except Exception as e:
    st.error(f'त्रुटि हुई: {e}')
