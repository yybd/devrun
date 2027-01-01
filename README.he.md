<div dir="rtl">

*[English](README.md) · עברית*

<img src="icon.svg" width="88" height="88" alt="">

# devrun

שני כלים קטנים ל-macOS שעונים על השאלה: מה הפיתוח עושה לדיסק שלי?

| כלי | מה הוא עושה |
|---|---|
| **diskwatch** | רץ ברקע, מודד פעם ביום את מה שהפיתוח משאיר בדיסק ומועמד למחיקה, ומציג בדף אחד מה תופס את הדיסק ומה גדל. הוא לא מוחק דבר. |
| **devrun** | מריץ בנייה או בדיקה, רושם מה היא השאירה בדיסק, ויכול להסיר בדיוק את זה. |

שום מידע לא יוצא מהמחשב.

## התקנה

צריך macOS ואת Command Line Tools של Apple (<span dir="ltr">`xcode-select --install`</span>). אין שום דבר נוסף להתקין.

<div dir="ltr">

```bash
git clone https://github.com/yybd/devrun.git
cd devrun
./install.sh
```

</div>

אחר כך פותחים את <span dir="ltr"><http://127.0.0.1:7321/></span>. המדידה הראשונה נמשכת כמה דקות. הדף בעברית ובאנגלית.

הסקריפט <span dir="ltr">`install.sh`</span> עושה שני דברים: מוסיף את הפקודות <span dir="ltr">`devrun`</span> ו-<span dir="ltr">`diskwatch`</span> לתיקייה <span dir="ltr">`~/.local/bin`</span>, ומפעיל את השרת של diskwatch. אין למחוק את התיקייה ששוכפלה, כי הפקודות רצות מתוכה.

| כדי | מריצים |
|---|---|
| לפתוח את הדף | <span dir="ltr">`diskwatch open`</span> |
| לשמור את הדף ב-Dock | ב-Safari: <span dir="ltr">**File › Add to Dock**</span>. ב-Chrome: <span dir="ltr">**⋮ › Cast, save, and share › Install page as app**</span> |
| למדוד עכשיו | הכפתור שבדף |
| לאתר תיקיות שאף קטלוג לא מצהיר עליהן | <span dir="ltr">`diskwatch find`</span> |
| לעדכן | <span dir="ltr">`git pull && ./install.sh`</span> |
| לעצור ולהסיר מהכניסה למחשב | <span dir="ltr">`diskwatch uninstall`</span> |
| להתקין מחדש | <span dir="ltr">`diskwatch install`</span> |
| להסיר הכול | <span dir="ltr">`diskwatch uninstall; rm ~/.local/bin/devrun ~/.local/bin/diskwatch`</span>, ואז למחוק את התיקייה ששוכפלה, את <span dir="ltr">`~/DevRuns`</span> ואת <span dir="ltr">`~/.config/devrun`</span> |

אותן פקודות מופיעות גם בדף, תחת **הגדרות**, יחד עם המקום שבו הכלי מותקן.

השרת הוא LaunchAgent של macOS: הוא עולה בכל כניסה למשתמש, וחוזר לבד אם נעצר. לא צריך להשאיר חלון או טרמינל פתוח.

## העקרונות

1. **נמדד רק מה שמועמד למחיקה.** מטמונים, תוצרי בנייה, שיחות, גרסאות, מודלים ומכונות וירטואליות שהפיתוח משאיר. תוכנות, הגדרות, כניסות לחשבון וקוד מקור לא נמדדים.
2. **נמדד רק מה שמוצהר**, בנתיבים מדויקים. המדידה לא מנחשת דבר, ואין "כל השאר".
3. **ההצהרות הן קובצי JSON**, והם נקראים קטלוג. בקוד אין שם של אף תיקייה, והדף מציג את הקטלוג כמו שהוא.
4. **פורמט אחד בכל הקבצים**: תחום, ובתוכו פריטים. פריט הוא דבר אחד, שנמדד ונמחק כולו, ואין פריט בתוך פריט.
5. **לקטלוג שני חלקים.** הציבורי מגיע עם הפרויקט ומתאים לכולם. שלך נמצא רק במחשב שלך, מתווסף לציבורי, ויכול לכבות פריטים ממנו.
6. **diskwatch רק מודד.** רק <span dir="ltr">`devrun clean --yes`</span> מוחק, ורק את מה שהרצה רשומה יצרה.

זו הצורה הקצרה. הרשימה המלאה, שמחייבת כל שינוי: **[docs/principles.he.md](docs/principles.he.md)**.

