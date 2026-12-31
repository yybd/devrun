<div dir="rtl">

*[English](README.md) · עברית*

<img src="icon.svg" width="88" height="88" alt="">

# devrun

שני כלים קטנים ל-macOS שעונים על השאלה: מה הפיתוח עושה לדיסק שלי?

| כלי | מה הוא עושה |
|---|---|
| **diskwatch** | רץ ברקע, מודד פעם ביום את המקומות שכלי פיתוח כותבים אליהם, ומציג בדף אחד מה תופס את הדיסק ומה גדל. הוא לא מוחק דבר. |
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
| לעדכן | <span dir="ltr">`git pull && ./install.sh`</span> |
| לעצור ולהסיר מהכניסה למחשב | <span dir="ltr">`diskwatch uninstall`</span> |
| להתקין מחדש | <span dir="ltr">`diskwatch install`</span> |
| להסיר הכול | <span dir="ltr">`diskwatch uninstall; rm ~/.local/bin/devrun ~/.local/bin/diskwatch`</span>, ואז למחוק את התיקייה ששוכפלה, את <span dir="ltr">`~/DevRuns`</span> ואת <span dir="ltr">`~/.config/devrun`</span> |

אותן פקודות מופיעות גם בדף, תחת **הגדרות**, יחד עם המקום שבו הכלי מותקן.

השרת הוא LaunchAgent של macOS: הוא עולה בכל כניסה למשתמש, וחוזר לבד אם נעצר. לא צריך להשאיר חלון או טרמינל פתוח.

## איפה diskwatch מחפש

הוא לא סורק את כל המחשב. הוא מחפש בשלושה אזורים.

