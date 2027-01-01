<div dir="rtl">

*[English](rulebook.md) · עברית*

# ספר ההוראות

מה הסקריפט מכניס לקטלוג. מהו פריט, ומה בכלל מותר להכניס, כתוב ב[עקרונות](principles.he.md).

diskwatch כותב את הדף הזה מתוך הקובץ <span dir="ltr">`instructions/1-instructions.json`</span>. כדי לשנות אותו: <span dir="ltr">`diskwatch add`</span> או <span dir="ltr">`diskwatch drop`</span>, עם <span dir="ltr">`--public`</span>.

## איך הסקריפט פועל

1. הוא עובר על ההוראות, הציבוריות ושלך.
2. הוא בודק אם הנתיב קיים במחשב הזה. אם לא, הוא ממשיך להוראה הבאה.
3. אם כן, הפריט נכנס לקטלוג עם השדות שכתובים כאן, כמו שהם.
4. מה שאין לו הוראה לא נכנס, ולא מוצג.

## 1. סביבת הפרויקטים

מה שנוצר בתוך תיקיות הפרויקטים: תיקיות בנייה, בכל עומק. לא קוד המקור. {project} הוא כל תיקייה בתוך פרויקט.

### תוצרי בנייה

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/build`</span> | תוצרי בנייה | לא ידוע | לא ידוע | שם מקובל לתוצרי בנייה. כדאי לבדוק קודם מה בפנים |
| <span dir="ltr">`{project}/dist`</span> | תוצרי בנייה | לא ידוע | לא ידוע | שם מקובל לתוצרי בנייה. כדאי לבדוק קודם מה בפנים |
| <span dir="ltr">`{project}/out`</span> | תוצרי בנייה | לא ידוע | לא ידוע | שם מקובל לתוצרי בנייה. כדאי לבדוק קודם מה בפנים |

### Cloudflare Wrangler

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/.wrangler`</span> | מטמון בנייה ומסדי נתונים מקומיים | Cloudflare Wrangler | חלק אובד | המטמון נוצר שוב, מסדי הנתונים המקומיים לבדיקות לא |

### CocoaPods

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/Pods`</span> | חבילות שהורדו | CocoaPods | יורד שוב | מותקן מחדש לפי Podfile |

### Dart ו-Flutter

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/.dart_tool`</span> | מטמון בנייה | Dart ו-Flutter | נבנה מחדש | נוצר שוב בבנייה הבאה |

### Gradle

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/.gradle`</span> | מטמון בנייה | Gradle | נבנה מחדש | נשמר רק כדי שהבניות יהיו מהירות |

### חבילות JavaScript

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/node_modules`</span> | חבילות שהורדו | מנהלי חבילות JavaScript | יורד שוב | מותקן מחדש לפי package.json של הפרויקט |

### Next.js

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/.next`</span> | תוצרי בנייה ומטמון | Next.js | נבנה מחדש | נוצר שוב בבנייה הבאה |

### pytest

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/.pytest_cache`</span> | מטמון | pytest | נבנה מחדש | נוצר שוב בהרצה הבאה של הבדיקות |

### Python

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/.venv`</span> | סביבה וירטואלית והחבילות שלה | Python | יורד שוב | נוצרת שוב, והחבילות מותקנות לפי הרשימה של הפרויקט |
| <span dir="ltr">`{project}/__pycache__`</span> | Python מהודר | Python | נבנה מחדש | נוצר שוב בהרצה הבאה של הקוד |
| <span dir="ltr">`{project}/venv`</span> | סביבה וירטואלית והחבילות שלה | Python | יורד שוב | נוצרת שוב, והחבילות מותקנות לפי הרשימה של הפרויקט |

### גרסאות להפצה

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/release`</span> | גרסאות שהוכנו להפצה | לא ידוע | לא ידוע | גרסאות ישנות מצטברות. אולי יש כאן גרסאות שפרסמת |

### בניות Rust ו-Java

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/target`</span> | קוד מהודר | Rust או Java | נבנה מחדש | מהודר מקוד המקור, וגדל בכל בנייה |

### Swift

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/.build`</span> | קוד מהודר וחבילות | Swift Package Manager | נבנה מחדש | מהודר מקוד המקור, עם חבילות שיורדות שוב |

