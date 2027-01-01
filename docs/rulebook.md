*English · [עברית](rulebook.he.md)*

# The rulebook

What the script puts in the catalog. What an item is, and what may enter at all, is in [the principles](principles.md).

diskwatch writes this page from `instructions/1-instructions.json`. To change it: `diskwatch add` or `diskwatch drop`, with `--public`.

## How the script works

1. It goes over the instructions, the public ones and yours.
2. It checks whether the path is on this computer. If not, it goes on to the next one.
3. If it is, the item enters the catalog with the fields written here, as they are.
4. What has no instruction does not enter, and is not shown.

## 1. Projects

What was created inside your projects folders: build folders, at any depth. Not the source code. {project} is any folder inside a project.

### Build output

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/build` | Build output | Not known | Not known | A common name for build output. Look inside first |
| `{project}/dist` | Build output | Not known | Not known | A common name for build output. Look inside first |
| `{project}/out` | Build output | Not known | Not known | A common name for build output. Look inside first |

### Cloudflare Wrangler

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/.wrangler` | Build cache and local databases | Cloudflare Wrangler | Partly lost | The cache is made again, the local test databases are not |

### CocoaPods

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/Pods` | Downloaded packages | CocoaPods | Downloaded again | Installed again from the Podfile |

### Dart and Flutter

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/.dart_tool` | Build cache | Dart and Flutter | Rebuilt | Made again by the next build |

### Gradle

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/.gradle` | Build cache | Gradle | Rebuilt | Kept only to make builds faster |

### JavaScript packages

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/node_modules` | Downloaded packages | JavaScript package managers | Downloaded again | Installed again from the project's package.json |

### Next.js

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/.next` | Build output and cache | Next.js | Rebuilt | Made again by the next build |

### pytest

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/.pytest_cache` | Cache | pytest | Rebuilt | Made again by the next test run |

### Python

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/.venv` | Virtual environment with its packages | Python | Downloaded again | Created again, and its packages install from the project's list |
| `{project}/__pycache__` | Compiled Python | Python | Rebuilt | Made again the next time the code runs |
| `{project}/venv` | Virtual environment with its packages | Python | Downloaded again | Created again, and its packages install from the project's list |

### Release versions

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/release` | Versions prepared for release | Not known | Not known | Old versions pile up. It may hold versions you published |

### Rust and Java builds

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/target` | Compiled code | Rust or Java | Rebuilt | Compiled from the source code, and grows with every build |

### Swift

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/.build` | Compiled code and packages | Swift Package Manager | Rebuilt | Compiled from the source code, with packages that download again |

### Tauri

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/gen/apple/Externals` | Compiled Rust code for iOS | Tauri | Rebuilt | Compiled from the source code for every iOS build |

### Test tools

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/coverage` | Coverage reports | Not known | Rebuilt | Made again by the next test run |

### Turborepo

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/.turbo` | Build cache | Turborepo | Rebuilt | Results of past builds, kept only to save time |

### Xcode

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{project}/DerivedData` | Compiled code and indexes | Xcode | Rebuilt | Compiled from the source code |

## 2. Tools

What each tool keeps in a folder of its own, and can be deleted. The programs themselves are not measured.

### Android emulators

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.android/avd` | Emulators | Android emulators | Lost | Each emulator keeps a whole disk, used or not |
| `~/.android/cache` | Cache | Android emulators | Rebuilt | The tools fill it again |

### Android SDK

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Android/sdk/build-tools` | Build tools | Android SDK | Downloaded again | Old versions stay next to new ones |
| `~/Library/Android/sdk/ndk` | NDK | Android SDK | Downloaded again | Compilers for native code. Old versions stay |
| `~/Library/Android/sdk/platforms` | Platforms | Android SDK | Downloaded again | One for each Android version, and old ones stay |
| `~/Library/Android/sdk/sources` | Sources | Android SDK | Downloaded again | Source code of Android, for reading only |
| `~/Library/Android/sdk/system-images` | Emulator systems | Android SDK | Downloaded again | Versions of Android for the emulators, and old ones stay |

