import google.generativeai as genai
import streamlit as st
from PIL import Image

st.title(
    "मेरा AI असिस्टेंट - ऑल-इन-वन"
)

# साइडबार या टैब चुनें
option = st.sidebar.selectbox(
    "क्या करना चाहते हैं?", ["सवाल पूछें", "फोटो का विश्लेषण", "इमेज प्रॉम्ट बनाएँ"]
)

genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-3.5-flash-lite")

if option == "सवाल पूछें":
  user_input = st.text_input("अपना सवाल पूछें")
  if st.button("जवाब पाएँ") and user_input:
    response = model.generate_content(user_input)
    answer = response.text
    st.write("### जवाब:")
    st.write(answer)

    # डाउनलोड बटन
    st.download_button(
        label="जवाब डाउनलोड करें",
        data=answer,
        file_name="ai_response.txt",
        mime="text/plain",
    )

elif option == "फोटो का विश्लेषण":
  uploaded_file = st.file_uploader(
      "अपनी फोटो अपलोड करें", type=["jpg", "png", "jpeg"]
  )
  if uploaded_file is not None:
    image = Image.open(uploaded_file)
    st.image(image, caption="अपलोड की गई फोटो", use_container_width=True)

    if st.button("फोटो का विश्लेषण करें"):
      prompt = (
          "इस फोटो का विश्लेषण करें। बताएं कि यह कैसी है (अच्छी है या नहीं),"
          " इसके लिए कुछ उपयुक्त इमोजी दें, और इसमें क्या खास है यह भी"
          " बताएं।"
      )
      response = model.generate_content([prompt, image])
      st.write("### AI का विश्लेषण:")
      st.write(response.text)

elif option == "इमेज प्रॉम्ट बनाएँ":
  image_idea = st.text_input("आप कैसी इमेज बनाना चाहते हैं?")
  if st.button("प्रॉम्ट तैयार करें") and image_idea:
    prompt = (
        f"इस विचार: '{image_idea}' के आधार पर एक बहुत ही विस्तृत और सुंदर"
        " AI इमेज जनरेटर (जैसे Midjourney या DALL-E) के लिए प्रॉम्ट तैयार"
        " करें।"
    )
    response = model.generate_content(prompt)
    st.write("### तैयार इमेज प्रॉम्ट:")
    st.write(response.text)
    st.info(
        "इस प्रॉम्ट को कॉपी करके किसी भी इमेज जनरेटर में डालकर इमेज बनवा सकते हैं।"
    )
