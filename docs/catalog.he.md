<div dir="rtl">

*[English](catalog.md) · עברית*

# הקטלוג

הקטלוג הוא קובצי ה-JSON עם הרשימות של הפריטים שמועמדים למחיקה. הוא קובע מה diskwatch מודד ובמה devrun רשאי לגעת. שני הכלים מחפשים רק את מה שכתוב בו, והדף מציג אותו כמו שהוא.

## קטלוג, סביבה, תחום, פריט

- **קטלוג** הוא כל הרשימות יחד: הציבורי, שמגיע עם הפרויקט, ושלך, שנמצא רק במחשב שלך.
- **סביבה** היא איפה הקבצים נמצאים. יש שלוש, וכל אחת בקובץ משלה: פרויקטים, כלים, מערכת.
- **תחום** הוא כלי או נושא, כמו pip או הסימולטורים. זה שם, לא תיקייה. הנתיב שלו רק אומר איפה הפריטים שלו, והוא עצמו לא נמדד.
- **פריט** הוא קובץ או תיקייה של התחום, בנתיב מסוים. רק לפריט יש גודל, ורק פריט אפשר למחוק. בכל תחום יש פריט אחד או יותר.

הכללים המחייבים, ועל מה בכלל מצהירים: **[העקרונות](principles.he.md)**. קובץ ששובר את הפורמט לא נקרא, והדף מציין איזה קובץ.

## הפורמט

יש פורמט אחד, בכל הקבצים:

<div dir="ltr">

```json
{
  "name": "npm",
  "path": "~/.npm",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "items": [
    {"name": {"en": "Packages", "he": "חבילות"}, "path": "_cacache", "tool": "npm", "if_deleted": "downloaded"},
    {"name": {"en": "Logs", "he": "יומנים"}, "path": "_logs", "tool": "npm", "if_deleted": "lost"}
  ]
},
{
  "name": "pip",
  "path": "~/Library/Caches",
  "description": "Downloaded packages",
  "items": [
    {"name": "Downloaded packages", "path": "pip", "tool": "pip", "if_deleted": "downloaded"}
  ]
},
{
  "name": "Next.js",
  "path": "{project}",
  "description": "Build output and cache",
  "items": [
    {"name": "Build output and cache", "path": ".next", "tool": "Next.js", "if_deleted": "rebuilt"}
  ]
}
```

</div>

בכל **תחום**:

| שדה | מה הוא אומר |
|---|---|
| <span dir="ltr">`name`</span> | השם |
| <span dir="ltr">`path`</span> | איפה הפריטים שלו: התיקייה שמעליהם. <span dir="ltr">`{project}`</span> הוא כל תיקייה בתוך פרויקט, בכל עומק |
| <span dir="ltr">`description`</span> | מה יש בו |
| <span dir="ltr">`items`</span> | הפריטים, לפחות אחד |

בכל **פריט**:

| שדה | מה הוא אומר |
|---|---|
| <span dir="ltr">`name`</span> | מה זה |
| <span dir="ltr">`path`</span> | השם המדויק של קובץ או תיקייה אחת, שמצטרף ל-<span dir="ltr">`path`</span> של התחום |
| <span dir="ltr">`tool`</span> | מי יצר אותו, בשם מדויק וזהה בכל הקבצים. <span dir="ltr">`unknown`</span> כשהנתיב לא אומר מי |
| <span dir="ltr">`if_deleted`</span> | מה קורה אם מוחקים: <span dir="ltr">`id`</span> מתוך <span dir="ltr">`0-if-deleted.json`</span>. מידע בלבד, אף כלי לא פועל לפיו |
| <span dir="ltr">`description`</span> | לא חובה, כשהשם לא מספיק |

הערכים של <span dir="ltr">`if_deleted`</span>:

| ערך | מה קורה |
|---|---|
| <span dir="ltr">`rebuilt`</span> | הכלי יוצר אותו שוב לבד |
| <span dir="ltr">`downloaded`</span> | חוזר מהאינטרנט |
| <span dir="ltr">`partly`</span> | חלק חוזר וחלק לא |
| <span dir="ltr">`lost`</span> | נמצא רק כאן |
| <span dir="ltr">`unknown`</span> | תלוי בפרויקט או באפליקציה, כדאי לבדוק קודם מה בפנים |

