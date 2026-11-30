How can we establish clear criteria for approving loan applications 
in order to minimize credit losses without rejecting creditworthy customers?

https://www.kaggle.com/code/faressayah/lending-club-loan-defaulters-prediction

python --version
git --version

mkdir project-name - יצירת תיקייה
cd project-name - גישה לתיקייה
python -m venv name-venv - יצירת סביבה וירטואלית
venv\Scripts\Activate.ps1 - הפעלת הסביבה הוירטואלית
deactivate - כיבוי הסביבה הוירטואלית

pip install pandas numpy matplotlib 
seaborn scikit-learn duckdb 
jupyter ipykernel lightgbm shap - התקנת ספריות רלוונטיות
pip freeze > requirements.txt - שמירת של רשימת שמות הספריות בקובץ טקסט

- קובץ המורה לגיט להתעלם מהתיקייות הבאות בזמן ההעלאה לגיטהאב
.gitignore.txt 
venv/
data/

git init - אתחול מאגר גיט חדש בתיקייה הנוכחית והתחלת המעקב אחרי הקבצים בה
git add . - הכנת כל הקבצים שנוצרו או שונו בתיקייה לקראת שמירה
git commit -m "Initial project setup" - שמירת השינויים שסומנו כנקודת ציון בהיסטוריה המקומית עם הודעה מתארת
git branch -M main-name - שינוי שם הענף הראשי הנוכחי לשם הנבחר
git remote add origin https://github.com/YOUR_USERNAME/github-project-name.git - 
חיבור מאגר הגיט המקומי (מחשב) למאגר הגיט המרוחק (גיטאהב)
git push -u origin main -
 העלאת הענף הראשי בפעם הראשונה אל מאגר הגיט המרוחק
 ומקשר בינו לבין הענף המקומי לעדכונים עתידיים
git push - העלאת השינויים במאגר המקומי אל המאגר המרוחק
git pull - הורדת השינויים מהמאגר המרוחק ומיזוגם בענף המקומי

SELECT
FROM
read_csv_auto()
LIMIT
COUNT
ROUND
AVG
CASE
GROUP BY
ORDER BY
CREATE OR REPLACE TABLE

isna()
mean()
mul(100)
round(1)
sort_values(ascending=False)

term - תקופה
interest rate - ריבית
Installment - מנת תשלום מתוך סכום כולל שמחולק לתקופות
creditworthiness - אמינות אשראי
income - הכנסה
Issue - הנפקה
delinquencies - פיגורים בתשלומים
score - ציון
inquiries - פניות
derogatory - מבזה
records - רשומות
associated - קשור
revolving - מתגלגל\מתחדש
mortgage - משכנתה
bankruptcies - פשיטת רגל
defaulted - חדלות פירעון\אי עמידה בתשלומים