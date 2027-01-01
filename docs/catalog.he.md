<div dir="rtl">

*[English](catalog.md) · עברית*

# הקטלוג

הקטלוג קובע מה diskwatch מודד ובמה devrun רשאי לגעת. שני הכלים מחפשים רק את מה שכתוב בו, והדף מציג אותו כמו שהוא.

## סביבה, תחום, פריט

- **סביבה** היא איפה הקבצים נמצאים. יש שלוש, וכל אחת בקובץ משלה: פרויקטים, כלים, מערכת.
- **תחום** הוא כלי או נושא, כמו pip או הסימולטורים. זה שם, לא תיקייה. הנתיב שלו רק אומר איפה הפריטים שלו, והוא עצמו לא נמדד.
- **פריט** הוא קובץ או תיקייה של התחום, בנתיב מסוים. רק לפריט יש גודל, ורק פריט אפשר למחוק. בכל תחום יש פריט אחד או יותר.

## הכללים

1. **פריט הוא דבר אחד.** מודדים אותו כולו, ומחיקה שלו מוחקת את כל מה שבתוכו.
2. **פריט נמצא בנתיב אחד מדויק.** אין תבניות, ואין "כל השאר" בתיקייה משותפת.
3. **אין פריט בתוך פריט.** חלקים של תיקייה שעומדים בפני עצמם הם פריטים נפרדים בתחום.
4. **נתיב נכתב בדרך אחת**: הנתיב של התחום, ואליו מצטרף השם של הפריט.
5. **תחום הוא כלי אחד או נושא אחד**, והשם שלו מופיע פעם אחת בקובץ.
6. **אותו פריט מתואר אותו דבר בכל מקום**: <span dir="ltr">`4-devrun.json`</span> חוזר על הסוג ועל <span dir="ltr">`if_deleted`</span> שבקטלוג.

קובץ ששובר את הפורמט לא נקרא, והדף מציין איזה קובץ. את השאר בודקות הבדיקות.

## על מה מצהירים

מצהירים על כל מה ששייך לפיתוח **ומועמד למחיקה**, גם כשהוא חלק מכלי: מטמונים, תוצרי בנייה, שיחות, גרסאות שהורדו, מודלים ומכונות וירטואליות.

לא מצהירים על מה שלא מועמד למחיקה: התוכנה עצמה, הגדרות, כניסות לחשבון, קוד מקור והיסטוריית git.

## הפורמט

יש פורמט אחד, בכל הקבצים:

<div dir="ltr">

