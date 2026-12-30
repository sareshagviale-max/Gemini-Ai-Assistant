import google.generativeai as genai
import streamlit as st
from PIL import Image

st.title(
    "मेरा AI असिस्टेंट - ऑल-इन-वन"
)

# सिस्टम प्रॉम्प्ट: AI को मेरी तरह व्यवहार करने का निर्देश
system_prompt = (
    "You are a helpful, sharp, warm, and proactive AI assistant. Be concise, concrete, and directly address the user's needs with specifics and actionable steps. Maintain a warm, conversational tone."
)

# साइडबार में टूल चुनें
tool = st.sidebar.radio(
    "आप क्या करना चाहते हैं?",
    [
        "AI से सवाल पूछें",
        "इमेज प्रॉम्ट बनाएँ",
        "फोटो का विश्लेषण",
        "वीडियो का विश्लेषण",
    ],
)

genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
# सिस्टम प्रॉम्प्ट के साथ मॉडल कॉन्फ़िगरेशन
model = genai.GenerativeModel(
    model_name="gemini-3.5-flash-lite",
    system_instruction=system_prompt,
)

# 1. AI से सवाल पूछें
if tool == "AI से सवाल पूछें":
  st.header("सवाल पूछें और जवाब सुनें")
  user_input = st.text_input("अपना सवाल लिखें")

  if st.button("जवाब पाएँ") and user_input:
    response = model.generate_content(user_input)
    answer = response.text

    st.write("### AI का जवाब:")
    st.write(answer)

    # आवाज़ में सुनाने के लिए JS
    js_code = f"""
        <script>
        const utterance = new SpeechSynthesisUtterance({repr(answer)});
        window.speechSynthesis.speak(utterance);
        </script>
        """
    st.components.v1.html(js_code, height=0)

    # डाउनलोड बटन
    st.download_button(
        label="जवाब डाउनलोड करें",
        data=answer,
        file_name="ai_response.txt",
        mime="text/plain",
    )

# 2. इमेज प्रॉम्ट बनाएँ
elif tool == "इमेज प्रॉम्ट बनाएँ":
  st.header("इमेज बनाने के लिए प्रॉम्ट बनाएँ")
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
        "इस प्रॉम्ट को कॉपी करके किसी भी इमेज जनरेटर में डालकर इमेज बनवा"
        " सकते हैं।"
    )

# 3. फोटो का विश्लेषण
elif tool == "फोटो का विश्लेषण":
  st.header("फोटो अपलोड करें और विश्लेषण पाएँ")
  uploaded_file = st.file_uploader(
      "फोटो अपलोड करें", type=["jpg", "png", "jpeg"]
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

# 4. वीडियो का विश्लेषण
elif tool == "वीडियो का विश्लेषण":
  st.header("वीडियो का लिंक या डिटेल्स दें")
  video_info = st.text_input("वीडियो के बारे में लिखें या उसका लिंक दें:")

  if st.button("वीडियो का विश्लेषण करें") and video_info:
    prompt = (
        f"इस वीडियो जानकारी: '{video_info}' का विश्लेषण करें। बताएं कि यह"
        " कैसी है, इसके फायदे-नुकसान बताएं और कुछ उपयुक्त इमोजी दें।"
    )
    response = model.generate_content(prompt)

    st.write("### वीडियो का विश्लेषण:")
    st.write(response.text)

