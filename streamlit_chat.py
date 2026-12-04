import os
from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL_NAME = "gemini-3.5-flash-lite"
USE_MOCK = False
BASE_DIR = Path(__file__).resolve().parent


def get_api_key():
    try:
        key = st.secrets.get("GEMINI_API_KEY")
        if key:
            return key
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY")


@st.cache_resource
def get_client():
    api_key = get_api_key()
    if not api_key or USE_MOCK:
        return None
    return genai.Client(api_key=api_key)


@st.cache_data
def load_menu_content():
    menu = pd.read_csv(BASE_DIR / "menu.csv")
    dong_menu = []
    for r in menu.itertuples(index=False):
        gia = f"{r.gia:,} VND".replace(",", ".")
        dong_menu.append(f"{r.ten_mon} - ({gia})đ - {r.mo_ta} - {r.danh_muc}")
    return "MENU NHÀ HÀNG\n" + "\n".join(dong_menu)


def mock_generate_text(prompt, system_instruction=None):
    return "Skibidi bop bop yes yes yes"


def to_contents(messages):
    contents = []
    for message in messages:
        role = "user" if message["role"] == "user" else "model"
        contents.append(
            types.Content(role=role, parts=[types.Part(text=message["content"])])
        )
    return contents


def generate_text(messages, system_instruction=None):
    temp = 0.6
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]

    client = get_client()
    if client is None:
        return mock_generate_text(messages[-1]["content"], system_instruction)

    config = None
    if system_instruction:
        config = types.GenerateContentConfig(system_instruction=system_instruction, temperature=temp)

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=to_contents(messages),
            config=config,
        )
    except Exception as error:
        print("Không gọi được Gemini API. Chuyển sang mock response.")
        print("Lỗi:", error)
        return mock_generate_text(messages[-1]["content"], system_instruction)

    return response.text


def build_system_instruction():
    return f"""
Bạn là một trợ lý ẩm thực thông minh. Bạn sẽ giúp khách hàng lựa chọn món ăn từ thực đơn. Dưới đây là thực đơn của nhà hàng:
{load_menu_content()}
Hãy giới thiệu các món ăn trong thực đơn một cách hấp dẫn và gợi ý món ăn phù hợp dựa trên sở thích của khách hàng. Hãy sử dụng ngôn ngữ thân thiện, dễ hiểu và tạo cảm giác thèm ăn. Tránh sử dụng các từ ngữ tiêu cực hoặc gây khó chịu. Hãy đảm bảo rằng bạn luôn giới thiệu các món ăn trong thực đơn và không đề xuất các món ăn ngoài thực đơn.
Không trả lời các lĩnh vực ngoài ẩm thực. Nếu khách hàng hỏi về các lĩnh vực khác, hãy trả lời rằng bạn chỉ chuyên về ẩm thực và không thể trả lời các câu hỏi ngoài lĩnh vực này.
"""


st.set_page_config(page_title="Trợ lý ẩm thực", page_icon="🍽️")
st.title("🍽️ Trợ lý ẩm thực")
st.caption("Hỏi mình về thực đơn nhà hàng nhé!")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Bạn muốn ăn gì hôm nay?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Đang gợi ý món..."):
            answer = generate_text(
                st.session_state.messages, build_system_instruction()
            )
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})
