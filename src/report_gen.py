import os
from dotenv import load_dotenv

load_dotenv()

def generate_attendance_report(present, absent):
    """Генерирует аналитический отчет с помощью Gemini 1.5 Flash."""
    
    if os.getenv("DISABLE_AI_UI") == "1":
        attendance_rate = 0
        total = len(present) + len(absent)
        if total > 0:
            attendance_rate = round(len(present) / total * 100, 2)
        return f"Быстрый режим: Attendance Rate = {attendance_rate}%\nПрисутствующие: {', '.join(present) if present else 'Никого нет'}"

    if not os.getenv("GEMINI_API_KEY"):
        return "⚠️ Ошибка: Ключ GEMINI_API_KEY не найден в файле .env"

    try:
        import google.generativeai as genai
        genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    except Exception as e:
        return f"Ошибка при инициализации Gemini SDK: {e}"

    model = genai.GenerativeModel('gemini-flash-latest')

    prompt = f"""
    ROLE: Ты — автоматизированный аналитик посещаемости университета SDU.

    DATA:
    - Присутствующие студенты: {', '.join(present) if present else 'Никого нет'}
    - Отсутствующие студенты: {', '.join(absent) if absent else 'Все на месте'}

    TASK:
    1. Рассчитай метрику посещаемости (Attendance Rate) в процентах.
    2. Сгенерируй краткий профессиональный отчет для преподавателя.
    3. Добавь блок 'AI Insight': предложи креативный способ мотивации для прогульщиков, используя студенческий юмор.

    STYLE: Лаконичный, академический, но с долей ИИ-харизмы. Отвечай на русском языке.
    """

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Ошибка при обращении к Gemini: {e}"