### Tauri

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/gen/apple/Externals`</span> | קוד Rust מהודר ל-iOS | Tauri | נבנה מחדש | מהודר מקוד המקור בכל בנייה ל-iOS |

### כלי בדיקה

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/coverage`</span> | דוחות כיסוי | לא ידוע | נבנה מחדש | נוצר שוב בהרצה הבאה של הבדיקות |

### Turborepo

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/.turbo`</span> | מטמון בנייה | Turborepo | נבנה מחדש | תוצאות של בניות קודמות, שנשמרות רק כדי לחסוך זמן |

### Xcode

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{project}/DerivedData`</span> | קוד מהודר ואינדקסים | Xcode | נבנה מחדש | מהודר מקוד המקור |

## 2. סביבת הכלים

מה שכל כלי שומר בתיקייה משלו, ואפשר למחוק. התוכנות עצמן לא נמדדות.

### אמולטורים של Android

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.android/avd`</span> | אמולטורים | אמולטורים של Android | אובד | כל אמולטור שומר דיסק שלם, גם אם לא משתמשים בו |
| <span dir="ltr">`~/.android/cache`</span> | מטמון | אמולטורים של Android | נבנה מחדש | הכלים ממלאים אותו שוב |

### Android SDK

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Android/sdk/build-tools`</span> | כלי בנייה | Android SDK | יורד שוב | גרסאות ישנות נשארות ליד החדשות |
| <span dir="ltr">`~/Library/Android/sdk/ndk`</span> | NDK | Android SDK | יורד שוב | מהדרים לקוד native. גרסאות ישנות נשארות |
| <span dir="ltr">`~/Library/Android/sdk/platforms`</span> | פלטפורמות | Android SDK | יורד שוב | אחד לכל גרסת Android, והישנות נשארות |
| <span dir="ltr">`~/Library/Android/sdk/sources`</span> | קוד המקור של Android | Android SDK | יורד שוב | קוד המקור של Android, לקריאה בלבד |
| <span dir="ltr">`~/Library/Android/sdk/system-images`</span> | מערכות לאמולטור | Android SDK | יורד שוב | גרסאות Android לאמולטורים, והישנות נשארות |

### Antigravity

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Application Support/Antigravity/Cache`</span> | מטמון | Antigravity | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity/CachedConfigurations`</span> | מטמון תצורות | Antigravity | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity/CachedData`</span> | קוד העורך | Antigravity | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity/CachedExtensionVSIXs`</span> | הרחבות שהורדו | Antigravity | יורד שוב | קובצי התקנה של הרחבות שכבר מותקנות |
| <span dir="ltr">`~/Library/Application Support/Antigravity/CachedProfilesData`</span> | מטמון פרופילים | Antigravity | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity/Code Cache`</span> | מטמון קוד | Antigravity | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity/logs`</span> | יומנים | Antigravity | אובד | רישום של עבודה קודמת, לא נדרש |

### הגיבוי של Antigravity

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.gemini/antigravity-backup/brain`</span> | קובצי עבודה | Antigravity | אובד | קבצים שנוצרו בשיחות ישנות מצטברים |
| <span dir="ltr">`~/.gemini/antigravity-backup/browser_recordings`</span> | הקלטות דפדפן | Antigravity | אובד | הקלטות של הדפדפן משיחות ישנות מצטברות |
| <span dir="ltr">`~/.gemini/antigravity-backup/conversations`</span> | שיחות | Antigravity | אובד | גדל בכל שיחה, והכלי עובד גם בלי הישנות |

### שיחות של Antigravity CLI

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.gemini/antigravity-cli/brain`</span> | קובצי עבודה | Antigravity CLI | אובד | קבצים שנוצרו בשיחות ישנות מצטברים |
| <span dir="ltr">`~/.gemini/antigravity-cli/browser_recordings`</span> | הקלטות דפדפן | Antigravity CLI | אובד | הקלטות של הדפדפן משיחות ישנות מצטברות |
| <span dir="ltr">`~/.gemini/antigravity-cli/conversations`</span> | שיחות | Antigravity CLI | אובד | גדל בכל שיחה, והכלי עובד גם בלי הישנות |