## הקטלוג

| מושג | מה הוא | לדוגמה |
|---|---|---|
| **קטלוג** | קובצי ה-JSON עם הרשימות של הפריטים שמועמדים למחיקה: הציבוריים ושלך | <span dir="ltr">`catalog/2-tools.json`</span> |
| **סביבה** | איפה הקבצים נמצאים: בתוך פרויקטים, בתיקייה של הכלי עצמו, או בתיקיות שמשותפות לכל האפליקציות | מערכת |
| **תחום** | כלי או נושא. זה שם, לא תיקייה | npm |
| **פריט** | קובץ או תיקייה של התחום, בנתיב מסוים. יש לו גודל ואפשר למחוק אותו | <span dir="ltr">`~/.npm/_cacache`</span> |

שלוש הסביבות הן שלוש הלשוניות שבדף:

| סביבה | מה יש בה | קובץ |
|---|---|---|
| **1. פרויקטים** | תיקיות שנוצרות בבנייה, כמו <span dir="ltr">`node_modules`</span> ו-<span dir="ltr">`target`</span>, בכל עומק | <span dir="ltr">[`1-projects.json`](catalog/1-projects.json)</span> |
| **2. כלים** | מה שכל כלי שומר בתיקייה משלו, כמו <span dir="ltr">`~/.claude`</span> והסימולטורים | <span dir="ltr">[`2-tools.json`](catalog/2-tools.json)</span> |
| **3. מערכת** | מה שכלים משאירים בתיקיות משותפות, כמו <span dir="ltr">`~/Library/Caches`</span> | <span dir="ltr">[`3-system.json`](catalog/3-system.json)</span> |

כדי להתאים אותו למחשב שלך:

<div dir="ltr">

```bash
diskwatch find                       # look for large folders that no catalog declares
diskwatch add ~/.my-tool/cache       # add one to your catalog
diskwatch off "Claude Code"          # do not measure an area, or one path
```

</div>

הפורמט של הקטלוג ואיך הוא נבנה: **[docs/catalog.he.md](docs/catalog.he.md)**.

לא נמדדים: <span dir="ltr">`~/Library/Containers`</span>, שם אפליקציות מבודדות (גם Docker Desktop) שומרות את הנתונים שלהן, תיקיות שהחרגת, ותיקיות ש-macOS מגן עליהן. הדף מציין כמה תיקיות לא ניתן היה לקרוא.

חלק מהפריטים מכילים עבודה שלך: שיחות, ארכיונים, סימולטורים, מכונות וירטואליות. הדף מציין לכל פריט מה קורה אם מוחקים אותו.

## הדף

סקירה, ולשונית לכל סביבה עם הגודל שלה. בראש כל לשונית, "מה נסקר כאן" מציג את החלק שלה בקטלוג.

- יש שתי רמות: שורה היא תחום, או פרויקט, ולחיצה עליה מראה את הפריטים: שם, נתיב, תיאור, כלי, ומה קורה אם מוחקים כל אחד.
- מה שקטן מ-100MB מרוכז בשורה אחת בסוף. מתחת ל-10MB לא מוצג גודל.
- "מה גדל" מופיע אחרי המדידה היומית השנייה. "—" אומר שאין למה להשוות, למשל כי הקטלוג השתנה.
- פרויקט הוא התיקייה החיצונית ביותר מעל תיקיית הבנייה שיש בה <span dir="ltr">`.git`</span>. תיקיות worktree של Claude Code נספרות תחת הפרויקט שלהן, ומוצגות גם בנפרד. תיקיית קוד שלך ששמה כשם של תיקיית בנייה תיספר גם היא.
- נקראים גדלים בלבד, והקבצים שלך לא נפתחים.
- קבצים שמשותפים לכמה תיקיות (hard links, APFS clones) עלולים להיספר פעמיים, ולכן הסכומים משוערים.

**הגדרות**, בדף:

- **פרויקטים**: תיקיות הפרויקטים, ותיקיות בתוכן שלא יימדדו. עד שבוחרים: <span dir="ltr">`~/Developer`</span>, <span dir="ltr">`~/Projects`</span>, <span dir="ltr">`~/code`</span> ודומות.
- **הקטלוג**: הפריטים שלך, ופריטים שלא לסרוק. שום דבר לא נמחק מהדיסק.
- **מדידה יומית**: השעה, 03:30 אם לא משנים. אם המחשב ישן באותה שעה, המדידה תתבצע כשיתעורר.

