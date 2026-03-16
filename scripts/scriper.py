"""Скрипт для збору вакансій з Work.ua та збереження у CSV."""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import time
import os


def get_vacancies(pages_count=1):
    all_vacancies = []  # Список для зберігання всіх даних
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    # Повний алфавітний список міст
    cities_keywords = [
        "Бердянськ",
        "Біла Церква",
        "Білгород-Дністровський",
        "Бориспіль",
        "Боярка",
        "Бровари",
        "Буча",
        "Вараш",
        "Васильків",
        "Вінниця",
        "Вишгород",
        "Вишневе",
        "Горлівка",
        "Горішні Плавні",
        "Дніпро",
        "Дрогобич",
        "Дружківка",
        "Дубно",
        "Енергодар",
        "Житомир",
        "Жовті Води",
        "Запоріжжя",
        "Івано-Франківськ",
        "Ізмаїл",
        "Ізюм",
        "Ірпінь",
        "Калуш",
        "Кам'янець-Подільський",
        "Кам'янське",
        "Канів",
        "Київ",
        "Ковель",
        "Коломия",
        "Конотоп",
        "Коростень",
        "Краматорськ",
        "Кременчук",
        "Кривий Ріг",
        "Кропивницький",
        "Лубни",
        "Луцьк",
        "Львів",
        "Макіївка",
        "Маріуполь",
        "Мелітополь",
        "Миколаїв",
        "Миргород",
        "Мукачево",
        "Ніжин",
        "Нікополь",
        "Нова Каховка",
        "Нововолинськ",
        "Новоград-Волинський",
        "Обухів",
        "Одеса",
        "Олександрія",
        "Охтирка",
        "Павлоград",
        "Первомайськ",
        "Полтава",
        "Прилуки",
        "Рівне",
        "Самбір",
        "Світловодськ",
        "Сєвєродонецьк",
        "Слов'янськ",
        "Сміла",
        "Стрий",
        "Суми",
        "Тернопіль",
        "Ужгород",
        "Умань",
        "Фастів",
        "Харків",
        "Херсон",
        "Хмельницький",
        "Червоноград",
        "Черкаси",
        "Чернівці",
        "Чернігів",
        "Чорноморськ",
        "Шостка",
        "Южноукраїнськ",
        "Яремче",
        "Дистанційно",
    ]

    for page in range(1, pages_count + 1):
        url = f"https://www.work.ua/jobs/?ss=1&page={page}"
        print(f"\n--- 📄 ОБРОБКА СТОРІНКИ {page} ---")

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")

            vacancies = soup.find_all("div", class_="card-hover")
            if not vacancies:
                vacancies = soup.find_all("div", class_="job-link")

            print(f"Знайдено вакансій: {len(vacancies)}")

            for job in vacancies:
                # 1. Назва та Посилання
                title_el = job.find("h2")
                title = "Не вказано"
                link = "Посилання відсутнє"
                if title_el:
                    title = title_el.get_text(strip=True)
                    link_tag = title_el.find("a")
                    if link_tag and link_tag.has_attr("href"):
                        link = "https://www.work.ua" + link_tag["href"]

                # 2. Зарплата
                salary = "З/П не вказана"
                for tag in job.find_all(["b", "span"]):
                    txt = tag.get_text(strip=True)
                    if ("грн" in txt or "$" in txt) and any(
                        char.isdigit() for char in txt
                    ):
                        salary = txt.replace("\u202f", " ").replace("\u00a0", " ")
                        break

                # 3. Місто
                city = "Не вказано"
                info_spans = job.find_all("span")
                for span in info_spans:
                    text = span.get_text(strip=True)
                    if any(city_name in text for city_name in cities_keywords):
                        city = text
                        break

                # 4. Компанія
                company = "Не вказано"
                location_div = job.find("div", class_="mt-xs")
                if location_div:
                    company_span = location_div.find("span")
                    if company_span:
                        company = company_span.get_text(strip=True).replace(",", "")

                # 5. Дата
                time_el = job.find("time")
                if time_el and time_el.has_attr("datetime"):
                    post_date = time_el["datetime"]
                elif time_el:
                    post_date = time_el.get_text(strip=True)
                else:
                    post_date = "Дата не вказана"

                # Додаємо у список для Pandas
                all_vacancies.append(
                    {
                        "Назва": title,
                        "Зарплата": salary,
                        "Компанія": company,
                        "Місто": city,
                        "Дата": post_date,
                        "Посилання": link,
                    }
                )

            if page < pages_count:
                time.sleep(1)

        except requests.exceptions.RequestException as e:
            print(f"❌ Помилка на сторінці {page}: {e}")
            break

    # ЗБЕРЕЖЕННЯ У ФАЙЛ
    if all_vacancies:
        # Створюємо папку data, якщо вона не існує
        if not os.path.exists("data"):
            os.makedirs("data")

        df = pd.DataFrame(all_vacancies)
        # Зберігаємо файл
        filename = "data/vacancies_work_ua.csv"
        df.to_csv(filename, index=False, encoding="utf-8-sig")

        print(f"\n✅ Збір завершено!")
        print(f"📊 Всього зібрано: {len(all_vacancies)} вакансій.")
        print(f"📁 Файл збережено за шляхом: {filename}")
    else:
        print("\n📭 Даних для збереження немає.")


if __name__ == "__main__":
    try:
        count = int(input("Скільки сторінок Work.ua зібрати? "))
        get_vacancies(pages_count=count)
    except ValueError:
        print("Будь ласка, введіть число.")
