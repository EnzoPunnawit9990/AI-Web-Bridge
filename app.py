import streamlit as st
from browser_service import BrowserService
from gemini_adapter import GeminiAdapter
from storage import init_db, add_task, update_task, get_tasks

st.set_page_config(page_title="AI Web Bridge MVP", layout="wide")
init_db()

st.title("AI Web Bridge — MVP")
st.caption("Chrome CDP • Web 1 • Gemini Browser Adapter")

if "tabs" not in st.session_state:
    st.session_state.tabs = []
if "question_text" not in st.session_state:
    st.session_state.question_text = ""
if "task_id" not in st.session_state:
    st.session_state.task_id = None
if "ai_response" not in st.session_state:
    st.session_state.ai_response = ""

with st.sidebar:
    st.header("Chrome Connection")
    cdp_url = st.text_input("CDP URL", "http://127.0.0.1:9222")
    if st.button("Refresh Chrome Tabs", use_container_width=True):
        try:
            st.session_state.tabs = BrowserService(cdp_url).list_tabs()
            st.success(f"พบ {len(st.session_state.tabs)} Tab")
        except Exception as e:
            st.error(str(e))

    tabs = st.session_state.tabs
    tab_labels = [f'{t["title"]} | {t["url"]}' for t in tabs]
    st.divider()
    st.subheader("Web 1")
    web1_choice = st.selectbox("เลือก Tab ของ Web 1", [""] + tab_labels, key="web1_tab")
    st.subheader("Gemini")
    gemini_choice = st.selectbox("เลือก Tab ของ Gemini", [""] + tab_labels, key="gemini_tab")

    def selected_url(label):
        if not label:
            return ""
        idx = tab_labels.index(label)
        return tabs[idx]["url"]

    web1_url = selected_url(web1_choice)
    gemini_url = selected_url(gemini_choice)

    st.divider()
    st.subheader("Web 1 Selectors")
    category_selector = st.text_input("Category selector", ".category")
    exercise_selector = st.text_input("Exercise selector", ".exercise")
    question_selector = st.text_input("Question selector", ".question")

    st.divider()
    st.subheader("Gemini Selectors")
    gemini_input = st.text_input("Input selector", 'rich-textarea [contenteditable="true"]')
    gemini_send = st.text_input("Send button selector", 'button[aria-label*="Send"]')
    gemini_response = st.text_input("Response selector", "model-response")

browser = BrowserService(cdp_url)
gemini = GeminiAdapter(browser)

left, right = st.columns(2)

with left:
    st.header("1. Web 1")
    st.write("เลือก Web 1 และกดอ่านข้อมูลจาก Selector ที่กำหนด")
    if st.button("Read Categories", disabled=not web1_url):
        try:
            st.session_state.categories = browser.extract(web1_url, category_selector)
        except Exception as e:
            st.error(str(e))
    categories = st.session_state.get("categories", [])
    if categories:
        st.write("Categories")
        st.write(categories)

    if st.button("Read Exercises", disabled=not web1_url):
        try:
            st.session_state.exercises = browser.extract(web1_url, exercise_selector)
        except Exception as e:
            st.error(str(e))
    exercises = st.session_state.get("exercises", [])
    if exercises:
        st.write("Exercises")
        st.write(exercises)

    if st.button("Read Questions", disabled=not web1_url):
        try:
            st.session_state.question_text = browser.get_question_text(web1_url, question_selector)
            st.session_state.task_id = add_task(web1_url, st.session_state.question_text)
            st.session_state.ai_response = ""
        except Exception as e:
            st.error(str(e))

    question = st.text_area("Extracted content", key="question_text", height=220)
    if question and st.button("Save as new task"):
        st.session_state.task_id = add_task(web1_url, question)
        st.success(f"บันทึก Task #{st.session_state.task_id} แล้ว")

with right:
    st.header("2. Gemini")
    prompt = st.text_area(
        "Prompt to Gemini",
        value=st.session_state.question_text,
        height=180,
        key="gemini_prompt"
    )
    if st.button("Send to Gemini", disabled=not (gemini_url and prompt.strip())):
        try:
            msg = gemini.send_prompt(gemini_url, gemini_input, gemini_send, prompt)
            st.success(msg)
            if st.session_state.task_id:
                update_task(st.session_state.task_id, "", "PROCESSING")
        except Exception as e:
            st.error(f"ส่งไม่สำเร็จ: {e}")

    if st.button("Read Gemini Response", disabled=not gemini_url):
        try:
            st.session_state.ai_response = gemini.get_response(gemini_url, gemini_response)
            if st.session_state.task_id:
                update_task(st.session_state.task_id, st.session_state.ai_response, "COMPLETED")
        except Exception as e:
            st.error(f"อ่านคำตอบไม่สำเร็จ: {e}")

    st.text_area("Gemini response — ตรวจสอบด้วยตนเอง", key="ai_response", height=260)

st.divider()
st.header("Task History")
st.dataframe(get_tasks(), use_container_width=True, hide_index=True)

st.info(
    "เวอร์ชันนี้เป็น MVP แบบกดทีละขั้น ยังไม่ส่งคำตอบกลับ Web 1 อัตโนมัติ "
    "และต้องปรับ Selector ให้ตรงกับเว็บไซต์จริง ใช้เฉพาะแบบฝึกหัดหรือ Workflow ที่อนุญาตให้ใช้ AI"
)
