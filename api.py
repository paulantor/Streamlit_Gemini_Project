from google import genai
from google.genai import types
from dotenv import load_dotenv
import os, io
import string
from gtts import gTTS
load_dotenv()

api_key =os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)



def note_generate(uploaded_files):
    prompt = (
        "Summarize the uploaded note images in markdown note format within 100 words. "
        "Use clear section headings and concise bullet points."
    )

    # Streamlit UploadedFile must be converted to Gemini parts with mime_type.
    
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=[prompt]
    )
    return response.text

def audio_generate(text):
    cleaned_text = text.translate(str.maketrans('', '', string.punctuation))
    speech = gTTS(text=cleaned_text, lang='en', slow=False)
    audio_file=io.BytesIO()
    speech.write_to_fp(audio_file)
    return audio_file
    


def quiz_generate(image, difficulty):
    # Implementation for generating quiz based on image and difficulty
    prompt = (
        f"Create a {difficulty} level quiz from the uploaded notes. "
        "Return ONLY valid JSON with this exact structure: "
        '{"questions":[{"question":"...","options":["...","...","...","..."],"correct_answer":"..."}]}. '
        "Generate exactly 5 multiple-choice questions. Each question must have 4 options. "
        "The correct_answer value must exactly match one item from the options array. "
        "Do not include markdown, code fences, or extra text."
    )

    # Streamlit UploadedFile must be converted to Gemini parts with mime_type.
    
    response = client.models.generate_content(
        model="gemini-3-flash-preview",
        contents=[image, prompt]
    )
    return response.text

