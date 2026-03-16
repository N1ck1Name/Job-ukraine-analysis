import pandas as pd
import re

# Завантажимо дані з CSV файлу
df = pd.read_csv("data/vacancies_work_ua.csv")
print(f"Початкова кількість рядків: {len(df)}")

# Видалення дублікатів
df = df.drop_duplicates(subset=["Посилання"])
print(f"Після видалення дублікатів: {len(df)}")


def clean_salary(salary_text):
    if pd.isna(salary_text) or "з/п не вказана" in salary_text.lower():
        return None, None, None

    salary_text = (
        salary_text.replace("xa0", " ")
        .replace(" ", "")
        .replace("грн", "")
        .replace("$", "")
    )

    numbers = re.findall(r"\d+", salary_text)

    if len(numbers) == 2:
        s_min = float(numbers[0])
        s_max = float(numbers[1])
        return s_min, s_max, (s_min + s_max) / 2
    elif len(numbers) == 1:
        s_val = float(numbers[0])
        return s_val, s_val, s_val
    return None, None, None


# Застосуємо функцію до стовпця "Зарплата"
df[["Salary_min", "Salary_max", "Salary_avg"]] = df["Зарплата"].apply(
    lambda x: pd.Series(clean_salary(x))
)

# Очищення міста від зайвих символів
df["Місто"] = df["Місто"].str.replace(",", "").str.strip()

# Збережемо очищені дані у новий CSV файл
df.to_csv("data/vacancies_work_ua_cleaned.csv", index=False, encoding="utf-8-sig")

print("\n--- Статистика очищення даних---")
print(f"Кількість рядків після очищення: {len(df)}")
print(f"Вакансій із вказаною зп: {df['Salary_avg'].notna().sum()}")
print(f"Середня зарплата: {df['Salary_avg'].mean():.2f} грн")
