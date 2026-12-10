# סרטון ביקורות לווטרינרים, בלי סינון (vet-direct)

סרטון כללי לווטרינרים (23.11): כל לקוח מקבל בקשה לביקורת. אין כפתורי דירוג, אין "פחות טוב" ואין מייל לבעלים. בלי תמונות של חיות. התסריט, ההחלטות והבדיקה העצמית ב-`BRIEF.md`.

| קובץ | מה זה |
|---|---|
| `out/google-reviews-vet-direct-full.mp4` | האנימציה (46.8 שניות) |
| `out/final-vet-direct.mp4` | הסרטון המוכן: אנימציה וכרטיס סיום, במהירות 1.08 (50 שניות). עלה כסרטון משותף `vet-direct-v1`, ומ-10.12 `vet-direct-v2` (הכתובית "אנשים בוחרים וטרינר") |

קישור כללי (בדשבורד הווטרינרים): https://go.ezpath-ai.com/v/k4zc2wjb

## הפקה מחדש

```bash
cd google-reviews-vet-direct
npx hyperframes@0.8.140 check
npx hyperframes@0.8.140 render -q delivery -o out/google-reviews-vet-direct-full.mp4
./join.sh        # out/final-vet-direct.mp4, עם כרטיס הסיום של google-reviews-vet
```

כשהסרטון משתנה, מעלים בשם חדש (`vet-direct-v2`) ולא דורסים, ראו `video-links/README.md`.
