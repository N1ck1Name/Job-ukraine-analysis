import pandas as pd
import re

# 1. Завантаження
df = pd.read_csv("data/vacancies_work_ua.csv")

# 2. Дублікати
df = df.drop_duplicates(subset=["Посилання"])


# --- БЛОК ОЧИЩЕННЯ ЗАРПЛАТИ
def clean_salary(salary_text):
    if pd.isna(salary_text) or "з/п не вказана" in salary_text.lower():
        return None, None, None
    salary_text = (
        str(salary_text)
        .replace("\xa0", "")
        .replace(" ", "")
        .replace("грн", "")
        .replace("$", "")
    )
    numbers = re.findall(r"\d+", salary_text)
    if len(numbers) == 2:
        s_min, s_max = float(numbers[0]), float(numbers[1])
        return s_min, s_max, (s_min + s_max) / 2
    elif len(numbers) == 1:
        s_val = float(numbers[0])
        return s_val, s_val, s_val
    return None, None, None


df[["Salary_min", "Salary_max", "Salary_avg"]] = df["Зарплата"].apply(
    lambda x: pd.Series(clean_salary(x))
)

# --- НОВИЙ БЛОК ОЧИЩЕННЯ МІСТА ---

# Видаляємо рядки, де місто "Не вказано" або порожнє
df = df[df["Місто"].notna()]
df = df[df["Місто"] != "Не вказано"]


def refine_city(city_text):
    # 1. Беремо лише частину до " шукаємо в" або до коми/пробілу
    # Це прибере "Яремче шукаємо в Івано-Франківську" -> "Яремче"
    city = re.split(r" шукаємо| в |,| ", str(city_text))[0]

    # 2. Базова чистка символів
    city = city.strip().capitalize()

    # 3. Валідація: якщо назва занадто довга або містить цифри - це скоріш за все сміття
    if len(city) < 2 or any(char.isdigit() for char in city):
        return None
    return city


df["Місто"] = df["Місто"].apply(refine_city)

# Видаляємо рядки, які після чистки стали порожніми (сміття)
df = df.dropna(subset=["Місто"])

# 3. Збереження
df.to_csv("data/vacancies_work_ua_cleaned.csv", index=False, encoding="utf-8-sig")

print(f"Очищення завершено. Залишилось рядків: {len(df)}")
