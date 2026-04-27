import streamlit as st
import pandas as pd
import os
from src.face_engine import identify_students, get_all_students
from src.report_gen import generate_attendance_report

st.set_page_config(page_title="SDU Gemini Attendance", layout="wide", page_icon=None)

st.title("AI Attendance System (Gemini Flash Edition)")
st.write("Проект по предмету AI & Prompt Engineering")

DB_PATH = "database/students"

# Проверяем наличие папки и создаем, если нет
if not os.path.exists(DB_PATH):
    os.makedirs(DB_PATH)

with st.sidebar:
    st.header("Мониторинг")
    all_names = get_all_students(DB_PATH)
    st.success(f"Студентов в базе: {len(all_names)}")
    if st.button("Обновить базу"):
        st.rerun()

uploaded_file = st.file_uploader("Загрузите фото для переклички", type=['jpg', 'jpeg', 'png'])

if uploaded_file:
    # Временный файл
    temp_name = "temp_capture.jpg"
    with open(temp_name, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.image(uploaded_file, caption="Входные данные", use_container_width=True)
    
    if st.button("🔍 Распознать и проанализировать"):
        with st.spinner("Gemini и DeepFace работают вместе..."):
            # Распознавание (Computer Vision)
            present = identify_students(temp_name, DB_PATH)
            absent = [name for name in all_names if name not in present]
            
            with col2:
                st.subheader("Статус")
                results = [{"Имя": n, "Статус": "✅" if n in present else "❌"} for n in all_names]
                st.dataframe(pd.DataFrame(results), use_container_width=True)
                
                st.subheader("AI Аналитика (Gemini Flash)")
                # Генерация отчета (Prompt Engineering)
                report = generate_attendance_report(present, absent)
                st.markdown(report)
    
    # Чистим за собой
    if os.path.exists(temp_name):
        os.remove(temp_name)