ובאופן כללי:

- טקסט נכתב כרגיל, או באנגלית ובעברית: <span dir="ltr">`{"en": "…", "he": "…"}`</span>.
- הנתיב של תחום הוא <span dir="ltr">`~`</span>, או מתחיל ב-<span dir="ltr">`~/`</span>, ב-<span dir="ltr">`/`</span> או ב-<span dir="ltr">`{project}`</span>. <span dir="ltr">`{uid}`</span> הוא מספר המשתמש שלך, ו-<span dir="ltr">`{user_cache}`</span> הוא תיקיית המטמונים ש-macOS נותן לכל משתמש. קישורים מדולגים.
- הסביבה נקבעת לפי הנתיב: <span dir="ltr">`{project}`</span> הוא פרויקטים, נתיב בתוך אחת מ-<span dir="ltr">`shared_folders`</span> שבקובץ <span dir="ltr">`3-system.json`</span> הוא מערכת, וכל השאר כלים. פריט בקובץ הלא נכון הוא שגיאה.
- טעות מוצגת בדף עם שם הקובץ, ושום דבר לא נמדד עד שהיא מתוקנת.

## הקבצים

| קובץ | מה יש בו |
|---|---|
| <span dir="ltr">[`0-if-deleted.json`](../catalog/0-if-deleted.json)</span> | מה יכול לקרות אחרי מחיקה |
| <span dir="ltr">[`0-not-measured.json`](../catalog/0-not-measured.json)</span> | מה לא נמדד, כפי שהדף מציג |
| <span dir="ltr">[`1-projects.json`](../catalog/1-projects.json)</span> | תיקיות בנייה בתוך פרויקטים, ואיפה מחפשים פרויקטים |
| <span dir="ltr">[`2-tools.json`](../catalog/2-tools.json)</span> | מה שכלים שומרים בתיקיות משלהם |
| <span dir="ltr">[`3-system.json`](../catalog/3-system.json)</span> | מה שנמצא בתיקיות המשותפות |
| <span dir="ltr">[`4-devrun.json`](../catalog/4-devrun.json)</span> | מה <span dir="ltr">`devrun clean`</span> רשאי להסיר, והמטמונים שהוא רק מדווח עליהם |
| <span dir="ltr">[`5-find.json`](../catalog/5-find.json)</span> | איפה <span dir="ltr">`diskwatch find`</span> מחפש, ומה הוא לא מציע לעולם |
| <span dir="ltr">`~/.config/devrun/my-catalog.json`</span> | שלך. ראה [דוגמה](../my-catalog.example.json) |

**זהירות עם <span dir="ltr">`4-devrun.json`</span>**: <span dir="ltr">`devrun clean`</span> מוחק את מה שהרצה יצרה בפריטים שתחת <span dir="ltr">`removable`</span>, ואת תיקיות הבנייה שהיא יצרה ו-git מתעלם מהן. הקובץ לא מצהיר על דבר: כל שורה היא ה-<span dir="ltr">`path`</span> של פריט מהקטלוג, ותחת <span dir="ltr">`removable`</span> אפשר גם <span dir="ltr">`keep`</span> (שמות בתוכו שלא מוסרים לעולם) או <span dir="ltr">`remove_with`</span> (הפקודה שמסירה אותו). פריט תחת <span dir="ltr">`removable`</span> חייב להיות בתוך <span dir="ltr">`~/Library`</span> או בתיקייה נסתרת.

## ציבורי ושלך

| | ציבורי | שלך |
|---|---|---|
| איפה | <span dir="ltr">`catalog/`</span>, בתוך הפרויקט | <span dir="ltr">`my-catalog.json`</span>, רק במחשב שלך |
| מה שייך לשם | כלי שיש גם לאחרים, וכותב לאותו נתיב בכל Mac | האפליקציות שלך, תוצרים של פרויקט אחד, תיקייה שקיימת רק כאן |
| שמות שמופיעים בו | רק של כלים, אף פעם לא של אדם או פרויקט | כל שם |
| איך הוא משתנה | <span dir="ltr">`git pull`</span>, או pull request שנעשה עם <span dir="ltr">`diskwatch add --public`</span> | ההגדרות בדף, או הפקודות שלמטה |