### Antigravity

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Application Support/Antigravity/Cache` | Cache | Antigravity | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity/CachedConfigurations` | Configurations cache | Antigravity | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity/CachedData` | Editor code | Antigravity | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity/CachedExtensionVSIXs` | Downloaded extensions | Antigravity | Downloaded again | Installers of extensions that are installed already |
| `~/Library/Application Support/Antigravity/CachedProfilesData` | Profiles cache | Antigravity | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity/Code Cache` | Code cache | Antigravity | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity/logs` | Logs | Antigravity | Lost | Records of past work, not needed |

### Antigravity backup

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.gemini/antigravity-backup/brain` | Work files | Antigravity | Lost | Files made in old conversations pile up |
| `~/.gemini/antigravity-backup/browser_recordings` | Browser recordings | Antigravity | Lost | Recordings of the browser in old conversations pile up |
| `~/.gemini/antigravity-backup/conversations` | Conversations | Antigravity | Lost | Grows with every conversation, and the tool works without the old ones |

### Antigravity CLI conversations

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.gemini/antigravity-cli/brain` | Work files | Antigravity CLI | Lost | Files made in old conversations pile up |
| `~/.gemini/antigravity-cli/browser_recordings` | Browser recordings | Antigravity CLI | Lost | Recordings of the browser in old conversations pile up |
| `~/.gemini/antigravity-cli/conversations` | Conversations | Antigravity CLI | Lost | Grows with every conversation, and the tool works without the old ones |

### Antigravity conversations

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.gemini/antigravity/brain` | Work files | Antigravity | Lost | Files made in old conversations pile up |
| `~/.gemini/antigravity/browser_recordings` | Browser recordings | Antigravity | Lost | Recordings of the browser in old conversations pile up |
| `~/.gemini/antigravity/conversations` | Conversations | Antigravity | Lost | Grows with every conversation, and the tool works without the old ones |

### Antigravity IDE

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Application Support/Antigravity IDE/Cache` | Cache | Antigravity IDE | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity IDE/CachedConfigurations` | Configurations cache | Antigravity IDE | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity IDE/CachedData` | Editor code | Antigravity IDE | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity IDE/CachedExtensionVSIXs` | Downloaded extensions | Antigravity IDE | Downloaded again | Installers of extensions that are installed already |
| `~/Library/Application Support/Antigravity IDE/CachedProfilesData` | Profiles cache | Antigravity IDE | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity IDE/Code Cache` | Code cache | Antigravity IDE | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Antigravity IDE/logs` | Logs | Antigravity IDE | Lost | Records of past work, not needed |

### Antigravity IDE conversations

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.gemini/antigravity-ide/brain` | Work files | Antigravity IDE | Lost | Files made in old conversations pile up |
| `~/.gemini/antigravity-ide/browser_recordings` | Browser recordings | Antigravity IDE | Lost | Recordings of the browser in old conversations pile up |
| `~/.gemini/antigravity-ide/conversations` | Conversations | Antigravity IDE | Lost | Grows with every conversation, and the tool works without the old ones |

### Bun

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.bun/install/cache` | Packages | Bun | Downloaded again | Copies of packages from the internet |

### Cargo

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cargo/git` | Packages from git | Cargo | Downloaded again | Copies of packages from the internet |
| `~/.cargo/registry` | Packages | Cargo | Downloaded again | Copies of packages from the internet |