```json
{
  "name": "npm",
  "path": "~/.npm",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "items": [
    {"name": {"en": "Packages", "he": "חבילות"}, "path": "_cacache", "kind": "js", "if_deleted": "downloaded"},
    {"name": {"en": "Logs", "he": "יומנים"}, "path": "_logs", "kind": "js", "if_deleted": "lost"}
  ]
},
{
  "name": "pip",
  "path": "~/Library/Caches",
  "description": "Downloaded packages",
  "items": [
    {"name": "Downloaded packages", "path": "pip", "kind": "python", "if_deleted": "downloaded"}
  ]
},
{
  "name": "Next.js",
  "path": "{project}",
  "description": "Build output and cache",
  "items": [
    {"name": "Build output and cache", "path": ".next", "kind": "js", "if_deleted": "rebuilt"}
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
| <span dir="ltr">`kind`</span> | אילו כלים משתמשים בו: <span dir="ltr">`id`</span> מתוך <span dir="ltr">`0-kinds.json`</span> |
| <span dir="ltr">`if_deleted`</span> | מה קורה אם מוחקים: <span dir="ltr">`id`</span> מתוך <span dir="ltr">`0-if-deleted.json`</span>. מידע בלבד, אף כלי לא פועל לפיו |
| <span dir="ltr">`description`</span> | לא חובה, כשהשם לא מספיק |
| <span dir="ltr">`item_names`</span> | לא חובה, מציג שמות קריאים למה שבתוכו: <span dir="ltr">`xcode-projects`</span>, <span dir="ltr">`simulators`</span>, <span dir="ltr">`simulator-systems`</span> או <span dir="ltr">`claude-projects`</span> |
| <span dir="ltr">`keep`</span>, <span dir="ltr">`remove_with`</span> | לא חובה, רק ב-<span dir="ltr">`4-devrun.json`</span>: שמות שלא מוסרים לעולם, והפקודה שמסירה אותו |

הערכים של <span dir="ltr">`if_deleted`</span>:

| ערך | מה קורה |
|---|---|
| <span dir="ltr">`rebuilt`</span> | הכלי יוצר אותו שוב לבד |
| <span dir="ltr">`downloaded`</span> | חוזר מהאינטרנט |
| <span dir="ltr">`reinstall`</span> | תוכנות יפסיקו לעבוד עד שיותקנו שוב |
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
| <span dir="ltr">[`0-kinds.json`](../catalog/0-kinds.json)</span> | הסוגים |
| <span dir="ltr">[`0-if-deleted.json`](../catalog/0-if-deleted.json)</span> | מה יכול לקרות אחרי מחיקה |
| <span dir="ltr">[`0-not-measured.json`](../catalog/0-not-measured.json)</span> | מה לא נמדד, כפי שהדף מציג |
| <span dir="ltr">[`1-projects.json`](../catalog/1-projects.json)</span> | תיקיות בנייה בתוך פרויקטים, ואיפה מחפשים פרויקטים |
| <span dir="ltr">[`2-tools.json`](../catalog/2-tools.json)</span> | מה שכלים שומרים בתיקיות משלהם |
| <span dir="ltr">[`3-system.json`](../catalog/3-system.json)</span> | מה שנמצא בתיקיות המשותפות |
| <span dir="ltr">[`4-devrun.json`](../catalog/4-devrun.json)</span> | מה <span dir="ltr">`devrun clean`</span> רשאי להסיר, והמטמונים שהוא רק מדווח עליהם |
| <span dir="ltr">[`5-find.json`](../catalog/5-find.json)</span> | איפה <span dir="ltr">`diskwatch find`</span> מחפש, ומה הוא לא מציע לעולם |
| <span dir="ltr">`~/.config/devrun/my-catalog.json`</span> | שלך. ראה [דוגמה](../my-catalog.example.json) |

**זהירות עם <span dir="ltr">`4-devrun.json`</span>**: <span dir="ltr">`devrun clean`</span> מוחק את מה שהרצה יצרה בתחומים שתחת <span dir="ltr">`removable`</span>, ואת תיקיות הבנייה שהיא יצרה ו-git מתעלם מהן. תחום תחת <span dir="ltr">`removable`</span> חייב להיות בתוך <span dir="ltr">`~/Library`</span> או בתיקייה נסתרת.

## ציבורי ושלך

| | ציבורי | שלך |
|---|---|---|
| איפה | <span dir="ltr">`catalog/`</span>, בתוך הפרויקט | <span dir="ltr">`my-catalog.json`</span>, רק במחשב שלך |
| מה שייך לשם | כלי שיש גם לאחרים, וכותב לאותו נתיב בכל Mac | האפליקציות שלך, תוצרים של פרויקט אחד, תיקייה שקיימת רק כאן |
| שמות שמופיעים בו | רק של כלים, אף פעם לא של אדם או פרויקט | כל שם |
| איך הוא משתנה | <span dir="ltr">`git pull`</span>, או pull request | הגדרות, הפקודות שלמטה, או עריכת הקובץ |

שלך **מתווסף** לציבורי, ולכן עדכונים של הציבורי ממשיכים להגיע. אם שניהם מצהירים על אותו נתיב, או שפריט שלך מכיל פריטים ציבוריים, שלך קובע. פריט שלך שנמצא בתוך פריט ציבורי כבר נמדד, ולא נספר שוב. תחום שלא קיים במחשב שלך לא מוצג, ולכן הקטלוג הציבורי יכול להכיל גם כלים שאין לך.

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
diskwatch add ~/.my-tool/cache --name "My tool" --kind general --if-deleted rebuilt
diskwatch add "{project}/renders" # a folder with this name, inside any project
diskwatch drop ~/.my-tool/cache   # take it out of your catalog
diskwatch off ~/.npm/_logs        # do not measure one item
diskwatch off "Claude Code"       # do not measure a whole area
diskwatch on "Claude Code"        # measure it again
diskwatch share ~/.my-tool/cache  # print it as it should be written in the public catalog
```

</div>

השינויים נספרים מהמדידה הבאה. אף אחת מהפקודות האלה לא מוחקת דבר מהדיסק.

</div>
