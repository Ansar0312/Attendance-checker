import os
import google.generativeai as genai
import PIL.Image
from dotenv import load_dotenv

load_dotenv()

def identify_students(group_image_path, db_path):
    """Распознает лица с помощью Google Gemini Vision (Чистый Prompt Engineering!)"""
    print("--- [Gemini Vision] Начинаю визуальный анализ... ---")
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("--- [ОШИБКА] Нет ключа GEMINI_API_KEY в файле .env ---")
        return []

    try:
        genai.configure(api_key=api_key)
        # Flash отлично справляется с картинками и работает очень быстро
        model = genai.GenerativeModel('gemini-flash-latest')

        # 1. Загружаем групповое фото (The Classroom)
        group_img = PIL.Image.open(group_image_path)
        
        # Собираем мощный промпт
        prompt_parts = [
            "ROLE: Ты — эксперт по биометрии и распознаванию лиц.\n",
            "TASK: Я дам тебе групповое фото людей, а затем — индивидуальные фотографии студентов с их именами. "
            "Тебе нужно внимательно сравнить лица и сказать, кто из перечисленных студентов присутствует на групповом фото.\n\n",
            "Вот групповое фото аудитории:",
            group_img,
            "\n\nА вот эталонные фотографии студентов для сравнения:\n"
        ]

        all_students = get_all_students(db_path)
        if not all_students:
            print("--- [ВНИМАНИЕ] База студентов пуста! ---")
            return []

        # 2. Загружаем эталонные фото студентов в промпт
        for filename in os.listdir(db_path):
            if filename.endswith(('.jpg', '.png', '.jpeg')):
                name = os.path.splitext(filename)[0].replace('_', ' ')
                student_img_path = os.path.join(db_path, filename)
                student_img = PIL.Image.open(student_img_path)
                
                prompt_parts.append(f"Имя студента: {name}")
                prompt_parts.append(student_img)

        prompt_parts.append(
            "\n\nОТВЕТ: Напиши ТОЛЬКО имена присутствующих студентов через запятую (ровно так, как они написаны выше). "
            "Если на групповом фото нет никого из этих людей, напиши слово 'Никого'."
        )

        # 3. Отправляем всё это в мозг Gemini
        response = model.generate_content(prompt_parts)
        result_text = response.text.strip()
        print(f"--- [Gemini Вернул ответ] {result_text} ---")
        
        if "Никого" in result_text or not result_text:
            return []
            
        # 4. Вытаскиваем совпадения
        present = []
        for name in all_students:
            # Если имя студента есть в ответе ИИ — ставим галочку
            if name.lower() in result_text.lower():
                present.append(name)
                
        return present
        
    except Exception as e:
        print(f"--- [ОШИБКА Gemini] {e} ---")
        return []

def get_all_students(db_path):
    """Получает список всех имен студентов из папок."""
    if not os.path.exists(db_path):
        return []
    return [f.split('.')[0].replace('_', ' ') for f in os.listdir(db_path) if f.endswith(('.jpg', '.png', '.jpeg'))]