### שיחות של Antigravity

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.gemini/antigravity/brain`</span> | קובצי עבודה | Antigravity | אובד | קבצים שנוצרו בשיחות ישנות מצטברים |
| <span dir="ltr">`~/.gemini/antigravity/browser_recordings`</span> | הקלטות דפדפן | Antigravity | אובד | הקלטות של הדפדפן משיחות ישנות מצטברות |
| <span dir="ltr">`~/.gemini/antigravity/conversations`</span> | שיחות | Antigravity | אובד | גדל בכל שיחה, והכלי עובד גם בלי הישנות |

### Antigravity IDE

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Application Support/Antigravity IDE/Cache`</span> | מטמון | Antigravity IDE | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity IDE/CachedConfigurations`</span> | מטמון תצורות | Antigravity IDE | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity IDE/CachedData`</span> | קוד העורך | Antigravity IDE | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity IDE/CachedExtensionVSIXs`</span> | הרחבות שהורדו | Antigravity IDE | יורד שוב | קובצי התקנה של הרחבות שכבר מותקנות |
| <span dir="ltr">`~/Library/Application Support/Antigravity IDE/CachedProfilesData`</span> | מטמון פרופילים | Antigravity IDE | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity IDE/Code Cache`</span> | מטמון קוד | Antigravity IDE | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Antigravity IDE/logs`</span> | יומנים | Antigravity IDE | אובד | רישום של עבודה קודמת, לא נדרש |

### שיחות של Antigravity IDE

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.gemini/antigravity-ide/brain`</span> | קובצי עבודה | Antigravity IDE | אובד | קבצים שנוצרו בשיחות ישנות מצטברים |
| <span dir="ltr">`~/.gemini/antigravity-ide/browser_recordings`</span> | הקלטות דפדפן | Antigravity IDE | אובד | הקלטות של הדפדפן משיחות ישנות מצטברות |
| <span dir="ltr">`~/.gemini/antigravity-ide/conversations`</span> | שיחות | Antigravity IDE | אובד | גדל בכל שיחה, והכלי עובד גם בלי הישנות |

### Bun

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.bun/install/cache`</span> | חבילות | Bun | יורד שוב | עותקים של חבילות מהאינטרנט |

### Cargo

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cargo/git`</span> | חבילות מ-git | Cargo | יורד שוב | עותקים של חבילות מהאינטרנט |
| <span dir="ltr">`~/.cargo/registry`</span> | חבילות | Cargo | יורד שוב | עותקים של חבילות מהאינטרנט |

### Claude Code

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.claude/debug`</span> | יומני ניפוי | Claude Code | אובד | רישום של שיחות קודמות, לא נדרש לעבודה |
| <span dir="ltr">`~/.claude/file-history`</span> | היסטוריית קבצים | Claude Code | אובד | עותקים של קבצים לפני עריכה, שנשמרים כדי לבטל שינויים ישנים |
| <span dir="ltr">`~/.claude/projects`</span> | שיחות | Claude Code | אובד | גדל בכל שיחה, והכלי עובד גם בלי הישנות |

### אפליקציית Claude

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Application Support/Claude/Cache`</span> | מטמון | אפליקציית Claude | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Claude/Cache.noindex`</span> | מטמון ללא אינדוקס | אפליקציית Claude | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Claude/claude-code-sessions`</span> | רישומי שיחות | אפליקציית Claude | אובד | רישומים של שיחות ישנות מצטברים |
| <span dir="ltr">`~/Library/Application Support/Claude/Code Cache`</span> | מטמון קוד | אפליקציית Claude | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Claude/local-agent-mode-sessions`</span> | שיחות Cowork | אפליקציית Claude | אובד | שיחות ישנות מצטברות |
| <span dir="ltr">`~/Library/Application Support/Claude/scratch-workspaces`</span> | שיחות בלי תיקייה | אפליקציית Claude | אובד | כאן מצטברים קבצים משיחות שאין להן תיקיית פרויקט |
| <span dir="ltr">`~/Library/Application Support/Claude/simulator-builds`</span> | בניות לסימולטור | אפליקציית Claude | לא ידוע | אפליקציות שנבנו לסימולטור של iOS. כדאי לבדוק קודם מה בפנים |
| <span dir="ltr">`~/Library/Application Support/Claude/vm_bundles`</span> | מכונה וירטואלית | אפליקציית Claude | יורד שוב | המכונה ש-Cowork רץ בה. יורדת שוב כשצריך |

### Codex

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.codex/.tmp`</span> | קבצים זמניים | Codex | נבנה מחדש | קבצים זמניים של הכלי |
| <span dir="ltr">`~/.codex/cache`</span> | מטמון | Codex | נבנה מחדש | הכלי ממלא אותו שוב |
| <span dir="ltr">`~/.codex/sessions`</span> | שיחות | Codex | אובד | גדל בכל שיחה, והכלי עובד גם בלי הישנות |

