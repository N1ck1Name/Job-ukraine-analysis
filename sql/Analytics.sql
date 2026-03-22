-- 1. Загальна статистика даних з наявними ЗП
SELECT 
	COUNT (Назва) AS total_vacancies,
	COUNT (Salary_avg) AS vacancies_with_salary
FROM vacancies_work_ua_cleaned vwuc 
WHERE vwuc.Salary_avg  IS NOT NULL AND vwuc.Зарплата != "З/П не вказана"


--2. Топ 10 міст за кількістю вакансій та їх середня ЗП
SELECT 
	Місто,
	COUNT (*) AS vacancies,
	ROUND(AVG(Salary_avg),0) AS Avg_salary
FROM vacancies_work_ua_cleaned
WHERE Місто != "Не вказано" AND Місто != "Дистанційно"
GROUP BY Місто
ORDER BY vacancies DESC
LIMIT 10

--3. Порівняння Дистанційної роботи та Офісної
SELECT 
	CASE 
		WHEN Місто LIKE "%Дистанційно%" THEN "Remote" ELSE "Office" END as format,
	COUNT(*) AS vacancies,
	ROUND(AVG(Salary_avg),0) AS avg_salary,
	MIN(Salary_min) AS min_salary,
	MAX(Salary_max) AS max_salary
FROM vacancies_work_ua_cleaned 
WHERE Salary_avg IS NOT NULL AND Зарплата != "З/П не вказана"
GROUP BY format

--4. Розподіляємо по сигментам
SELECT 
	CASE 
		WHEN Salary_avg < 20000 THEN "1. Початковий"
		WHEN Salary_avg BETWEEN 20000 AND 40000 THEN "2. Базовий"
		WHEN Salary_avg BETWEEN 40000 AND 60000 THEN "3. Середній"
		WHEN Salary_avg BETWEEN 60000 AND 80000 THEN "4. Високий"
		ELSE "5. Топ менеджмент"
	END AS salary_range,
	COUNT (*) AS vacancies_count
FROM vacancies_work_ua_cleaned vwuc 
WHERE Salary_avg IS NOT NULL
GROUP BY salary_range 
ORDER BY salary_range 

-- 5. ТОП-15 компаній-роботодавців
SELECT Компанія, COUNT(*) as total_jobs
FROM vacancies_work_ua_cleaned vwuc 
WHERE vwuc.Компанія != "Компанія прихована"
GROUP BY Компанія
ORDER BY total_jobs DESC
LIMIT 15;


--6.Найдорожчі вакансії на ринку
SELECT Назва, Компанія, Місто, Salary_Max, Посилання
FROM vacancies_work_ua_cleaned vwuc 
WHERE vwuc.Salary_max IS NOT NULL AND vwuc.Зарплата != "З/П не вказана"
ORDER BY Salary_Max DESC
LIMIT 20;







SELECT 
	Назва,
	COUNT (*) AS total_job
FROM vacancies_work_ua_cleaned vwuc 
WHERE vwuc.Зарплата != "З/П не вказана"
GROUP BY vwuc.Назва 
ORDER BY total_job


SELECT DISTINCT (Назва)
FROM vacancies_work_ua_cleaned vwuc 
ORDER BY Назва ASC








	