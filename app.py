import streamlit as st
import google.generativeai as genai

st.title("मेरा AI असिस्टेंट")

api_key = st.text_input("API Key डालें", type="password")
prompt = st.text_input("अपना सवाल पूछें")

if st.button("जवाब पाएँ") and api_key and prompt:

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel('models/gemini-1.5-flash')
    response = model.generate_content(prompt)
    st.st.write(response.text)