שלך **מתווסף** לציבורי, ולכן עדכונים של הציבורי ממשיכים להגיע. קובץ מוצהר במקום אחד בלבד: אם הציבורי כבר מצהיר עליו, או על משהו שבתוכו או מעליו, שום דבר לא נמדד עד שמוציאים את שלך ב-<span dir="ltr">`diskwatch drop`</span>. זה יכול לקרות גם אחרי עדכון שמוסיף את הכלי שלך לציבורי. תחום שלא קיים במחשב שלך לא מוצג, ולכן הקטלוג הציבורי יכול להכיל גם כלים שאין לך.

בקובץ <span dir="ltr">`my-catalog.json`</span> שתי רשימות: <span dir="ltr">`areas`</span>, בפורמט שלמעלה, ו-<span dir="ltr">`off`</span>, הנתיבים שלא נמדדים.

## איך נבנה קטלוג

1. **ההתקנה** נותנת את הקטלוג הציבורי. רוב הכלים כבר נמצאים בו.
2. **<span dir="ltr">`diskwatch find`</span>** מחפש פעם אחת תיקיות גדולות שאף קטלוג לא מצהיר עליהן: בתיקיות הנסתרות של תיקיית הבית, בנתונים של אפליקציות, בקבצים זמניים, ובמה ש-git מתעלם ממנו בפרויקטים. מריצים אותו אחרי ההתקנה, ואחרי שמתחילים להשתמש בכלי חדש.
3. **הבחירה שלך** מה להוסיף, אחרי שבדקת מה בפנים. הוא לא מוסיף דבר לבד, ומדלג על תוכנות וכניסות לחשבון שמוכרות לו.
4. כל תיקייה מסומנת. <span dir="ltr">`yours`</span>: יש בה שם שלך, או שהיא בפרויקט אחד בלבד. <span dir="ltr">`check`</span>: אולי כלי שיש גם לאחרים, וההחלטה שלך. שתיהן נכנסות לקטלוג שלך.
5. **<span dir="ltr">`diskwatch share`</span>** מדפיס פריט שלך מוכן לקטלוג הציבורי, כדי לשלוח אותו ב-pull request.

<div dir="ltr">

```bash
diskwatch find                    # offers, and asks what to add; --least 100 shows folders from 100 MB
diskwatch add ~/.my-tool/cache --area "My tool" --name Cache --tool "My tool" --if-deleted rebuilt
diskwatch add "{project}/renders" # a folder with this name, inside any project
diskwatch add ~/.my-tool/logs --area "My tool" --name Logs --tool "My tool" --if-deleted lost   # one more item in that area
diskwatch drop ~/.my-tool/cache   # take it out of your catalog
diskwatch off ~/.npm/_logs        # do not measure one item
diskwatch off "Claude Code"       # do not measure a whole area
diskwatch on "Claude Code"        # measure it again
diskwatch share ~/.my-tool/cache  # print it as it should be written in the public catalog
```

</div>

**לא מומלץ לערוך קובץ ביד.** כל הפקודות, וגם הדף, שומרים דרך פונקציה אחת שבודקת את כל הכללים בכל הקבצים יחד. קובץ שנערך בדרך אחרת לא מתקבל, ושום דבר לא נמדד, עד שמריצים:

<div dir="ltr">

```bash
diskwatch accept                  # check the edited files, and say exactly what is wrong in them
```

</div>

מה שהתקבל רשום ב-<span dir="ltr">`0-accepted.json`</span>, ובשלך ב-<span dir="ltr">`my-catalog.accepted.json`</span>. הכלי כותב את שניהם.

השינויים נספרים מהמדידה הבאה. אף אחת מהפקודות האלה לא מוחקת דבר מהדיסק.

</div>
