import streamlit as st
import google.generativeai as genai

st.title(
    "मेरा AI असिस्टेंट"
)

user_input = st.text_input("अपना सवाल पूछें")

if st.button("जवाब पाएँ") and user_input:
  genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
  model = genai.GenerativeModel(
      "gemini-3.5-flash-lite"
  )
  response = model.generate_content(user_input)
  answer = response.text
  st.write(answer)

  js_code = f"""
    <script>
    const utterance = new SpeechSynthesisUtterance({repr(answer)});
    window.speechSynthesis.speak(utterance);
    </script>
    """
  st.components.v1.html(
      js_code, height=0
  )