### Claude Code

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.claude/debug` | Debug logs | Claude Code | Lost | Records of past sessions, not needed for work |
| `~/.claude/file-history` | File history | Claude Code | Lost | Copies of files before they were edited, kept to undo old changes |
| `~/.claude/projects` | Conversations | Claude Code | Lost | Grows with every conversation, and the tool works without the old ones |

### Claude desktop app

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Application Support/Claude/Cache` | Cache | Claude desktop app | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Claude/Cache.noindex` | Cache without indexing | Claude desktop app | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Claude/claude-code-sessions` | Session records | Claude desktop app | Lost | Records of old sessions pile up |
| `~/Library/Application Support/Claude/Code Cache` | Code cache | Claude desktop app | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Claude/local-agent-mode-sessions` | Cowork sessions | Claude desktop app | Lost | Old sessions pile up |
| `~/Library/Application Support/Claude/scratch-workspaces` | Sessions without a folder | Claude desktop app | Lost | Files made in sessions without a project folder pile up here |
| `~/Library/Application Support/Claude/simulator-builds` | Simulator builds | Claude desktop app | Not known | Apps built for the iOS Simulator. Look inside first |
| `~/Library/Application Support/Claude/vm_bundles` | Virtual machine | Claude desktop app | Downloaded again | The machine Cowork runs in. It downloads again when needed |

### Codex

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.codex/.tmp` | Temporary files | Codex | Rebuilt | Temporary files of the tool |
| `~/.codex/cache` | Cache | Codex | Rebuilt | The tool fills it again |
| `~/.codex/sessions` | Conversations | Codex | Lost | Grows with every conversation, and the tool works without the old ones |

### Codex app

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Application Support/Codex/Cache` | Cache | Codex app | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Codex/Code Cache` | Code cache | Codex app | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Codex/logs` | Logs | Codex app | Lost | Records of past work, not needed |

### Colima

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.colima/_lima` | Virtual machines | Colima | Lost | The disks of the machines, with images and containers that pile up |

### Cursor

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Application Support/Cursor/Cache` | Cache | Cursor | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Cursor/CachedConfigurations` | Configurations cache | Cursor | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Cursor/CachedData` | Editor code | Cursor | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Cursor/CachedExtensionVSIXs` | Downloaded extensions | Cursor | Downloaded again | Installers of extensions that are installed already |
| `~/Library/Application Support/Cursor/CachedProfilesData` | Profiles cache | Cursor | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Cursor/Code Cache` | Code cache | Cursor | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Cursor/logs` | Logs | Cursor | Lost | Records of past work, not needed |

### Dart analysis

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.dartServer` | Analysis cache | Dart and Flutter | Rebuilt | Made again when a project is opened |

### Expo

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.expo/expo-go` | Expo Go | Expo | Downloaded again | An app that downloads again when needed |
| `~/.expo/ios-simulator-app-cache` | App for simulators | Expo | Downloaded again | An app that downloads again when needed |
| `~/.expo/versions-cache` | Versions | Expo | Downloaded again | A list that downloads again when needed |

### Gemini CLI

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.gemini/tmp` | Conversations | Gemini CLI | Lost | Old conversations and temporary files pile up |

### Go

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/go/pkg` | Packages | Go | Downloaded again | Copies of packages from the internet |

### Gradle

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.gradle/caches` | Caches | Gradle | Downloaded again | Downloaded packages and results of past builds |
| `~/.gradle/daemon` | Logs of the background process | Gradle | Lost | Records of past builds, not needed for work |
| `~/.gradle/wrapper` | Gradle versions | Gradle | Downloaded again | A Gradle version for each project that asked for one. Old ones stay |

### Lima

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.lima` | Virtual machine disks | Lima | Lost | The disks of the machines, with everything installed in them |

### LM Studio

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.lmstudio/extensions` | Engines and plugins | LM Studio | Downloaded again | Programs that run the models. Old versions stay after an update |
| `~/.lmstudio/models` | Models | LM Studio | Downloaded again | Each model can be downloaded again |

### Maven

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.m2/repository` | Packages | Maven | Downloaded again | Copies of packages from the internet |