### אפליקציית Codex

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Application Support/Codex/Cache`</span> | מטמון | אפליקציית Codex | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Codex/Code Cache`</span> | מטמון קוד | אפליקציית Codex | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Codex/logs`</span> | יומנים | אפליקציית Codex | אובד | רישום של עבודה קודמת, לא נדרש |

### Colima

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.colima/_lima`</span> | מכונות וירטואליות | Colima | אובד | הדיסקים של המכונות, עם images ו-containers שמצטברים |

### Cursor

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Application Support/Cursor/Cache`</span> | מטמון | Cursor | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Cursor/CachedConfigurations`</span> | מטמון תצורות | Cursor | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Cursor/CachedData`</span> | קוד העורך | Cursor | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Cursor/CachedExtensionVSIXs`</span> | הרחבות שהורדו | Cursor | יורד שוב | קובצי התקנה של הרחבות שכבר מותקנות |
| <span dir="ltr">`~/Library/Application Support/Cursor/CachedProfilesData`</span> | מטמון פרופילים | Cursor | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Cursor/Code Cache`</span> | מטמון קוד | Cursor | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Cursor/logs`</span> | יומנים | Cursor | אובד | רישום של עבודה קודמת, לא נדרש |

### הניתוח של Dart

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.dartServer`</span> | מטמון ניתוח | Dart ו-Flutter | נבנה מחדש | נוצר שוב כשפותחים פרויקט |

### Expo

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.expo/expo-go`</span> | Expo Go | Expo | יורד שוב | אפליקציה שיורדת שוב כשצריך |
| <span dir="ltr">`~/.expo/ios-simulator-app-cache`</span> | האפליקציה לסימולטורים | Expo | יורד שוב | אפליקציה שיורדת שוב כשצריך |
| <span dir="ltr">`~/.expo/versions-cache`</span> | גרסאות | Expo | יורד שוב | רשימה שיורדת שוב כשצריך |

### Gemini CLI

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.gemini/tmp`</span> | שיחות | Gemini CLI | אובד | שיחות ישנות וקבצים זמניים מצטברים |

### Go

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/go/pkg`</span> | חבילות | Go | יורד שוב | עותקים של חבילות מהאינטרנט |

### Gradle

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.gradle/caches`</span> | מטמונים | Gradle | יורד שוב | חבילות שהורדו ותוצאות של בניות קודמות |
| <span dir="ltr">`~/.gradle/daemon`</span> | יומני תהליך הרקע | Gradle | אובד | רישום של בניות קודמות, לא נדרש לעבודה |
| <span dir="ltr">`~/.gradle/wrapper`</span> | גרסאות Gradle | Gradle | יורד שוב | גרסת Gradle לכל פרויקט שביקש אחת. הישנות נשארות |

### Lima

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.lima`</span> | דיסקים של מכונות וירטואליות | Lima | אובד | הדיסקים של המכונות, עם כל מה שהותקן בהן |

