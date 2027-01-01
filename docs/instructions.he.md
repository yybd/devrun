<div dir="rtl">

*[English](instructions.md) · עברית*

# ההוראות והקטלוג

- **ספר ההוראות** קובע איזה פריטים יכולים להיכנס לקטלוג, עם כל השדות שלהם. לקריאת כולן: **[ספר ההוראות](rulebook.he.md)**. איפה אומתה כל הוראה ציבורית: **[המקורות](sources.he.md)**.
- **הקטלוג** הוא מה שמתוכן נמצא במחשב הזה. סקריפט יוצר אותו, ואף אחד לא כותב אותו.

הכללים המחייבים, ועל מה בכלל מצהירים: **[העקרונות](principles.he.md)**.

## סביבה, תחום, פריט

- **סביבה** היא איפה הקבצים נמצאים. יש שלוש: פרויקטים, כלים, מערכת. היא נקבעת לפי הנתיב.
- **תחום** הוא כלי או נושא, כמו pip או הסימולטורים. זה שם שמקבץ פריטים, לא תיקייה.
- **פריט** הוא קובץ או תיקייה בנתיב אחד מדויק. רק לפריט יש גודל, ורק פריט אפשר למחוק.

## הפורמט

הוראה היא פריט אחד. יש פורמט אחד, וכל ששת השדות חובה:

<div dir="ltr">

```json
{
  "path": "~/.ollama/models",
  "area": "Ollama",
  "name": "Models",
  "tool": "Ollama",
  "if_deleted": "downloaded",
  "why": "Each model can be downloaded again"
}
```

</div>

