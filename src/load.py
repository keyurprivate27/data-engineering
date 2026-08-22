import pandas as pd
import psycopg2
import config

df = pd.read_csv("../output/employee_transformed.csv")

conn = psycopg2.connect(
    host=config.DB_HOST,
    database=config.DB_NAME,
    user=config.DB_USER,
    password=config.DB_PASSWORD,
    sslmode="require"
)

cur = conn.cursor()

for _, row in df.iterrows():
    cur.execute("""
        INSERT INTO employee
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT(empid)
        DO UPDATE SET
            name=EXCLUDED.name,
            department=EXCLUDED.department,
            salary=EXCLUDED.salary,
            annualsalary=EXCLUDED.annualsalary,
            grade=EXCLUDED.grade,
            bonus=EXCLUDED.bonus,
            totalpackage=EXCLUDED.totalpackage            
    """,
    (
        int(row.EmpId),
        row.Name,
        row.Department,
        float(row.Salary),
        float(row.AnnualSalary),
        row.Grade,
        float(row.Bonus),
        float(row.TotalPackage)
    ))

conn.commit()
cur.close()
conn.close()

print("Data Loaded Successfully")