### npm

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.npm/_cacache` | Packages | npm | Downloaded again | Copies of packages from the internet |
| `~/.npm/_logs` | Logs | npm | Lost | Records of past runs, not needed for work |
| `~/.npm/_npx` | npx | npm | Downloaded again | Programs that were run once with npx stay here |

### NuGet

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.nuget/packages` | Packages | NuGet | Downloaded again | Copies of packages from the internet |

### Ollama

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.ollama/models` | Models | Ollama | Downloaded again | Each model can be downloaded again |

### OpenCode app

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Application Support/ai.opencode.desktop/Cache` | Cache | OpenCode app | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/ai.opencode.desktop/Code Cache` | Code cache | OpenCode app | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/ai.opencode.desktop/logs` | Logs | OpenCode app | Lost | Records of past work, not needed |

### pkg

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.pkg-cache` | Node versions for packaging | pkg | Downloaded again | Node versions that download again when packaging |

### PlatformIO

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.platformio/.cache` | Cache | PlatformIO | Downloaded again | Downloads again when needed |
| `~/.platformio/packages` | Packages | PlatformIO | Downloaded again | Compilers and frameworks that download again when building |

### pnpm

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/pnpm/store` | Packages | pnpm | Downloaded again | Copies of packages from the internet, shared by all projects |

### pub

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.pub-cache/hosted` | Packages | pub | Downloaded again | Copies of packages from the internet |

### Simulator system caches

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `/Library/Developer/CoreSimulator/Caches` | Caches | Apple simulators | Rebuilt | Made again for each installed iOS version |

### Simulator systems

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `/System/Library/AssetsV2/com_apple_MobileAsset_appleTVOSSimulatorRuntime` | tvOS | Apple simulators | Downloaded again | Old versions stay. Deleted with: xcrun simctl runtime delete |
| `/System/Library/AssetsV2/com_apple_MobileAsset_iOSSimulatorRuntime` | iOS | Apple simulators | Downloaded again | Old versions stay. Deleted with: xcrun simctl runtime delete |
| `/System/Library/AssetsV2/com_apple_MobileAsset_watchOSSimulatorRuntime` | watchOS | Apple simulators | Downloaded again | Old versions stay. Deleted with: xcrun simctl runtime delete |
| `/System/Library/AssetsV2/com_apple_MobileAsset_xrOSSimulatorRuntime` | visionOS | Apple simulators | Downloaded again | Old versions stay. Deleted with: xcrun simctl runtime delete |

### Simulators

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Developer/CoreSimulator/Caches` | Caches | Apple simulators | Rebuilt | The simulators fill it again |
| `~/Library/Developer/CoreSimulator/Devices` | Devices | Apple simulators | Lost | Every simulated device keeps its own apps and data, used or not |

### Visual Studio Code

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Application Support/Code/Cache` | Cache | Visual Studio Code | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Code/CachedConfigurations` | Configurations cache | Visual Studio Code | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Code/CachedData` | Editor code | Visual Studio Code | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Code/CachedExtensionVSIXs` | Downloaded extensions | Visual Studio Code | Downloaded again | Installers of extensions that are installed already |
| `~/Library/Application Support/Code/CachedProfilesData` | Profiles cache | Visual Studio Code | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Code/Code Cache` | Code cache | Visual Studio Code | Rebuilt | The app fills it again while it runs |
| `~/Library/Application Support/Code/logs` | Logs | Visual Studio Code | Lost | Records of past work, not needed |

