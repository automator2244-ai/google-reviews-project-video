# ריל: "אל תקשיבו לי, תקשיבו לו" (אלכס הורמוזי)

בונים הכול בפקודה אחת: `./build.sh /path/to/1000585600.mp4`. התוצאה ב-`out/`. קובצי וידאו ואודיו לא נשמרים ב-git.

- `plan.json`: נקודות החיתוך, הכתוביות, הכרטיסים והזומים. כל הזמנים לפי הקול של המקור.
- `overlay.html`, `overlay.js`: שכבת הטקסט. `picture.py`: ייצוב, חיתוך, צבע וזום. `sound.py`: ניקוי קול, ווש ומוזיקה מקורית. `cover.js`: תמונת השער.
- מוזיקה אחרת: שמים `music.mp3` בתיקייה הזאת ומריצים שוב.

## מה שנמצא במקור
- תמלול (Whisper large-v3): בניה אומר "אל תקשיבו לי, תקשיבו לו". אלכס: "If you were to see a business that has a one five-star review or another business that has a thousand reviews and is doing is a 4.6, the point four that it's missing is from those one-off one-star scenarios, but you just want to go with volume because that at the end of the day is going to be the thing that people believe even more."
- אין פריימים בין 2.27 ל-3.35, לכן את "תקשיבו לו" שומעים מעל צילום רחב של אלכס במחשב.
- בקובץ שהתקבל הקול והתמונה מתחילים ביחד, והקול מאחר בכ-0.09 שניות אחרי השפתיים. `av_lag` ב-`plan.json` מתקן את זה.