כל המקומות כתובים בקבצים שאפשר לקרוא ולערוך: ראו [הרשימות](#הרשימות).

### 1. תיקיות הפרויקטים

<span dir="ltr">`~/Developer`</span>, <span dir="ltr">`~/Projects`</span>, <span dir="ltr">`~/code`</span> ודומות להן, או התיקיות שבוחרים תחת **הגדרות** בדף. בתוכן, בכל עומק, הוא מחפש תיקיות שנוצרות בבנייה:

| תיקייה | מי יוצר אותה |
|---|---|
| <span dir="ltr">`node_modules`</span>, <span dir="ltr">`.next`</span>, <span dir="ltr">`.turbo`</span> | JavaScript |
| <span dir="ltr">`target`</span> | Rust, Maven |
| <span dir="ltr">`.build`</span>, <span dir="ltr">`DerivedData`</span>, <span dir="ltr">`Pods`</span> | Swift, Xcode, CocoaPods |
| <span dir="ltr">`.gradle`</span> | Android, Gradle |
| <span dir="ltr">`.venv`</span>, <span dir="ltr">`venv`</span> | Python |
| <span dir="ltr">`build`</span>, <span dir="ltr">`dist`</span>, <span dir="ltr">`out`</span> | כלים רבים |

כל תיקייה כזאת נספרת תחת הפרויקט שלה: התיקייה החיצונית ביותר מעליה שיש בה <span dir="ltr">`.git`</span>. אם אין git, הפרויקט הוא שתי רמות התיקיות הראשונות. worktrees של Claude Code נספרים תחת הפרויקט שלהם, ומוצגים גם בנפרד.

### 2. מקומות קבועים

| סוג | איפה | תיאור |
|---|---|---|
| Apple | <span dir="ltr">`~/Library/Developer`</span>, <span dir="ltr">`/Library/Developer`</span> | סימולטורים, DerivedData, ארכיונים, קובצי תמיכה במכשירים, Command Line Tools |
| | <span dir="ltr">`~/Library/Caches/CocoaPods`</span>, <span dir="ltr">`~/Library/Caches/org.swift.swiftpm`</span>, <span dir="ltr">`~/.swiftpm`</span> | חבילות שהורדו |
| Android | <span dir="ltr">`~/Library/Android`</span>, <span dir="ltr">`~/.android`</span>, <span dir="ltr">`~/.gradle`</span>, <span dir="ltr">`~/.m2`</span> | SDK, אמולטורים, חבילות שהורדו |
| JavaScript | <span dir="ltr">`~/.npm`</span>, <span dir="ltr">`~/Library/pnpm`</span>, <span dir="ltr">`~/.bun`</span>, <span dir="ltr">`~/.nvm`</span>, <span dir="ltr">`~/.yarn`</span> | חבילות וגרסאות Node |
| | בתוך <span dir="ltr">`~/Library/Caches`</span>: <span dir="ltr">`ms-playwright`</span>, <span dir="ltr">`pnpm`</span>, <span dir="ltr">`Yarn`</span>, <span dir="ltr">`electron`</span>, <span dir="ltr">`node-gyp`</span> | דפדפני בדיקה, הורדות |
| Rust | <span dir="ltr">`~/.cargo`</span>, <span dir="ltr">`~/.rustup`</span>, <span dir="ltr">`~/Library/Caches/cargo-xwin`</span> | חבילות וכלי הידור |
| Python | <span dir="ltr">`~/.pyenv`</span>, <span dir="ltr">`~/.conda`</span>, <span dir="ltr">`~/.local/share/uv`</span>, <span dir="ltr">`~/Library/Caches/pip`</span> | גרסאות Python וחבילות |
| Homebrew | <span dir="ltr">`/opt/homebrew`</span>, <span dir="ltr">`/usr/local/Cellar`</span>, <span dir="ltr">`~/Library/Caches/Homebrew`</span> | כלים מותקנים, הורדות |
| קונטיינרים | <span dir="ltr">`~/.colima`</span>, <span dir="ltr">`~/.docker`</span>, <span dir="ltr">`~/.orbstack`</span>, <span dir="ltr">`~/.lima`</span>, וגם <span dir="ltr">`colima`</span> ו-<span dir="ltr">`lima`</span> בתוך <span dir="ltr">`~/Library/Caches`</span> | דיסקים של מכונות וירטואליות ותמונות |
| Claude | <span dir="ltr">`~/.claude`</span>, <span dir="ltr">`~/.local/share/claude`</span>, <span dir="ltr">`~/Library/Application Support/Claude`</span>, <span dir="ltr">`~/Library/Logs/Claude`</span>, התיקיות שלו בתוך <span dir="ltr">`~/Library/Caches`</span>, <span dir="ltr">`/private/tmp/claude-<user id>`</span> | היסטוריית שיחות, נתוני האפליקציה, קבצים זמניים |
| כלי AI אחרים | <span dir="ltr">`~/.ollama`</span>, <span dir="ltr">`~/.lmstudio`</span>, <span dir="ltr">`~/.codex`</span>, <span dir="ltr">`~/.gemini`</span>, <span dir="ltr">`~/.antigravity`</span>, <span dir="ltr">`~/.antigravity-ide`</span>, והתיקיות שלהם בתוך <span dir="ltr">`~/Library/Caches`</span> | מודלים, היסטוריה |

### 3. כל השאר, למקרה שכלי לא מופיע ברשימה

לא רשימה של תיקיות נבחרות, אלא **כל** מה שנמצא במקומות האלה, עם כל מה שבתוכו:

- כל תיקייה נסתרת בתיקיית הבית (<span dir="ltr">`~/.something`</span>), חוץ מהפח
- <span dir="ltr">`~/.local`</span> ו-<span dir="ltr">`~/.local/share`</span>
- <span dir="ltr">`~/Library/Caches`</span>

תיקייה שהכלי מכיר מופיעה תחת "מקומות קבועים", וכל השאר מופיע כאן, ולכן כלי חדש יופיע לבד. גם המטמונים של אפליקציות רגילות שם. על קישורים לתיקיות אחרות מדלגים. כלי ששומר נתונים במקום אחר, למשל ב-<span dir="ltr">`~/Library/Application Support`</span>, לא יתגלה.

### איפה הוא לא מחפש

- מסמכים, תמונות, אפליקציות וקוד המקור.
- <span dir="ltr">`~/Library/Containers`</span>, שבה אפליקציות מבודדות (גם Docker Desktop) שומרות את הנתונים שלהן.
- תיקיות שהוצאו תחת **הגדרות**.
- תיקיות ש-macOS חוסם. הדף מציג כמה תיקיות לא נקראו.

## הרשימות

בתוכנה עצמה אין שום רשימה: שני הכלים מחפשים את מה שכתוב בקבצים האלה, והדף מציג אותם כמו שהם, תחת "מה נסקר כאן".

| קובץ | מה יש בו |
|---|---|
| <span dir="ltr">[`places/0-if-deleted.json`](places/0-if-deleted.json)</span> | הערכים ש-<span dir="ltr">`if_deleted`</span> יכול לקבל, ומה כל אחד אומר |
| <span dir="ltr">[`places/1-projects.json`](places/1-projects.json)</span> | איפה מחפשים פרויקטים, ואילו תיקיות בנייה נמדדות בתוכם |
| <span dir="ltr">[`places/2-fixed.json`](places/2-fixed.json)</span> | הכלים המוכרים, לפי סוג |
| <span dir="ltr">[`places/3-everything-else.json`](places/3-everything-else.json)</span> | המקומות הרחבים שבהם כלי לא מוכר מתגלה, על מה מדלגים, ומה לא נמדד |
| <span dir="ltr">[`places/4-devrun.json`](places/4-devrun.json)</span> | עבור devrun: מה מותר לו להסיר, ועל אילו מטמונים הוא רק מדווח |

### סוג, מקום ונתיב

| מילה | מה זה | לדוגמה |
|---|---|---|
| **סוג** | קבוצה של מקומות | Python |
| **מקום** | כלי או נושא. זה שם, לא תיקייה | pip |
| **נתיב** | תיקייה או קובץ בדיסק. יש לו גודל, ואפשר למחוק אותו | <span dir="ltr">`~/Library/Caches/pip`</span> |

לכל מקום יש נתיב אחד או יותר. מה קורה אחרי מחיקה נאמר תמיד על נתיב, ולא על מקום.

<div dir="ltr">

```json
{
  "name": "npm",
  "path": "~/.npm",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "paths": [
    {"name": {"en": "Packages", "he": "חבילות"}, "path": "_cacache", "if_deleted": "downloaded"},
    {"name": {"en": "Logs", "he": "יומנים"}, "path": "_logs", "if_deleted": "lost"}
  ]
},
{
  "name": "pip",
  "path": "~/Library/Caches/pip",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "paths": [
    {"path": ".", "if_deleted": "downloaded"}
  ]
}
```

</div>

ב**מקום**:

- <span dir="ltr">`name`</span>: השם שלו.
- <span dir="ltr">`path`</span>: איפה הנתיבים שלו נמצאים.
- <span dir="ltr">`description`</span>: תיאור, רשות.
- <span dir="ltr">`paths`</span>: רשימת הנתיבים שלו, לפחות אחד.

ב**נתיב**, בתוך <span dir="ltr">`paths`</span>:

- <span dir="ltr">`path`</span>: שם אחד, מתחת ל-<span dir="ltr">`path`</span> של המקום. <span dir="ltr">`.`</span> פירושו התיקייה הזאת עצמה, ואז הוא היחיד ברשימה.
- <span dir="ltr">`name`</span> ו-<span dir="ltr">`description`</span>: השם הוא חובה, חוץ מאשר ב-<span dir="ltr">`.`</span>.
- <span dir="ltr">`if_deleted`</span>: רשות, מה קורה אם מוחקים אותו בעצמכם: <span dir="ltr">`rebuilt`</span> (נבנה מחדש), <span dir="ltr">`downloaded`</span> (יורד שוב), <span dir="ltr">`reinstall`</span> (צריך להתקין שוב), <span dir="ltr">`partly`</span> (חלק אובד) או <span dir="ltr">`lost`</span> (אובד). בלי השדה הדף כותב "לא ידוע". זה מידע בלבד: diskwatch לא מוחק דבר, ו-devrun לא משתמש בשדה.
- <span dir="ltr">`item_names`</span>: רשות, מציג שמות קריאים למה שיש בה: <span dir="ltr">`xcode-projects`</span>, <span dir="ltr">`simulators`</span> או <span dir="ltr">`claude-projects`</span>.

ובאופן כללי:

- טקסט יכול להיות פשוט, או באנגלית ובעברית כמו בדוגמה. בתיקיית בנייה יש <span dir="ltr">`made_by`</span> במקום <span dir="ltr">`path`</span>.
- הנתיבים של מקום נמדדים אחד אחד. מה שנמצא שם ולא נרשם מופיע תחת "כל השאר", כך ששום דבר לא נעלם מהסכום.
- למקומות הרחבים שבקובץ <span dir="ltr">`3-everything-else.json`</span> אין <span dir="ltr">`paths`</span>: כל מה שנמצא שם מוצג.
- הסוג הוא הקבוצה שהמקום רשום בה. אפשר להוסיף קבוצה, עם <span dir="ltr">`id`</span> ו-<span dir="ltr">`name`</span>. מה שלא רשום באף קבוצה מופיע תחת "כל השאר".
- <span dir="ltr">`*`</span> מותר רק בחלק האחרון של הנתיב. <span dir="ltr">`/`</span> בסוף (<span dir="ltr">`~/.*/`</span>) פירושו תיקיות בלבד, ו-<span dir="ltr">`{uid}`</span> הוא מספר המשתמש במחשב.
- מקום שנמצא בתוך מקום אחר נספר פעם אחת, עם החיצוני.

**כדי לשנות**, מעתיקים את הקובץ לתיקייה <span dir="ltr">`~/.config/devrun/places/`</span> ועורכים את העותק. הוא נקרא במקום המקור, ולכן <span dir="ltr">`git pull`</span> לא נוגע בו, אבל גם תוספות עתידיות במקור לא יגיעו אליו. השינוי מופיע בדף ברענון הבא, ונספר מהמדידה הבאה. אם יש טעות בקובץ, הדף מציג אותה עם שם הקובץ, ולא נמדד דבר עד שמתקנים.

**זהירות עם <span dir="ltr">`4-devrun.json`</span>**: הפקודה <span dir="ltr">`devrun clean`</span> מוחקת את מה שהרצה יצרה במקומות שתחת <span dir="ltr">`removable`</span>, ואת תיקיות הבנייה שהיא יצרה ו-git מתעלם מהן. מקום תחת <span dir="ltr">`removable`</span> חייב להיות בתוך <span dir="ltr">`~/Library`</span> או בתיקייה נסתרת.

כדי להוסיף או להסיר מקום אחד, מספיק להשתמש בהגדרות.

## איך קוראים את הדף

בדף ארבעה טאבים: סקירה, ואחד לכל אזור מהרשימה למעלה, עם הגודל שלו בכותרת. בראש כל טאב של אזור, "מה נסקר כאן" מפרט איפה הוא מחפש.

- הכלי קורא גדלים, לא את תוכן הקבצים. הקבצים היחידים שהוא פותח הם שני קבצים קטנים, שבהם Xcode רושם את הנתיב של פרויקט ואת השם של סימולטור.
- הרשימה מציגה מקומות: שם, נתיב ותיאור. לחיצה על מקום פותחת את הנתיבים שלו באותו פורמט, ושם גם מה קורה אם מוחקים כל אחד. פרויקט נפתח באותה צורה, לתיקיות הבנייה שלו.
- תיקייה שלא רשומה מוצגת בשם שלה, והתיאור אומר באיזה מקום רחב היא נמצאה.
- גם חלק מהנתיבים נפתחים, למשל DerivedData לפרויקטים שלו והסימולטורים למכשירים.
- מה שקטן מ-100MB מקובץ בשורה אחת בסוף. מתחת ל-10MB מוצג רק השם.
- "מה גדל" מופיע אחרי המדידה היומית השנייה.
- קבצים שמשותפים לכמה תיקיות עלולים להיספר פעמיים, ולכן הסכומים משוערים.

## הגדרות

תחת **הגדרות** בדף בוחרים:

- **פרויקטים**: תיקיות הפרויקטים, כמה שרוצים, ותיקיות בתוכן שלא לכלול.
- **מקומות קבועים**: תיקיות להוסיף, של כלי שלא מופיע ברשימה, ומקומות להסיר מהמדידה. הסרה לא מוחקת דבר מהדיסק. תיקייה שנוספה מופיעה תחת "נוספו ידנית"; מה שכבר נמדד בתוכה נשאר תחת הסוג שלו ולא נספר פעמיים.
- **מדידה יומית**: השעה, 03:30 אלא אם משנים. אם המחשב ישן בשעה הזאת, המדידה תרוץ כשיתעורר.

את הפורט משנים רק בקובץ <span dir="ltr">`~/.config/devrun/config.json`</span>; דוגמה נמצאת ב-<span dir="ltr">`config.example.json`</span>. אחרי השינוי מריצים <span dir="ltr">`diskwatch install`</span>.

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
| <span dir="ltr">`~/.config/devrun/places`</span> | העותקים שלך של הרשימות, אם יצרת |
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
