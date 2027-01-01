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
| לעדכן | <span dir="ltr">`git pull && ./install.sh`</span> |
| לעצור ולהסיר מהכניסה למחשב | <span dir="ltr">`diskwatch uninstall`</span> |
| להתקין מחדש | <span dir="ltr">`diskwatch install`</span> |
| להסיר הכול | <span dir="ltr">`diskwatch uninstall; rm ~/.local/bin/devrun ~/.local/bin/diskwatch`</span>, ואז למחוק את התיקייה ששוכפלה, את <span dir="ltr">`~/DevRuns`</span> ואת <span dir="ltr">`~/.config/devrun`</span> |

אותן פקודות מופיעות גם בדף, תחת **הגדרות**, יחד עם המקום שבו הכלי מותקן.

השרת הוא LaunchAgent של macOS: הוא עולה בכל כניסה למשתמש, וחוזר לבד אם נעצר. לא צריך להשאיר חלון או טרמינל פתוח.

## איפה diskwatch מחפש

רק מה שהפיתוח משאיר **ומועמד למחיקה**, בשלוש סביבות, לפי המקום שבו הקובץ נמצא. הכול מוצהר בקבצים שאפשר לקרוא ולערוך: ראו [הרשימות](#הרשימות). מה שמוצהר נמדד עם כל מה שבתוכו, ומה שלא מוצהר לא נמדד.

### 1. סביבת הפרויקטים: מה שנוצר בתוכם

<span dir="ltr">`~/Developer`</span>, <span dir="ltr">`~/Projects`</span>, <span dir="ltr">`~/code`</span> ודומות להן, או התיקיות שבוחרים תחת **הגדרות** בדף. בתוכן, בכל עומק, הוא מחפש תיקיות שנוצרות בבנייה:

| מקום | תיקיות | סוג |
|---|---|---|
| npm, pnpm, Yarn, Bun | <span dir="ltr">`node_modules`</span> | JavaScript |
| Next.js | <span dir="ltr">`.next`</span> | JavaScript |
| Turborepo | <span dir="ltr">`.turbo`</span> | JavaScript |
| Rust, Maven | <span dir="ltr">`target`</span> | Rust |
| Swift | <span dir="ltr">`.build`</span> | Apple |
| Xcode | <span dir="ltr">`DerivedData`</span>, <span dir="ltr">`build-device`</span>, <span dir="ltr">`build-sim`</span> | Apple |
| CocoaPods | <span dir="ltr">`Pods`</span> | Apple |
| Gradle | <span dir="ltr">`.gradle`</span> | Android |
| Python | <span dir="ltr">`.venv`</span>, <span dir="ltr">`venv`</span> | Python |
| כלים רבים | <span dir="ltr">`build`</span>, <span dir="ltr">`dist`</span>, <span dir="ltr">`out`</span>, <span dir="ltr">`dist-web`</span> | כללי |
| סקריפטים של הפצה | <span dir="ltr">`release`</span>, <span dir="ltr">`releases`</span> | כללי |
| סקריפטים של אריזה, Ruby Bundler | <span dir="ltr">`.bundle`</span> | כללי |
| Tauri | <span dir="ltr">`gen/apple/Externals`</span> | Apple |
| Dart, Flutter | <span dir="ltr">`.dart_tool`</span> | Dart |
| Cloudflare Wrangler | <span dir="ltr">`.wrangler`</span> | JavaScript |

כל תיקייה כזאת נספרת תחת הפרויקט שלה: התיקייה החיצונית ביותר מעליה שיש בה <span dir="ltr">`.git`</span>. אם אין git, הפרויקט הוא שתי רמות התיקיות הראשונות. worktrees של Claude Code נספרים תחת הפרויקט שלהם, ומוצגים גם בנפרד. גם תיקייה בשם כזה שיש בה קוד מקור שלכם תיספר.

### 2. סביבת הכלים: מה שכל כלי שומר בתיקייה משלו

| סוג | מקום |
|---|---|
| Claude | Claude Code (<span dir="ltr">`~/.claude`</span>), אפליקציית Claude (<span dir="ltr">`~/Library/Application Support/Claude`</span>) |
| כלי AI אחרים | אפליקציית OpenCode (<span dir="ltr">`~/Library/Application Support/ai.opencode.desktop`</span>), אפליקציית Codex (<span dir="ltr">`~/Library/Application Support/Codex`</span>), Codex (<span dir="ltr">`~/.codex`</span>), Gemini CLI (<span dir="ltr">`~/.gemini`</span>), שיחות של Antigravity (<span dir="ltr">`~/.gemini/antigravity`</span>), שיחות של Antigravity IDE (<span dir="ltr">`~/.gemini/antigravity-ide`</span>), שיחות של Antigravity CLI (<span dir="ltr">`~/.gemini/antigravity-cli`</span>), הגיבוי של Antigravity (<span dir="ltr">`~/.gemini/antigravity-backup`</span>), LM Studio (<span dir="ltr">`~/.lmstudio`</span>), Ollama (<span dir="ltr">`~/.ollama`</span>) |
| עורכי קוד | Visual Studio Code (<span dir="ltr">`~/Library/Application Support/Code`</span>), Cursor (<span dir="ltr">`~/Library/Application Support/Cursor`</span>), Antigravity (<span dir="ltr">`~/Library/Application Support/Antigravity`</span>), Antigravity IDE (<span dir="ltr">`~/Library/Application Support/Antigravity IDE`</span>) |
| Apple | Xcode (<span dir="ltr">`~/Library/Developer/Xcode`</span>), סימולטורים (<span dir="ltr">`~/Library/Developer/CoreSimulator`</span>), מערכות לסימולטור (<span dir="ltr">`/System/Library/AssetsV2`</span>), כלים אחרים של Apple (<span dir="ltr">`~/Library/Developer`</span>), מטמוני המערכת של הסימולטורים (<span dir="ltr">`/Library/Developer/CoreSimulator`</span>) |
| Android | Android SDK (<span dir="ltr">`~/Library/Android/sdk`</span>), אמולטורים של Android (<span dir="ltr">`~/.android`</span>), Gradle (<span dir="ltr">`~/.gradle`</span>) |
| JavaScript | npm (<span dir="ltr">`~/.npm`</span>), pnpm (<span dir="ltr">`~/Library/pnpm`</span>), pkg (<span dir="ltr">`~/.pkg-cache`</span>), Yarn (<span dir="ltr">`~/.yarn/berry`</span>), Bun (<span dir="ltr">`~/.bun/install`</span>), Expo (<span dir="ltr">`~/.expo`</span>) |
| Rust | Cargo (<span dir="ltr">`~/.cargo`</span>) |
| Java | Maven (<span dir="ltr">`~/.m2`</span>) |
| Go | חבילות Go (<span dir="ltr">`~/go`</span>) |
| Dart | הניתוח של Dart (<span dir="ltr">`~/.dartServer`</span>), pub (<span dir="ltr">`~/.pub-cache`</span>) |
| קונטיינרים | Colima (<span dir="ltr">`~/.colima`</span>), OrbStack (<span dir="ltr">`~/.orbstack`</span>), Lima (<span dir="ltr">`~/.lima`</span>) |
| כללי | NuGet (<span dir="ltr">`~/.nuget`</span>), PlatformIO (<span dir="ltr">`~/.platformio`</span>) |

### 3. סביבת המערכת: מה שנשאר בתיקיות שמשותפות לכל האפליקציות

- <span dir="ltr">`~/Library/Caches`</span>: המטמונים של כל האפליקציות
- <span dir="ltr">`~/Library/Logs`</span>: היומנים של כל האפליקציות
- <span dir="ltr">`~/.cache`</span>: המטמונים של כלי שורת הפקודה
- <span dir="ltr">`/private/tmp`</span>: קבצים זמניים
- <span dir="ltr">`{user_cache}`</span>: מטמונים ש-macOS יוצר לכל משתמש

| סוג | מקום |
|---|---|
| Claude | היומנים של Claude (<span dir="ltr">`~/Library/Logs/Claude`</span>), המטמון של Claude Code (<span dir="ltr">`~/Library/Caches/claude-cli-nodejs`</span>), המטמונים של אפליקציית Claude (<span dir="ltr">`~/Library/Caches/com.anthropic.*`</span>), קבצים זמניים של Claude Code (<span dir="ltr">`/private/tmp/claude-<user id>`</span>) |
| כלי AI אחרים | המטמון של Codex (<span dir="ltr">`~/Library/Caches/Codex`</span>), המטמון של Antigravity (<span dir="ltr">`~/Library/Caches/com.google.antigravity`</span>), העדכונים של Antigravity (<span dir="ltr">`~/Library/Caches/antigravity-updater`</span>), עדכונים של OpenCode (<span dir="ltr">`~/Library/Caches/@opencode*`</span>) |
| Apple | CocoaPods (<span dir="ltr">`~/Library/Caches/CocoaPods`</span>), Swift Package Manager (<span dir="ltr">`~/Library/Caches/org.swift.swiftpm`</span>), המהדר Clang (<span dir="ltr">`{user_cache}`</span>), Sparkle (<span dir="ltr">`~/Library/Caches/Sparkle_generate_appcast`</span>) |
| JavaScript | Playwright (<span dir="ltr">`~/Library/Caches/ms-playwright`</span>), המטמון של pnpm (<span dir="ltr">`~/Library/Caches/pnpm`</span>), המטמון של Yarn (<span dir="ltr">`~/Library/Caches/Yarn`</span>), node-gyp (<span dir="ltr">`~/Library/Caches/node-gyp`</span>), Electron (<span dir="ltr">`~/Library/Caches/electron`</span>), TypeScript (<span dir="ltr">`~/Library/Caches/typescript`</span>) |
| Rust | cargo-xwin (<span dir="ltr">`~/Library/Caches/cargo-xwin`</span>) |
| Python | pip (<span dir="ltr">`~/Library/Caches/pip`</span>) |
| Go | מטמון הבנייה של Go (<span dir="ltr">`~/Library/Caches/go-build`</span>), Playwright ל-Go (<span dir="ltr">`~/Library/Caches/ms-playwright-go`</span>) |
| Homebrew | ההורדות של Homebrew (<span dir="ltr">`~/Library/Caches/Homebrew`</span>) |
| קונטיינרים | המטמון של Colima (<span dir="ltr">`~/Library/Caches/colima`</span>), המטמון של Lima (<span dir="ltr">`~/Library/Caches/lima`</span>) |
| כללי | מטמון משותף של כלים (<span dir="ltr">`~/.cache`</span>), מטמונים אחרים (<span dir="ltr">`~/Library/Caches`</span>) |

בחלק מהם יש עבודה שלכם: שיחות, ארכיונים, סימולטורים, מכונות וירטואליות. הדף אומר על כל נתיב מה קורה אם מוחקים אותו.

### מה הוא לא מודד

- **כלי פיתוח** שהתקנתם: Xcode, Homebrew, שפות כמו Node ו-Rust, הרחבות של עורכים. הם לא מיועדים למחיקה.
- הגדרות, כניסות לחשבון, מסמכים, תמונות, וקוד המקור עם היסטוריית git שלו.
- <span dir="ltr">`~/Library/Containers`</span>, שבה אפליקציות מבודדות (גם Docker Desktop) שומרות את הנתונים שלהן.
- כלי חדש שלא מופיע ברשימה. מוסיפים את התיקייה שלו תחת **הגדרות**, או מצהירים עליו בקובץ.
- תיקיות שהוצאו תחת **הגדרות**, ותיקיות ש-macOS חוסם. הדף מציג כמה לא נקראו.

## הרשימות

בתוכנה עצמה אין שום רשימה: שני הכלים מחפשים את מה שכתוב בקבצים האלה, והדף מציג אותם כמו שהם, תחת "מה נסקר כאן".

| קובץ | מה יש בו |
|---|---|
| <span dir="ltr">[`places/0-if-deleted.json`](places/0-if-deleted.json)</span> | הערכים ש-<span dir="ltr">`if_deleted`</span> יכול לקבל, ומה כל אחד אומר |
| <span dir="ltr">[`places/0-kinds.json`](places/0-kinds.json)</span> | הסוגים שנתיב יכול לקבל |
| <span dir="ltr">[`places/0-not-measured.json`](places/0-not-measured.json)</span> | מה לא נמדד, כפי שמוצג בדף |
| <span dir="ltr">[`places/1-projects.json`](places/1-projects.json)</span> | איפה מחפשים פרויקטים, ואילו תיקיות בנייה נמדדות בתוכם |
| <span dir="ltr">[`places/2-tools.json`](places/2-tools.json)</span> | סביבת הכלים: המקומות והנתיבים שלה |
| <span dir="ltr">[`places/3-system.json`](places/3-system.json)</span> | סביבת המערכת: התיקיות המשותפות, והמקומות והנתיבים שבהן |
| <span dir="ltr">[`places/4-devrun.json`](places/4-devrun.json)</span> | עבור devrun: מה מותר לו להסיר, ועל אילו מטמונים הוא רק מדווח |

### סביבה, מקום, נתיב וסוג

| מילה | מה זה | לדוגמה |
|---|---|---|
| **סביבה** | איפה הקובץ נמצא: בפרויקט, בתיקייה של כלי, או בתיקייה שמשותפת לכל האפליקציות. כל סביבה היא קובץ | סביבת המערכת |
| **מקום** | כלי או נושא. זה שם, לא תיקייה | pip |
| **נתיב** | תיקייה או קובץ בדיסק. יש לו גודל, ואפשר למחוק אותו | <span dir="ltr">`~/Library/Caches/pip`</span> |
| **סוג** | התחום שהנתיב שייך אליו | Python |

לכל מקום יש נתיב אחד או יותר. הסוג, ומה קורה אחרי מחיקה, נאמרים תמיד על נתיב ולא על מקום.

<div dir="ltr">

```json
{
  "name": "npm",
  "path": "~/.npm",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "paths": [
    {"name": {"en": "Packages", "he": "חבילות"}, "path": "_cacache", "kind": "js", "if_deleted": "downloaded"},
    {"name": {"en": "Logs", "he": "יומנים"}, "path": "_logs", "kind": "js", "if_deleted": "lost"}
  ]
},
{
  "name": "pip",
  "path": "~/Library/Caches/pip",
  "description": {"en": "Downloaded packages", "he": "חבילות שהורדו"},
  "paths": [
    {"name": {"en": "Downloaded packages", "he": "חבילות שהורדו"}, "path": ".", "kind": "python", "if_deleted": "downloaded"}
  ]
},
{
  "name": "Next.js",
  "path": "{project}",
  "description": {"en": "Build output and cache", "he": "תוצרי בנייה ומטמון"},
  "paths": [
    {"name": {"en": "Build output and cache", "he": "תוצרי בנייה ומטמון"}, "path": ".next", "kind": "js", "if_deleted": "rebuilt"}
  ]
}
```

</div>

זה הפורמט היחיד, בכל הקבצים. ב**מקום**:

- <span dir="ltr">`name`</span>: השם שלו.
- <span dir="ltr">`path`</span>: איפה הנתיבים שלו נמצאים. <span dir="ltr">`{project}`</span> פירושו כל תיקייה בתוך פרויקט, בכל עומק.
- <span dir="ltr">`description`</span>: תיאור, מה הוא מכיל.
- <span dir="ltr">`paths`</span>: רשימת הנתיבים שלו, לפחות אחד.

ב**נתיב**, בתוך <span dir="ltr">`paths`</span>:

- <span dir="ltr">`path`</span>: שם אחד, מתחת ל-<span dir="ltr">`path`</span> של המקום. <span dir="ltr">`.`</span> פירושו התיקייה הזאת עצמה, ואז הוא היחיד ברשימה.
- <span dir="ltr">`name`</span>: מה זה. <span dir="ltr">`description`</span> הוא רשות, כשהשם לא מספיק.
- <span dir="ltr">`kind`</span>: ערך <span dir="ltr">`id`</span> מתוך <span dir="ltr">`0-kinds.json`</span>.
- <span dir="ltr">`if_deleted`</span>: מה קורה אם מוחקים אותו בעצמכם: <span dir="ltr">`rebuilt`</span> (נבנה מחדש), <span dir="ltr">`downloaded`</span> (יורד שוב), <span dir="ltr">`reinstall`</span> (צריך להתקין שוב), <span dir="ltr">`partly`</span> (חלק אובד), <span dir="ltr">`lost`</span> (אובד) או <span dir="ltr">`unknown`</span> (לא ידוע). זה מידע בלבד: diskwatch לא מוחק דבר, ו-devrun לא משתמש בשדה.
- <span dir="ltr">`item_names`</span>: רשות, מציג שמות קריאים למה שיש בה: <span dir="ltr">`xcode-projects`</span>, <span dir="ltr">`simulators`</span>, <span dir="ltr">`simulator-systems`</span> או <span dir="ltr">`claude-projects`</span>.

ובאופן כללי:

- טקסט יכול להיות פשוט, או באנגלית ובעברית כמו בדוגמה.
- בקובץ <span dir="ltr">`4-devrun.json`</span> יכולים להיות לנתיב גם <span dir="ltr">`keep`</span>, שמות שלעולם לא מוסרים, ו-<span dir="ltr">`remove_with`</span>.
- מצהירים רק על מה שמועמד למחיקה: המטמונים, השיחות, הגרסאות, המודלים והמכונות של כלי, ולא התוכנה או ההגדרות שלה.
- נתיב נמדד עם כל מה שבתוכו. אם גם נתיב שבתוכו מוצהר, הוא נספר בפני עצמו, ולא פעמיים.
- הסביבה נקבעת לפי הנתיב: בתוך אחת מ-<span dir="ltr">`shared_folders`</span> שבקובץ <span dir="ltr">`3-system.json`</span> זו סביבת המערכת, ובכל מקום אחר סביבת הכלים. נתיב בקובץ הלא נכון הוא שגיאה.
- <span dir="ltr">`*`</span> מותר רק בחלק האחרון של הנתיב. <span dir="ltr">`{uid}`</span> הוא מספר המשתמש במחשב, ו-<span dir="ltr">`{user_cache}`</span> היא התיקייה ש-macOS נותן לכל משתמש למטמונים. על קישורים מדלגים.

**כדי לשנות**, מעתיקים את הקובץ לתיקייה <span dir="ltr">`~/.config/devrun/places/`</span> ועורכים את העותק. הוא נקרא במקום המקור, ולכן <span dir="ltr">`git pull`</span> לא נוגע בו, אבל גם תוספות עתידיות במקור לא יגיעו אליו. השינוי מופיע בדף ברענון הבא, ונספר מהמדידה הבאה. אם יש טעות בקובץ, הדף מציג אותה עם שם הקובץ, ולא נמדד דבר עד שמתקנים.

**זהירות עם <span dir="ltr">`4-devrun.json`</span>**: הפקודה <span dir="ltr">`devrun clean`</span> מוחקת את מה שהרצה יצרה במקומות שתחת <span dir="ltr">`removable`</span>, ואת תיקיות הבנייה שהיא יצרה ו-git מתעלם מהן. מקום תחת <span dir="ltr">`removable`</span> חייב להיות בתוך <span dir="ltr">`~/Library`</span> או בתיקייה נסתרת.

התיקיות <span dir="ltr">`release`</span> ו-<span dir="ltr">`releases`</span> רשומות שם תחת <span dir="ltr">`never_remove`</span>: הן נמדדות, ו-devrun לעולם לא מסיר אותן.

כדי להוסיף או להסיר נתיב אחד, מספיק להשתמש בהגדרות.

## איך קוראים את הדף

בדף ארבעה טאבים: סקירה, ואחד לכל סביבה, עם הגודל שלה בכותרת. בסקירה יש גם סכום לכל סוג, מכל הסביבות יחד. בראש כל טאב של סביבה, "מה נסקר כאן" מציג את ההצהרות.

- הכלי קורא גדלים, לא את תוכן הקבצים. הקבצים היחידים שהוא פותח הם שני קבצים קטנים, שבהם Xcode רושם את הנתיב של פרויקט ואת השם של סימולטור.
- הרשימה מציגה מקומות: שם, נתיב ותיאור. לחיצה על מקום פותחת את הנתיבים שלו באותו פורמט, ושם גם הסוג ומה קורה אם מוחקים כל אחד. פרויקט נפתח באותה צורה, לתיקיות הבנייה שלו.
- גם חלק מהנתיבים נפתחים, למשל DerivedData לפרויקטים שלו והסימולטורים למכשירים.
- מה שקטן מ-100MB מקובץ בשורה אחת בסוף. מתחת ל-10MB מוצג רק השם.
- "מה גדל" מופיע אחרי המדידה היומית השנייה.
- קבצים שמשותפים לכמה תיקיות עלולים להיספר פעמיים, ולכן הסכומים משוערים.

## הגדרות

תחת **הגדרות** בדף בוחרים:

- **פרויקטים**: תיקיות הפרויקטים, כמה שרוצים, ותיקיות בתוכן שלא לכלול.
- **כלים ומערכת**: תיקיות להוסיף, כל אחת עם הסוג שלה, ונתיבים להסיר מהמדידה. הסרה של נתיב לא מוחקת דבר מהדיסק. מה שכבר מוצהר בתוך תיקייה שנוספה נספר בפני עצמו, ולא פעמיים.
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
