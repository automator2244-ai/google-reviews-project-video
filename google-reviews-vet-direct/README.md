# סרטון ביקורות לווטרינרים, בלי סינון (vet-direct)

סרטון כללי לווטרינרים (23.11): כל לקוח מקבל בקשה לביקורת. אין כפתורי דירוג, אין "פחות טוב" ואין מייל לבעלים. בלי תמונות של חיות. התסריט, ההחלטות והבדיקה העצמית ב-`BRIEF.md`.

| קובץ | מה זה |
|---|---|
| `out/google-reviews-vet-direct-full.mp4` | האנימציה (46.8 שניות) |
| `out/final-vet-direct.mp4` | הסרטון המוכן: אנימציה וכרטיס סיום, במהירות 1.08 (50 שניות). עלה כסרטון משותף `vet-direct-v1`, ומ-10.12 `vet-direct-v2` (הכתובית "אנשים בוחרים וטרינר") |

קישור כללי (בדשבורד הווטרינרים): https://go.ezpath-ai.com/v/k4zc2wjb

## עדכון 17.12.2026: בלי קפיצות

ההאצה פי 1.08 ב-`join.sh` זרקה כ-2 פריימים בשנייה, וזה נראה כמו גמגום. עכשיו האנימציה וכרטיס הסיום (`cards/outro.html`, נשמר ב-`out/outro.mp4`) מרונדרים ב-`--fps 250/9` (30 חלקי 1.08), וההאצה נוחתת בדיוק על 30 בלי לזרוק פריים, עם פריים מפתח כל 2 שניות. הטקסט לא השתנה. עלה כסרטון משותף `vet-direct-v3`, והנמענים של `vet-direct-v2` הועברו אליו (אותם קישורים).

## הפקה מחדש

```bash
cd google-reviews-vet-direct
npx hyperframes@0.8.140 check
npx hyperframes@0.8.140 render -q delivery --fps 250/9 -o out/google-reviews-vet-direct-full.mp4
npx hyperframes@0.8.140 render -c cards/outro.html -q delivery --fps 250/9 -o out/outro.mp4
./join.sh        # out/final-vet-direct.mp4
```

כשהסרטון משתנה, מעלים בשם חדש (`vet-direct-v2`) ולא דורסים, ראו `video-links/README.md`.