### LM Studio

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.lmstudio/extensions`</span> | מנועים ותוספים | LM Studio | יורד שוב | תוכנות שמריצות את המודלים. גרסאות ישנות נשארות אחרי עדכון |
| <span dir="ltr">`~/.lmstudio/models`</span> | מודלים | LM Studio | יורד שוב | כל מודל אפשר להוריד שוב |

### Maven

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.m2/repository`</span> | חבילות | Maven | יורד שוב | עותקים של חבילות מהאינטרנט |

### npm

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.npm/_cacache`</span> | חבילות | npm | יורד שוב | עותקים של חבילות מהאינטרנט |
| <span dir="ltr">`~/.npm/_logs`</span> | יומנים | npm | אובד | רישום של הרצות קודמות, לא נדרש לעבודה |
| <span dir="ltr">`~/.npm/_npx`</span> | npx | npm | יורד שוב | כאן נשארות תוכנות שהורצו פעם עם npx |

### NuGet

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.nuget/packages`</span> | חבילות | NuGet | יורד שוב | עותקים של חבילות מהאינטרנט |

### Ollama

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.ollama/models`</span> | מודלים | Ollama | יורד שוב | כל מודל אפשר להוריד שוב |

### אפליקציית OpenCode

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Application Support/ai.opencode.desktop/Cache`</span> | מטמון | אפליקציית OpenCode | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/ai.opencode.desktop/Code Cache`</span> | מטמון קוד | אפליקציית OpenCode | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/ai.opencode.desktop/logs`</span> | יומנים | אפליקציית OpenCode | אובד | רישום של עבודה קודמת, לא נדרש |

### pkg

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.pkg-cache`</span> | גרסאות Node לאריזה | pkg | יורד שוב | גרסאות Node שיורדות שוב כשאורזים |

### PlatformIO

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.platformio/.cache`</span> | מטמון | PlatformIO | יורד שוב | יורד שוב כשצריך |
| <span dir="ltr">`~/.platformio/packages`</span> | חבילות | PlatformIO | יורד שוב | מהדרים וספריות שיורדים שוב בבנייה |

### pnpm

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/pnpm/store`</span> | חבילות | pnpm | יורד שוב | עותקים של חבילות מהאינטרנט, שמשותפים לכל הפרויקטים |

### pub

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.pub-cache/hosted`</span> | חבילות | pub | יורד שוב | עותקים של חבילות מהאינטרנט |

### מטמוני המערכת של הסימולטורים

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`/Library/Developer/CoreSimulator/Caches`</span> | מטמונים | הסימולטורים של Apple | נבנה מחדש | נוצר שוב לכל גרסת iOS מותקנת |

### מערכות לסימולטור

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`/System/Library/AssetsV2/com_apple_MobileAsset_appleTVOSSimulatorRuntime`</span> | tvOS | הסימולטורים של Apple | יורד שוב | גרסאות ישנות נשארות. מוחקים עם: xcrun simctl runtime delete |
| <span dir="ltr">`/System/Library/AssetsV2/com_apple_MobileAsset_iOSSimulatorRuntime`</span> | iOS | הסימולטורים של Apple | יורד שוב | גרסאות ישנות נשארות. מוחקים עם: xcrun simctl runtime delete |
| <span dir="ltr">`/System/Library/AssetsV2/com_apple_MobileAsset_watchOSSimulatorRuntime`</span> | watchOS | הסימולטורים של Apple | יורד שוב | גרסאות ישנות נשארות. מוחקים עם: xcrun simctl runtime delete |
| <span dir="ltr">`/System/Library/AssetsV2/com_apple_MobileAsset_xrOSSimulatorRuntime`</span> | visionOS | הסימולטורים של Apple | יורד שוב | גרסאות ישנות נשארות. מוחקים עם: xcrun simctl runtime delete |