### Xcode

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Developer/Xcode/Archives` | Archives | Xcode | Lost | Versions packed for release. Old ones pile up |
| `~/Library/Developer/Xcode/DerivedData` | DerivedData | Xcode | Rebuilt | Compiled code and indexes of every project that was opened |
| `~/Library/Developer/Xcode/DocumentationCache` | Documentation | Xcode | Downloaded again | Documentation that downloads again |
| `~/Library/Developer/Xcode/DocumentationIndex` | Documentation index | Xcode | Rebuilt | Made again from the documentation |
| `~/Library/Developer/Xcode/iOS DeviceSupport` | Device support, iOS | Xcode | Rebuilt | Made for each system version of a connected device, and old ones stay |
| `~/Library/Developer/Xcode/tvOS DeviceSupport` | Device support, tvOS | Xcode | Rebuilt | Made for each system version of a connected device, and old ones stay |
| `~/Library/Developer/Xcode/visionOS DeviceSupport` | Device support, visionOS | Xcode | Rebuilt | Made for each system version of a connected device, and old ones stay |
| `~/Library/Developer/Xcode/watchOS DeviceSupport` | Device support, watchOS | Xcode | Rebuilt | Made for each system version of a connected device, and old ones stay |

### Xcode tests and downloads

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Developer/DVTDownloads` | Downloads | Xcode | Downloaded again | What Xcode downloaded, and can download again |
| `~/Library/Developer/XCTestDevices` | Test devices | Xcode | Rebuilt | Simulators made for parallel tests |

### Yarn

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.yarn/berry/cache` | Packages | Yarn | Downloaded again | Copies of packages from the internet |

## 3. System

What the work left in the folders all apps share: caches, logs and temporary files.

### Antigravity

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/antigravity-updater` | Downloaded updates | Antigravity | Downloaded again | Updates that were downloaded, and stay after they are installed |
| `~/Library/Caches/com.google.antigravity` | Cache | Antigravity | Rebuilt | The app fills it again while it runs |

### cargo-xwin

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/cargo-xwin` | Windows SDK for cross-building | cargo-xwin | Downloaded again | Downloads again when building for Windows |

### Chroma

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/chroma/onnx_models` | Downloaded models | Chroma | Downloaded again | Downloads again when needed |

### Clang compiler

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `{user_cache}/clang` | Module cache | Clang | Rebuilt | Made again by the next build |

### Claude Code

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/claude-cli-nodejs` | Cache and logs | Claude Code | Partly lost | The cache is made again, the logs are not |

### Claude Code temporary files

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `/private/tmp/claude-{uid}` | Temporary files of sessions | Claude Code | Lost | What sessions leave behind, builds included, until the next restart |

### Claude desktop app

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/com.anthropic.claudefordesktop` | Cache | Claude desktop app | Rebuilt | The app fills it again while it runs |
| `~/Library/Caches/com.anthropic.claudefordesktop.ShipIt` | Downloaded updates | Claude desktop app | Downloaded again | Updates that were downloaded, and stay after they are installed |

### Claude desktop app logs

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Logs/Claude` | Logs | Claude desktop app | Lost | Records of past work, not needed |

### Cloudflare Wrangler

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/.wrangler` | Downloaded browser | Cloudflare Wrangler | Downloaded again | Downloads again when needed |

### CocoaPods

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/CocoaPods` | Downloaded packages | CocoaPods | Downloaded again | Copies of packages from the internet |

### Codex

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/codex-runtimes` | Downloaded runtimes | Codex | Downloaded again | Downloads again when needed |

### Codex app

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/Codex` | Cache | Codex app | Rebuilt | The app fills it again while it runs |

### Colima

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/colima` | Downloaded images | Colima | Downloaded again | Images that stay after the machine was created |

### Corepack

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/node/corepack` | Downloaded package managers | Corepack | Downloaded again | Versions of package managers that download again |

### DotSlash

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/dotslash` | Downloaded programs | DotSlash | Downloaded again | Downloads again when needed |

### Electron

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/electron` | Downloaded versions | Electron | Downloaded again | A version for each project that asked for one. Old ones stay |

### Go

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/go-build` | Compiled code | Go | Rebuilt | Made again by the next build |

### Homebrew

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/Homebrew` | Downloaded packages | Homebrew | Downloaded again | Installers that stay after the installation |

### Hugging Face

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/huggingface/hub` | Models | Hugging Face | Downloaded again | Each model can be downloaded again |
| `~/.cache/huggingface/xet` | Download cache | Hugging Face | Downloaded again | Parts of files kept to make downloads faster |