את הפורט אפשר לשנות רק בקובץ <span dir="ltr">`~/.config/devrun/config.json`</span>. דוגמה נמצאת ב-<span dir="ltr">`config.example.json`</span>. אחרי השינוי מריצים <span dir="ltr">`diskwatch install`</span>.

## devrun

מוסיפים <span dir="ltr">`devrun run --`</span> לפני בנייה או בדיקה:

<div dir="ltr">

```bash
devrun run -- npm install        # runs as usual, same exit code
devrun list                      # every run and what it still holds
devrun show 20260102-101500      # one run, item by item
devrun clean 20260102-101500     # what would be removed
devrun clean 20260102-101500 --yes   # remove it
```

</div>

| | |
|---|---|
| **ניתן להסרה** | מה שלא היה לפני ההרצה וניתן לבנות מחדש: תיקיות DerivedData חדשות, סימולטורים, דפדפני Playwright, ותיקיות בנייה בפרויקט ש-git מתעלם מהן |
| **לעולם לא מוסר** | קוד מקור, <span dir="ltr">`.env`</span>, כל מה ש-git עוקב אחריו, ותיקייה שהוחלפה מאז. מחוץ לריפו של git, שום דבר בפרויקט |
| **נשאר, אלא אם מוסיפים <span dir="ltr">`--used`</span>** | תיקייה שהשתמשו בה אחרי ההרצה |
| **רק מדווח** | מה שנכתב למטמונים שמשותפים לכל הפרויקטים: npm, pnpm, Gradle, Cargo ואחרים |

מה שמותר לו להסיר מחוץ לפרויקט, והמטמונים שהוא מדווח עליהם, רשומים ב-<span dir="ltr">[`4-devrun.json`](catalog/4-devrun.json)</span>.

הוא לא רואה תמונות של Docker או דיסקים של אמולטורים. מה שתוכנה אחרת כתבה למטמון משותף בזמן ההרצה נספר גם הוא, וקובץ שם שגדל במקומו לא נראה.

## פרויקטים בלי git

שני הכלים עובדים גם בלי git, עם הבדל אחד.

- **diskwatch** מודד אותם כרגיל, כי הוא מוצא תיקיות בנייה לפי השם. git רק אומר לו לאיזה פרויקט התיקייה שייכת. בלעדיו, הפרויקט הוא שתי רמות התיקיות הראשונות.
- **devrun** מריץ ורושם כרגיל, ויכול להסיר מה שנוצר מחוץ לפרויקט, כמו DerivedData או סימולטור. מה שנוצר בתוך הפרויקט לא נרשם ולא מוסר: בלי git אין דרך בטוחה להבדיל בין תיקיית בנייה לתיקייה שלך עם אותו שם.

כדי ש-devrun יטפל בפרויקט כזה במלואו, מריצים בו <span dir="ltr">`git init`</span> ורושמים את תיקיות הבנייה שלו ב-<span dir="ltr">`.gitignore`</span>. אין צורך ב-GitHub.

## איפה הנתונים נשמרים

בקבצים האלה מופיעים שמות התיקיות והפרויקטים שלך, ולכן הם מחוץ לריפו ונשארים במחשב. את <span dir="ltr">`~/DevRuns`</span> רק המשתמש שלך יכול לקרוא, כי פקודות שנרשמו עלולות להכיל סודות.

| קובץ | מה יש בו |
|---|---|
| <span dir="ltr">`~/.config/devrun/config.json`</span> | ההגדרות |
| <span dir="ltr">`~/.config/devrun/my-catalog.json`</span> | הקטלוג שלך: מה הוספת ומה כיבית |
| <span dir="ltr">`~/DevRuns/disk-history.jsonl`</span> | המדידות היומיות |
| <span dir="ltr">`~/DevRuns/runs`</span>, <span dir="ltr">`~/DevRuns/ledger.md`</span> | ההרצות שנרשמו, וטבלה שלהן |
| <span dir="ltr">`~/Library/Logs/diskwatch.log`</span> | היומן של השרת |

## אבטחה

הדף עונה רק ב-<span dir="ltr">`127.0.0.1`</span>: מחשבים אחרים ברשת לא יכולים לפתוח אותו, ואתרים אחרים בדפדפן לא יכולים לקרוא אותו או לשנות את ההגדרות.

## בדיקות

<div dir="ltr">

```bash
python3 -m unittest discover -s tests
```

</div>

רישיון MIT.

</div>