### סימולטורים

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Developer/CoreSimulator/Caches`</span> | מטמונים | הסימולטורים של Apple | נבנה מחדש | הסימולטורים ממלאים אותו שוב |
| <span dir="ltr">`~/Library/Developer/CoreSimulator/Devices`</span> | מכשירים | הסימולטורים של Apple | אובד | כל מכשיר מדומה שומר אפליקציות ונתונים משלו, גם אם לא משתמשים בו |

### Visual Studio Code

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Application Support/Code/Cache`</span> | מטמון | Visual Studio Code | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Code/CachedConfigurations`</span> | מטמון תצורות | Visual Studio Code | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Code/CachedData`</span> | קוד העורך | Visual Studio Code | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Code/CachedExtensionVSIXs`</span> | הרחבות שהורדו | Visual Studio Code | יורד שוב | קובצי התקנה של הרחבות שכבר מותקנות |
| <span dir="ltr">`~/Library/Application Support/Code/CachedProfilesData`</span> | מטמון פרופילים | Visual Studio Code | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Code/Code Cache`</span> | מטמון קוד | Visual Studio Code | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Application Support/Code/logs`</span> | יומנים | Visual Studio Code | אובד | רישום של עבודה קודמת, לא נדרש |

### Xcode

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Developer/Xcode/Archives`</span> | ארכיונים | Xcode | אובד | גרסאות שנארזו להפצה. הישנות מצטברות |
| <span dir="ltr">`~/Library/Developer/Xcode/DerivedData`</span> | DerivedData | Xcode | נבנה מחדש | קוד מהודר ואינדקסים של כל פרויקט שנפתח |
| <span dir="ltr">`~/Library/Developer/Xcode/DocumentationCache`</span> | תיעוד | Xcode | יורד שוב | תיעוד שיורד שוב |
| <span dir="ltr">`~/Library/Developer/Xcode/DocumentationIndex`</span> | אינדקס התיעוד | Xcode | נבנה מחדש | נוצר שוב מהתיעוד |
| <span dir="ltr">`~/Library/Developer/Xcode/iOS DeviceSupport`</span> | תמיכה במכשירים, iOS | Xcode | נבנה מחדש | נוצר לכל גרסת מערכת של מכשיר שחובר, והישנות נשארות |
| <span dir="ltr">`~/Library/Developer/Xcode/tvOS DeviceSupport`</span> | תמיכה במכשירים, tvOS | Xcode | נבנה מחדש | נוצר לכל גרסת מערכת של מכשיר שחובר, והישנות נשארות |
| <span dir="ltr">`~/Library/Developer/Xcode/visionOS DeviceSupport`</span> | תמיכה במכשירים, visionOS | Xcode | נבנה מחדש | נוצר לכל גרסת מערכת של מכשיר שחובר, והישנות נשארות |
| <span dir="ltr">`~/Library/Developer/Xcode/watchOS DeviceSupport`</span> | תמיכה במכשירים, watchOS | Xcode | נבנה מחדש | נוצר לכל גרסת מערכת של מכשיר שחובר, והישנות נשארות |

### בדיקות והורדות של Xcode

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Developer/DVTDownloads`</span> | הורדות | Xcode | יורד שוב | מה ש-Xcode הוריד, ויכול להוריד שוב |
| <span dir="ltr">`~/Library/Developer/XCTestDevices`</span> | מכשירי בדיקה | Xcode | נבנה מחדש | סימולטורים שנוצרים לבדיקות מקבילות |

### Yarn

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.yarn/berry/cache`</span> | חבילות | Yarn | יורד שוב | עותקים של חבילות מהאינטרנט |

## 3. סביבת המערכת

מה שהעבודה השאירה בתיקיות שמשותפות לכל האפליקציות: מטמונים, יומנים וקבצים זמניים.

### Antigravity

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/antigravity-updater`</span> | עדכונים שהורדו | Antigravity | יורד שוב | עדכונים שהורדו, ונשארים אחרי ההתקנה |
| <span dir="ltr">`~/Library/Caches/com.google.antigravity`</span> | מטמון | Antigravity | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |

### cargo-xwin

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/cargo-xwin`</span> | SDK של Windows לבנייה | cargo-xwin | יורד שוב | יורד שוב כשבונים ל-Windows |