| שדה | מה הוא אומר |
|---|---|
| <span dir="ltr">`path`</span> | נתיב אחד מדויק. הוא גם המזהה של ההוראה |
| <span dir="ltr">`area`</span> | הכלי או הנושא שהיא שייכת אליו: שם מתוך [רשימת התחומים](#שתי-הרשימות-הסגורות-תחומים-וכלים) |
| <span dir="ltr">`name`</span> | מה זה |
| <span dir="ltr">`tool`</span> | מי יצר אותו: שם מתוך [רשימת הכלים](#שתי-הרשימות-הסגורות-תחומים-וכלים), באנגלית. כשהנתיב לא אומר מי: רק מה שוודאי, או <span dir="ltr">`unknown`</span> |
| <span dir="ltr">`if_deleted`</span> | מה קורה אם מוחקים: <span dir="ltr">`id`</span> מתוך <span dir="ltr">`0-if-deleted.json`</span>. מידע בלבד, אף כלי לא פועל לפיו |
| <span dir="ltr">`why`</span> | למה הוא נכנס: למה אפשר למחוק אותו, או למה הוא גדל |

הערכים של <span dir="ltr">`if_deleted`</span>:

| ערך | מה קורה |
|---|---|
| <span dir="ltr">`rebuilt`</span> | הכלי יוצר אותו שוב לבד |
| <span dir="ltr">`downloaded`</span> | חוזר מהאינטרנט |
| <span dir="ltr">`partly`</span> | חלק חוזר וחלק לא |
| <span dir="ltr">`lost`</span> | נמצא רק כאן |
| <span dir="ltr">`unknown`</span> | תלוי בפרויקט או באפליקציה, כדאי לבדוק קודם מה בפנים |

ובאופן כללי:

- כל שדה הוא טקסט אחד. הקבצים הציבוריים כתובים באנגלית, ראה [השפות](#השפות). אצלך, <span dir="ltr">`area`</span>, <span dir="ltr">`name`</span> ו-<span dir="ltr">`why`</span> יכולים להיות בכל שפה.
- נתיב מתחיל ב-<span dir="ltr">`~/`</span>, ב-<span dir="ltr">`/`</span> או ב-<span dir="ltr">`{project}/`</span>, בלי <span dir="ltr">`*`</span>. <span dir="ltr">`{project}`</span> הוא כל אחת מ[תיקיות הפרויקטים](#תיקיות-הפרויקטים) שבהגדרות, וכל תיקייה בתוכה. <span dir="ltr">`{uid}`</span> הוא מספר המשתמש שלך, ו-<span dir="ltr">`{user_cache}`</span> הוא תיקיית המטמונים ש-macOS נותן לכל משתמש. אין משתנים אחרים, ואין תנאים. קישורים מדולגים.
- <span dir="ltr">`{project}`</span> הוא פרויקטים, נתיב בתוך אחת מ-<span dir="ltr">`shared_folders`</span> שבקובץ <span dir="ltr">`0-environments.json`</span> הוא מערכת, וכל השאר כלים.
- טעות מוצגת בדף עם שם הקובץ, ושום דבר לא נמדד עד שהיא מתוקנת.

## שתי הרשימות הסגורות: תחומים וכלים

בהוראה אפשר לכתוב רק תחום וכלי שנמצאים ברשימות. כל רשימה היא קובץ משלה, וב-<span dir="ltr">`values`</span> שלה יש שמות. בהוראה כותבים את השם כמו שהוא ברשימה. הכלים כתובים באנגלית, גם אצלך; התחומים שלך יכולים להיות בכל שפה.

| | ציבורי | שלך |
|---|---|---|
| תחומים | [<span dir="ltr">`0-areas.json`</span>](../instructions/0-areas.json) | <span dir="ltr">`~/.config/devrun/my-areas.json`</span> |
| כלים | [<span dir="ltr">`0-tools.json`</span>](../instructions/0-tools.json) | <span dir="ltr">`~/.config/devrun/my-tools.json`</span> |

<div dir="ltr">

```bash
diskwatch areas                                # the whole list, and how many instructions use each name
diskwatch areas --add Videos                   # put a name in your list
diskwatch areas --drop Videos                  # take it out; refused while an instruction uses it
diskwatch tools --add "My tool"                # the same, for the tools
```

</div>

עם <span dir="ltr">`--public`</span> הפקודות משנות את הרשימה הציבורית. בהוראה ציבורית אפשר לכתוב רק שם מהרשימות הציבוריות, ובהוראות שלך אפשר להשתמש בשתיהן. אותן רשימות נמצאות גם בלשונית "ספר ההוראות" שבדף.

## השפות

האנגלית היא המקור. היא נמצאת ב-<span dir="ltr">`1-instructions.json`</span> ובשתי הרשימות, אותה מאמתים, ורק היא קובעת מה נכנס לקטלוג. הגרסה העברית היא [<span dir="ltr">`1-instructions.he.json`</span>](../instructions/1-instructions.he.json), ויש בה רק טקסטים: התחומים, וה-<span dir="ltr">`name`</span> וה-<span dir="ltr">`why`</span> של כל הוראה. הכפתור בדף בוחר את השפה.

לכל תרגום נשמר ב-<span dir="ltr">`of`</span> סימן של הטקסט האנגלי שממנו תורגם. כשהאנגלית משתנה, הדף מציג את האנגלית עד שמתרגמים שוב. מה שיורד מהמקור יורד גם מהתרגום.

<div dir="ltr">

```bash
diskwatch translate                                          # what does not follow the English
diskwatch translate ~/.ollama/models --name מודלים --why "כל מודל אפשר להוריד שוב"
diskwatch translate Simulators --name סימולטורים              # an area
```

</div>

את הכלים לא מתרגמים. גם את ההוראות שלך לא מתרגמים: הן מוצגות כמו שכתבת.

## תיקיות הפרויקטים

רשימת הפרויקטים נמצאת בהגדרות, ובקובץ <span dir="ltr">`~/.config/devrun/config.json`</span>. כל שורה היא פרויקט אחד, בנתיב מדויק, והיא מה ש-<span dir="ltr">`{project}`</span> מייצג. רק הפרויקטים האלה נמדדים.

<div dir="ltr">

```bash
diskwatch projects ~/work          # look for projects in a folder, and choose which to add
```

</div>

אותה סריקה נמצאת גם בדף, בהגדרות. היא עוצרת בתיקייה החיצונית ביותר שיש בה <span dir="ltr">`.git`</span>. בלי git, היא מציעה תיקייה שיש ישירות בתוכה תיקיית בנייה, אם אין בתוכה פרויקט אחר. היא רק מציעה: אתה מאשר או משנה את הרשימה, ורק אז היא נשמרת. בלי לציין תיקייה, היא מחפשת במקומות הרגילים, כמו <span dir="ltr">`~/Developer`</span> ו-<span dir="ltr">`~/code`</span>.

- **פרויקט חדש** לא נמדד עד שהוא ברשימה. סורקים שוב, או מוסיפים ביד.
- **פרויקט שעבר מקום**: משנים את הנתיב שלו ברשימה. הקטלוג נוצר מחדש, וההוראות נשארות כמו שהן. עד אז הוא מוצג כתיקייה שלא נמצאה.

## איך הקטלוג נוצר

בכל מדידה, ובכל שינוי בהוראות, הסקריפט:

1. עובר על ההוראות, הציבוריות ושלך;
2. בודק אם הנתיב קיים במחשב הזה, ומדלג על מה שלא קיים או שכיבית;
3. מעתיק את השדות של השאר, כמו שהם, לקובץ <span dir="ltr">`~/DevRuns/catalog.json`</span>, לפי סביבה ותחום.

מה שאין לו הוראה לא נמצא בקטלוג, ולא מוצג בדף. פריט שנמחק מהמחשב יוצא מהקטלוג בפעם הבאה שהוא נוצר. ההוראה שלו נשארת, ולכן אם הפריט ייווצר שוב, הוא יחזור.

## הוספה והורדה

<div dir="ltr">

```bash
diskwatch areas --add "My tool"; diskwatch areas --add Videos; diskwatch tools --add "My tool"    # new names first
diskwatch add ~/.my-tool/cache --area "My tool" --name Cache --tool "My tool" --if-deleted rebuilt --why "The tool fills it again"
diskwatch add "{project}/renders" --area Videos --name Renders --tool unknown --if-deleted rebuilt --why "Rendered again from the project"
diskwatch drop ~/.my-tool/cache   # take an instruction out
diskwatch off ~/.npm/_logs        # leave one item out of the catalog
diskwatch off "Claude Code"       # leave out a whole area
diskwatch on "Claude Code"        # put it back
```

</div>

שם בתוך <span dir="ltr">`{project}`</span> תופס כל תיקייה בשם הזה, בכל הפרויקטים. כדאי לבחור שם שרק בניות משתמשות בו.

<span dir="ltr">`add`</span> דוחה הוראה שחסר בה שדה ואומר איזה, שם שלא נמצא ברשימות, נתיב שכבר יש לו הוראה, נתיב שנמצא בתוך אחר, ומה שרשום תחת <span dir="ltr">`never`</span>. דבר לא מתמלא לבד. בלשונית **ספר ההוראות** שבדף יש אותם שישה שדות, להוראות שלך, ואותן בדיקות. <span dir="ltr">`add`</span> ו-<span dir="ltr">`drop`</span> פועלים על ההוראות שלך, ועם <span dir="ltr">`--public`</span> על הציבוריות. אף אחת מהפקודות האלה לא מוחקת דבר מהדיסק.

**לא מומלץ לערוך קובץ ביד.** כל הפקודות, וגם הדף, שומרים דרך פונקציה אחת שבודקת את כל הכללים בכל הקבצים יחד. קובץ שנערך בדרך אחרת לא מתקבל, ושום דבר לא נמדד, עד שמריצים:

<div dir="ltr">

```bash
diskwatch accept                  # check the edited files, and say exactly what is wrong in them
```

</div>

מה שהתקבל רשום ב-<span dir="ltr">`0-accepted.json`</span>, ובשלך ב-<span dir="ltr">`my-instructions.accepted.json`</span>. הכלי כותב את שניהם.

## <span dir="ltr">`diskwatch find`</span>: כלי עזר לכתיבת הוראות

הקטלוג מראה רק מה שיש לו הוראה, ולכן הוא לא יכול לגלות מה חסר בהוראות. <span dir="ltr">`find`</span> יכול: מריצים אותו אחרי ההתקנה, אחרי שמתחילים להשתמש בכלי חדש, או כשהשטח הפנוי יורד והדף לא מסביר למה. אין לו חלק ביצירת הקטלוג, ומה שהוא מוצא לא מוצג בדף.

<div dir="ltr">

```bash
diskwatch find                    # shows them, and asks whether to write an instruction; --least 100 shows folders from 100 MB
diskwatch share ~/.my-tool/cache  # print an instruction of yours, for the public ones
```

</div>

הוא מציג תיקייה כשכל אלה מתקיימים:

1. היא באחד המקומות שתחת <span dir="ltr">`look_in`</span> בקובץ <span dir="ltr">`3-find.json`</span>: תיקיות נסתרות בתיקיית הבית, מטמונים, יומנים ונתונים של אפליקציות, וקבצים זמניים. בתוך פרויקטים: תיקייה ש-git מתעלם ממנה.
2. אין לה הוראה. אם רק למשהו שבתוכה יש הוראה, מוצגות התיקיות האחרות שבה.
3. היא לא תחת <span dir="ltr">`never`</span>, ולא תחת <span dir="ltr">`leave_out`</span> בקובץ <span dir="ltr">`3-find.json`</span>.
4. היא שוקלת 300MB ומעלה, אלא אם <span dir="ltr">`--least`</span> אומר אחרת. תיקיות באותו שם בכמה פרויקטים נספרות יחד.

| סימון | מתי |
|---|---|
| <span dir="ltr">`yours`</span> | יש בנתיב שם המשתמש שלך או שם של פרויקט שלך, או שהיא בפרויקט אחד בלבד |
| <span dir="ltr">`check`</span> | כל השאר. אולי כלי שיש גם לאחרים |
| <span dir="ltr">`holds a git repo`</span> | יש בתוכה ריפו, ולכן צריך זהירות מיוחדת |

הוא לא יכול לדעת אם תיקייה שייכת לפיתוח או אם מותר למחוק אותה, ולכן הוא מציג גם נתונים של אפליקציות אחרות. בודקים מה בפנים, ואז מחליטים. הוא לא רואה קובץ בודד גדול, או כלי ששומר את הקבצים שלו במקום אחר.

## ציבורי ושלך

| | ציבורי | שלך |
|---|---|---|
| איפה | <span dir="ltr">`instructions/1-instructions.json`</span>, בתוך הפרויקט | <span dir="ltr">`~/.config/devrun/my-instructions.json`</span>, רק במחשב שלך |
| מה שייך לשם | כלי שיש גם לאחרים, וכותב לאותו נתיב בכל Mac, עם [מקור](sources.he.md) שאומר את זה | האפליקציות שלך, תוצרים של פרויקט אחד, תיקייה שקיימת רק כאן |
| שמות שמופיעים בו | רק של כלים, אף פעם לא של אדם או פרויקט | כל שם |
| איך הוא משתנה | <span dir="ltr">`git pull`</span>, או pull request שנעשה עם <span dir="ltr">`--public`</span> | הלשונית "ספר ההוראות" בדף, או הפקודות שלמעלה |

שלך **מתווספות** לציבוריות, ולכן עדכונים ממשיכים להגיע. אם עדכון מוסיף הוראה לנתיב שכבר יש אצלך, שום דבר לא נמדד עד שמוציאים את שלך ב-<span dir="ltr">`diskwatch drop`</span>. בקובץ <span dir="ltr">`my-instructions.json`</span> שתי רשימות: <span dir="ltr">`instructions`</span>, בפורמט שלמעלה, ו-<span dir="ltr">`off`</span>, הנתיבים שלא נכנסים לקטלוג. ראה [דוגמה](../my-instructions.example.json). השמות שבה הם מתוך <span dir="ltr">`my-areas.json`</span> ו-<span dir="ltr">`my-tools.json`</span>.

## הקבצים

| קובץ | מה יש בו |
|---|---|
| <span dir="ltr">[`0-environments.json`](../instructions/0-environments.json)</span> | שלוש הסביבות, ואיפה מחפשים פרויקטים |
| [<span dir="ltr">`0-areas.json`</span>](../instructions/0-areas.json), [<span dir="ltr">`0-tools.json`</span>](../instructions/0-tools.json) | הרשימות הסגורות של התחומים והכלים |
| <span dir="ltr">[`0-if-deleted.json`](../instructions/0-if-deleted.json)</span> | מה יכול לקרות אחרי מחיקה |
| <span dir="ltr">[`0-not-measured.json`](../instructions/0-not-measured.json)</span> | מה לא נמדד, כפי שהדף מציג |
| <span dir="ltr">[`1-instructions.json`](../instructions/1-instructions.json)</span> | ההוראות הציבוריות, ותחת <span dir="ltr">`never`</span> מה שהוראה לא יכולה לציין |
| [<span dir="ltr">`1-instructions.he.json`</span>](../instructions/1-instructions.he.json) | הגרסה העברית שלהן: רק טקסטים, צמודים לאנגלית |
| <span dir="ltr">[`2-devrun.json`](../instructions/2-devrun.json)</span> | מה <span dir="ltr">`devrun clean`</span> רשאי להסיר, והמטמונים שהוא רק מדווח עליהם |
| <span dir="ltr">[`3-find.json`](../instructions/3-find.json)</span> | איפה <span dir="ltr">`diskwatch find`</span> מחפש |
| <span dir="ltr">[`4-disk.json`](../instructions/4-disk.json)</span> | התיקיות שהמדידה לא נכנסת אליהן כשהיא בודקת מי חולק מקום בדיסק |

**זהירות עם <span dir="ltr">`2-devrun.json`</span>**: <span dir="ltr">`devrun clean`</span> מוחק את מה שהרצה יצרה בפריטים שתחת <span dir="ltr">`removable`</span>, ואת תיקיות הבנייה שהיא יצרה ו-git מתעלם מהן. הקובץ לא מצהיר על דבר: כל שורה היא ה-<span dir="ltr">`path`</span> של הוראה, ותחת <span dir="ltr">`removable`</span> אפשר גם <span dir="ltr">`keep`</span> (שמות בתוכו שלא מוסרים לעולם) או <span dir="ltr">`remove_with`</span> (הפקודה שמסירה אותו). פריט תחת <span dir="ltr">`removable`</span> חייב להיות בתוך <span dir="ltr">`~/Library`</span> או בתיקייה נסתרת.

</div>
