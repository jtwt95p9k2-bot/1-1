
import streamlit as st
from google import genai
from google.genai import types

# 페이지 설정
st.set_page_config(
    page_title="연애상담 챗봇",
    page_icon="⚽",
    layout="centered"
)

st.title("⚽ 연애상담 챗봇")
st.caption("Gemini 2.5 Flash Lite 기반")

# API 키 확인
try:
    api_key = st.secrets["GEMINI_API_KEY"]
except Exception:
    st.error("Secrets에 GEMINI_API_KEY가 설정되지 않았습니다.")
    st.stop()

# Gemini 클라이언트 생성
try:
    client = genai.Client(api_key=api_key)
except Exception as e:
    st.error(f"Gemini 클라이언트 생성 실패: {e}")
    st.stop()

# 채팅 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "안녕하세요! ⚽\n\n"
                "연애 고민을 편하게 이야기해 주세요.\n"
                "상황을 분석하고 현실적인 조언을 드릴게요."
            )
        }
    ]

# 기존 대화 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력
user_input = st.chat_input("연애 고민을 입력하세요")

if user_input:

    # 사용자 메시지 저장
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_input
        }
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):

        try:
            with st.spinner("생각 중..."):

                # Gemini 대화 기록 변환
                history = []

                for msg in st.session_state.messages:
                    if msg["role"] == "assistant":
                        history.append(
                            {
                                "role": "model",
                                "parts": [{"text": msg["content"]}]
                            }
                        )
                    elif msg["role"] == "user":
                        history.append(
                            {
                                "role": "user",
                                "parts": [{"text": msg["content"]}]
                            }
                        )

                response = client.models.generate_content(
                    model="gemini-2.5-flash-lite",
                    contents=history,
                    config=types.GenerateContentConfig(
                        system_instruction="""
당신은 연애상담 전문 상담가입니다.

규칙:
- 공감적이고 친절하게 답변한다.
- 현실적인 조언을 제공한다.
- 상대방을 조종하거나 괴롭히는 행동은 권장하지 않는다.
- 사용자의 감정을 존중한다.
- 필요할 때 축구 비유를 활용해 쉽게 설명한다.
- 답변은 한국어로 한다.
"""
                    )
                )

                answer = response.text

                st.markdown(answer)

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": answer
                    }
                )

        except Exception as e:
            error_msg = (
                "오류가 발생했습니다.\n\n"
                f"오류 내용: {str(e)}"
            )

            st.error(error_msg)

            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": "죄송합니다. 일시적인 오류가 발생했습니다."
                }
            )

# 사이드바
with st.sidebar:
    st.header("설정")

    if st.button("대화 초기화"):
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "안녕하세요! ⚽\n\n"
                    "연애 고민을 편하게 이야기해 주세요."
                )
            }
        ]
        st.rerun()