### Chroma

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/chroma/onnx_models`</span> | מודלים שהורדו | Chroma | יורד שוב | יורד שוב כשצריך |

### המהדר Clang

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`{user_cache}/clang`</span> | מטמון מודולים | Clang | נבנה מחדש | נוצר שוב בבנייה הבאה |

### Claude Code

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/claude-cli-nodejs`</span> | מטמון ויומנים | Claude Code | חלק אובד | המטמון נוצר שוב, היומנים לא |

### קבצים זמניים של Claude Code

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`/private/tmp/claude-{uid}`</span> | קבצים זמניים של שיחות | Claude Code | אובד | מה ששיחות משאירות אחריהן, גם תוצרי בנייה, עד ההפעלה מחדש הבאה |

### אפליקציית Claude

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/com.anthropic.claudefordesktop`</span> | מטמון | אפליקציית Claude | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |
| <span dir="ltr">`~/Library/Caches/com.anthropic.claudefordesktop.ShipIt`</span> | עדכונים שהורדו | אפליקציית Claude | יורד שוב | עדכונים שהורדו, ונשארים אחרי ההתקנה |

### היומנים של אפליקציית Claude

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Logs/Claude`</span> | יומנים | אפליקציית Claude | אובד | רישום של עבודה קודמת, לא נדרש |

### Cloudflare Wrangler

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/.wrangler`</span> | דפדפן שהורד | Cloudflare Wrangler | יורד שוב | יורד שוב כשצריך |

### CocoaPods

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/CocoaPods`</span> | חבילות שהורדו | CocoaPods | יורד שוב | עותקים של חבילות מהאינטרנט |

### Codex

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/codex-runtimes`</span> | סביבות הרצה שהורדו | Codex | יורד שוב | יורד שוב כשצריך |

### אפליקציית Codex

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/Codex`</span> | מטמון | אפליקציית Codex | נבנה מחדש | האפליקציה ממלאת אותו שוב תוך כדי עבודה |

### Colima

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/colima`</span> | תמונות שהורדו | Colima | יורד שוב | קובצי image שנשארים אחרי יצירת המכונה |

### Corepack

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/node/corepack`</span> | מנהלי חבילות שהורדו | Corepack | יורד שוב | גרסאות של מנהלי חבילות שיורדות שוב |

### DotSlash

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/dotslash`</span> | תוכנות שהורדו | DotSlash | יורד שוב | יורד שוב כשצריך |

### Electron

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/electron`</span> | גרסאות שהורדו | Electron | יורד שוב | גרסה לכל פרויקט שביקש אחת. הישנות נשארות |

### Go

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/go-build`</span> | קוד מהודר | Go | נבנה מחדש | נוצר שוב בבנייה הבאה |

### Homebrew

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/Homebrew`</span> | חבילות שהורדו | Homebrew | יורד שוב | קובצי התקנה שנשארים אחרי ההתקנה |

### Hugging Face

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/huggingface/hub`</span> | מודלים | Hugging Face | יורד שוב | כל מודל אפשר להוריד שוב |
| <span dir="ltr">`~/.cache/huggingface/xet`</span> | מטמון הורדות | Hugging Face | יורד שוב | חלקים של קבצים שנשמרים כדי להאיץ הורדות |

### Lima

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/lima`</span> | תמונות שהורדו | Lima | יורד שוב | קובצי image שנשארים אחרי יצירת המכונה |

### node-gyp

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/node-gyp`</span> | קובצי Node לבניית מודולים | node-gyp | יורד שוב | יורד שוב כשבונים מודול native |

### OpenCode

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/opencode`</span> | תוכנות וחבילות שהורדו | OpenCode | יורד שוב | יורד שוב כשצריך |

### אפליקציית OpenCode

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/@opencode-aidesktop-updater`</span> | עדכונים שהורדו, אפליקציה קודמת | אפליקציית OpenCode | יורד שוב | עדכונים שהורדו, ונשארים אחרי ההתקנה |
| <span dir="ltr">`~/Library/Caches/@opencodedesktop-updater`</span> | עדכונים שהורדו | אפליקציית OpenCode | יורד שוב | עדכונים שהורדו, ונשארים אחרי ההתקנה |

### pip

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/pip`</span> | חבילות שהורדו | pip | יורד שוב | עותקים של חבילות מהאינטרנט |