### Lima

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/lima` | Downloaded images | Lima | Downloaded again | Images that stay after the machine was created |

### node-gyp

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/node-gyp` | Node headers for native modules | node-gyp | Downloaded again | Downloads again when a native module is built |

### OpenCode

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/opencode` | Downloaded programs and packages | OpenCode | Downloaded again | Downloads again when needed |

### OpenCode app

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/@opencode-aidesktop-updater` | Downloaded updates, older app | OpenCode app | Downloaded again | Updates that were downloaded, and stay after they are installed |
| `~/Library/Caches/@opencodedesktop-updater` | Downloaded updates | OpenCode app | Downloaded again | Updates that were downloaded, and stay after they are installed |

### pip

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/pip` | Downloaded packages | pip | Downloaded again | Copies of packages from the internet |

### Playwright

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/ms-playwright` | Test browsers | Playwright | Downloaded again | Browsers for tests. Old versions stay after an update |
| `~/Library/Caches/ms-playwright-go` | Test driver for Go | Playwright | Downloaded again | Downloads again when needed |

### pnpm

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/pnpm` | Cache | pnpm | Downloaded again | Downloads again when needed |

### pre-commit

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/pre-commit` | Downloaded checks | pre-commit | Downloaded again | Installed again on the next commit |

### Puppeteer

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/puppeteer` | Test browsers | Puppeteer | Downloaded again | Browsers for tests. Old versions stay after an update |

### Sparkle

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/Sparkle_generate_appcast` | Unpacked versions, from preparing updates | Sparkle | Rebuilt | Versions unpacked when an update was prepared, and left there |

### Swift Package Manager

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/org.swift.swiftpm` | Downloaded packages | Swift Package Manager | Downloaded again | Copies of packages from the internet |

### TypeScript

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/typescript` | Downloaded types | TypeScript | Downloaded again | Downloads again when needed |

### uv

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/uv` | Downloaded packages and tools | uv | Downloaded again | Copies of packages from the internet |

### Whisper

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/.cache/whisper` | Downloaded models | Whisper | Downloaded again | Each model can be downloaded again |

### Yarn

| If this exists | Name | Tool | If deleted | Why it enters |
| --- | --- | --- | --- | --- |
| `~/Library/Caches/Yarn` | Downloaded packages | Yarn | Downloaded again | Copies of packages from the internet |

## What never enters

| Path | Why |
| --- | --- |
| `~/.Trash` | Does not belong to development |
| `~/Library/Application Support/CloudDocs` | Does not belong to development |
| `~/Library/Application Support/FileProvider` | Does not belong to development |
| `~/Library/Application Support/MobileSync` | Does not belong to development |
| `~/Library/Application Support/Google` | Does not belong to development |
| `~/Library/Application Support/AddressBook` | Does not belong to development |
| `~/.ssh` | Keys and sign-ins |
| `~/.gnupg` | Keys and sign-ins |
| `~/.gemini/antigravity-browser-profile` | Keys and sign-ins |
| `~/.rustup` | Installed programs |
| `~/.nvm` | Installed programs |
| `~/.pyenv` | Installed programs |
| `~/.local/share/claude` | Installed programs |
| `~/.local/share/uv` | Installed programs |
| `~/.vscode` | Installed programs |
| `~/.cursor` | Installed programs |
| `~/.antigravity` | Installed programs |
| `~/.antigravity-ide` | Installed programs |
| `~/Library/Application Support/pipx` | Installed programs |
| `~/.local/bin` | Installed programs |
| `~/.gemini/bin` | Installed programs |
| `~/Library/Application Support/Claude/Partitions` | Keys and sign-ins |
| `~/Library/Application Support/Antigravity/Partitions` | Keys and sign-ins |
| `~/Library/Caches/Google` | Does not belong to development |
| `~/Library/Caches/GeoServices` | Does not belong to development |
| `~/Library/Caches/CloudKit` | Does not belong to development |
