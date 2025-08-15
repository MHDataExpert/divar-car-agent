import asyncio
import uuid
import logging
from agent import create_car_agent
import streamlit as st
from langchain_core.messages import SystemMessage, HumanMessage
from config import system_prompt

import os
from dotenv import load_dotenv

# بارگذاری متغیرهای محیطی
load_dotenv()

# بررسی API key
API_KEY = os.getenv("OPENROUTER_API_KEY")








st.set_page_config(page_title="کارشناس خودرو دیوار", layout="wide")
st.title("🤖 کارشناس هوشمند جستجوی خودرو در دیوار")
st.caption("این ربات به شما کمک می‌کند تا خودروی مورد نظر خود را در سایت دیوار پیدا کنید.")



# مقداردهی اولیه session_state
if "agent" not in st.session_state:
    st.session_state.agent, st.session_state.checkpointer = create_car_agent()
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.messages = [
        {"role": "assistant", "content": "سلام! چه ماشینی مد نظرتونه؟ شهر و بازه قیمتی رو هم بگید تا دقیق‌تر بگردم."}
    ]
    st.session_state.is_first_message = True


# نمایش تاریخچه پیام‌ها
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
# گرفتن ورودی جدید از کاربر
if prompt := st.chat_input("چه ماشینی مد نظرتونه؟ مثلا: پراید در شیراز بین 300 تا 500 میلیون"):
    # نمایش پیام کاربر در UI
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # آماده‌سازی پیام‌ها برای ارسال به agent
    if st.session_state.is_first_message:
        messages_for_agent = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=prompt)
        ]
        st.session_state.is_first_message = False
    else:
        messages_for_agent = [HumanMessage(content=prompt)]

    # نمایش پاسخ ربات به صورت استریم
    with st.chat_message("assistant"):
        # Placeholder برای نمایش پاسخ در حال تایپ
        response_placeholder = st.empty()
        full_response = ""
        
        # اجرای stream ایجنت
        result_stream = st.session_state.agent.stream(
            {"messages": messages_for_agent},
            config={"configurable": {"thread_id": st.session_state.thread_id}},
            stream_mode="values"
        )

        for chunk in result_stream:
            # آخرین پیام در هر قطعه، پیام هوش مصنوعی است
            message = chunk["messages"][-1]
            if message.content:
                full_response += message.content
                response_placeholder.markdown(full_response + "▌")  # افکت تایپ

        response_placeholder.markdown(full_response)

    # افزودن پاسخ کامل ربات به تاریخچه
    st.session_state.messages.append({"role": "assistant", "content": full_response})