### Playwright

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/ms-playwright`</span> | דפדפני בדיקה | Playwright | יורד שוב | דפדפנים לבדיקות. גרסאות ישנות נשארות אחרי עדכון |
| <span dir="ltr">`~/Library/Caches/ms-playwright-go`</span> | מנהל התקן לבדיקות ב-Go | Playwright | יורד שוב | יורד שוב כשצריך |

### pnpm

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/pnpm`</span> | מטמון | pnpm | יורד שוב | יורד שוב כשצריך |

### pre-commit

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/pre-commit`</span> | בדיקות שהורדו | pre-commit | יורד שוב | מותקן שוב ב-commit הבא |

### Puppeteer

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/puppeteer`</span> | דפדפנים לבדיקות | Puppeteer | יורד שוב | דפדפנים לבדיקות. גרסאות ישנות נשארות אחרי עדכון |

### Sparkle

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/Sparkle_generate_appcast`</span> | גרסאות שחולצו בהכנת עדכונים | Sparkle | נבנה מחדש | גרסאות שנפרסו כשהוכן עדכון, ונשארו |

### Swift Package Manager

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/org.swift.swiftpm`</span> | חבילות שהורדו | Swift Package Manager | יורד שוב | עותקים של חבילות מהאינטרנט |

### TypeScript

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/typescript`</span> | הגדרות טיפוסים שהורדו | TypeScript | יורד שוב | יורד שוב כשצריך |

### uv

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/uv`</span> | חבילות וכלים שהורדו | uv | יורד שוב | עותקים של חבילות מהאינטרנט |

### Whisper

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/.cache/whisper`</span> | מודלים שהורדו | Whisper | יורד שוב | כל מודל אפשר להוריד שוב |

### Yarn

| אם קיים | שם | כלי | אם מוחקים | למה נכנס |
| --- | --- | --- | --- | --- |
| <span dir="ltr">`~/Library/Caches/Yarn`</span> | חבילות שהורדו | Yarn | יורד שוב | עותקים של חבילות מהאינטרנט |

## מה לעולם לא נכנס

| נתיב | למה |
| --- | --- |
| <span dir="ltr">`~/.Trash`</span> | לא שייך לפיתוח |
| <span dir="ltr">`~/Library/Application Support/CloudDocs`</span> | לא שייך לפיתוח |
| <span dir="ltr">`~/Library/Application Support/FileProvider`</span> | לא שייך לפיתוח |
| <span dir="ltr">`~/Library/Application Support/MobileSync`</span> | לא שייך לפיתוח |
| <span dir="ltr">`~/Library/Application Support/Google`</span> | לא שייך לפיתוח |
| <span dir="ltr">`~/Library/Application Support/AddressBook`</span> | לא שייך לפיתוח |
| <span dir="ltr">`~/.ssh`</span> | מפתחות וכניסות לחשבון |
| <span dir="ltr">`~/.gnupg`</span> | מפתחות וכניסות לחשבון |
| <span dir="ltr">`~/.gemini/antigravity-browser-profile`</span> | מפתחות וכניסות לחשבון |
| <span dir="ltr">`~/.rustup`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.nvm`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.pyenv`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.local/share/claude`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.local/share/uv`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.vscode`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.cursor`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.antigravity`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.antigravity-ide`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/Library/Application Support/pipx`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.local/bin`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/.gemini/bin`</span> | תוכנות מותקנות |
| <span dir="ltr">`~/Library/Application Support/Claude/Partitions`</span> | מפתחות וכניסות לחשבון |
| <span dir="ltr">`~/Library/Application Support/Antigravity/Partitions`</span> | מפתחות וכניסות לחשבון |
| <span dir="ltr">`~/Library/Caches/Google`</span> | לא שייך לפיתוח |
| <span dir="ltr">`~/Library/Caches/GeoServices`</span> | לא שייך לפיתוח |
| <span dir="ltr">`~/Library/Caches/CloudKit`</span> | לא שייך לפיתוח |

</div>
