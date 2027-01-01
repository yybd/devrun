<div dir="rtl">

*[English](sources.md) · עברית*

# איפה אומתה כל הוראה ציבורית

רק מה שאפשר לאמת נכנס ל[הוראות הציבוריות](rulebook.he.md). לכל אחת יש כאן מקור שכל אחד יכול לבדוק, והן נבדקו לאחרונה ב-2027-01-01:

- **תיעוד**: הנתיב כתוב בתיעוד הרשמי של הכלי, או נובע מכלל שכתוב שם.
- **קוד מקור**: הנתיב כתוב בקוד שהכלי מפרסם.
- **התוכנה עצמה**: הקוד סגור, ושם התיקייה כתוב בתוך התוכנה שהיצרן מפיץ. זה המקור החלש מבין השלושה.

מה שאומת הוא הנתיב, והכלי שיוצר אותו. מה שקורה אחרי מחיקה נובע ממה שיש בתיקייה, ולא נוסה בכל אחת.

| נתיב | מקור |
|---|---|
| <span dir="ltr">`/Library/Developer/CoreSimulator/Caches`</span><br><span dir="ltr">`/System/Library/AssetsV2/com_apple_MobileAsset_appleTVOSSimulatorRuntime`</span><br><span dir="ltr">`/System/Library/AssetsV2/com_apple_MobileAsset_iOSSimulatorRuntime`</span><br><span dir="ltr">`/System/Library/AssetsV2/com_apple_MobileAsset_watchOSSimulatorRuntime`</span><br><span dir="ltr">`/System/Library/AssetsV2/com_apple_MobileAsset_xrOSSimulatorRuntime`</span><br><span dir="ltr">`~/Library/Developer/CoreSimulator/Caches`</span><br><span dir="ltr">`~/Library/Developer/CoreSimulator/Devices`</span> | התוכנה עצמה: <span dir="ltr">`/Library/Developer/PrivateFrameworks/CoreSimulator.framework`</span><br>התוכנה עצמה: <span dir="ltr">`xcrun simctl runtime list -v`</span> |
| <span dir="ltr">`/private/tmp/claude-{uid}`</span><br><span dir="ltr">`~/.claude/debug`</span><br><span dir="ltr">`~/.claude/file-history`</span><br><span dir="ltr">`~/.claude/projects`</span> | [תיעוד](https://code.claude.com/docs/en/claude-directory)<br>[תיעוד](https://code.claude.com/docs/en/env-vars) |
| <span dir="ltr">`{project}/.build`</span> | [קוד מקור](https://github.com/swiftlang/swift-package-manager/blob/main/Sources/CoreCommands/SwiftCommandState.swift) |
| <span dir="ltr">`{project}/.dart_tool`</span> | [תיעוד](https://dart.dev/tools/pub/package-layout) |
| <span dir="ltr">`{project}/.gradle`</span><br><span dir="ltr">`~/.gradle/caches`</span><br><span dir="ltr">`~/.gradle/daemon`</span><br><span dir="ltr">`~/.gradle/wrapper`</span> | [תיעוד](https://docs.gradle.org/current/userguide/directory_layout.html) |
| <span dir="ltr">`{project}/.next`</span> | [תיעוד](https://nextjs.org/docs/app/api-reference/config/next-config-js/distDir) |
| <span dir="ltr">`{project}/.pytest_cache`</span> | [תיעוד](https://docs.pytest.org/en/stable/how-to/cache.html) |
| <span dir="ltr">`{project}/.turbo`</span> | [תיעוד](https://turborepo.com/docs/reference/configuration) |
| <span dir="ltr">`{project}/.venv`</span><br><span dir="ltr">`{project}/venv`</span> | [תיעוד](https://docs.python.org/3/library/venv.html) |
| <span dir="ltr">`{project}/.wrangler`</span> | [תיעוד](https://developers.cloudflare.com/workers/development-testing/local-data/) |
| <span dir="ltr">`{project}/__pycache__`</span> | [תיעוד](https://docs.python.org/3/tutorial/modules.html) |
| <span dir="ltr">`{project}/build`</span> | [תיעוד](https://docs.gradle.org/current/userguide/directory_layout.html) |
| <span dir="ltr">`{project}/coverage`</span> | [תיעוד](https://github.com/istanbuljs/nyc/blob/main/README.md)<br>[קוד מקור](https://github.com/jestjs/jest/blob/main/packages/jest-config/src/normalize.ts) |
| <span dir="ltr">`{project}/DerivedData`</span><br><span dir="ltr">`~/Library/Developer/Xcode/Archives`</span><br><span dir="ltr">`~/Library/Developer/Xcode/DerivedData`</span> | [תיעוד](https://help.apple.com/xcode/mac/current/en.lproj/deva52afe8a4.html) |
| <span dir="ltr">`{project}/dist`</span> | [תיעוד](https://vite.dev/config/build-options) |
| <span dir="ltr">`{project}/gen/apple/Externals`</span> | [קוד מקור](https://github.com/tauri-apps/tauri/blob/dev/crates/tauri-cli/src/mobile/ios/xcode_script.rs)<br>[קוד מקור](https://github.com/tauri-apps/cargo-mobile2/blob/dev/src/apple/config/mod.rs) |
| <span dir="ltr">`{project}/node_modules`</span> | [תיעוד](https://docs.npmjs.com/cli/v11/configuring-npm/folders) |
| <span dir="ltr">`{project}/out`</span> | [תיעוד](https://nextjs.org/docs/app/guides/static-exports) |
| <span dir="ltr">`{project}/Pods`</span><br><span dir="ltr">`~/Library/Caches/CocoaPods`</span> | [קוד מקור](https://github.com/CocoaPods/CocoaPods/blob/master/lib/cocoapods/config.rb) |
| <span dir="ltr">`{project}/target`</span> | [תיעוד](https://doc.rust-lang.org/cargo/reference/build-cache.html)<br>[תיעוד](https://maven.apache.org/guides/introduction/introduction-to-the-standard-directory-layout.html) |
| <span dir="ltr">`{user_cache}/clang`</span> | [קוד מקור](https://github.com/llvm/llvm-project/blob/main/clang/lib/Driver/ToolChains/Clang.cpp)<br>[קוד מקור](https://github.com/llvm/llvm-project/blob/main/llvm/lib/Support/Unix/Path.inc) |
| <span dir="ltr">`~/.android/avd`</span> | [תיעוד](https://developer.android.com/tools/variables) |
| <span dir="ltr">`~/.android/cache`</span> | [קוד מקור](https://android.googlesource.com/platform/tools/base/+/refs/heads/mirror-goog-studio-main/sdklib/src/main/java/com/android/sdklib/repository/legacy/LegacyDownloader.java) |
| <span dir="ltr">`~/.bun/install/cache`</span> | [תיעוד](https://bun.sh/docs/install/cache) |
| <span dir="ltr">`~/.cache/chroma/onnx_models`</span> | [קוד מקור](https://github.com/chroma-core/chroma/blob/main/chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py) |
| <span dir="ltr">`~/.cache/codex-runtimes`</span> | [קוד מקור](https://github.com/openai/codex/blob/main/codex-rs/core-plugins/src/marketplace_policy.rs) |
| <span dir="ltr">`~/.cache/huggingface/hub`</span><br><span dir="ltr">`~/.cache/huggingface/xet`</span> | [תיעוד](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables)<br>[תיעוד](https://huggingface.co/docs/huggingface_hub/guides/manage-cache) |
| <span dir="ltr">`~/.cache/node/corepack`</span> | [קוד מקור](https://github.com/nodejs/corepack/blob/main/sources/folderUtils.ts) |
| <span dir="ltr">`~/.cache/opencode`</span> | [תיעוד](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/v1/content/troubleshooting.mdx) |
| <span dir="ltr">`~/.cache/pre-commit`</span> | [תיעוד](https://pre-commit.com/) |
| <span dir="ltr">`~/.cache/puppeteer`</span> | [תיעוד](https://pptr.dev/guides/configuration) |
| <span dir="ltr">`~/.cache/uv`</span> | [תיעוד](https://docs.astral.sh/uv/concepts/cache/) |
| <span dir="ltr">`~/.cache/whisper`</span> | [קוד מקור](https://github.com/openai/whisper/blob/main/whisper/__init__.py) |
| <span dir="ltr">`~/.cargo/git`</span><br><span dir="ltr">`~/.cargo/registry`</span> | [תיעוד](https://doc.rust-lang.org/cargo/guide/cargo-home.html) |
| <span dir="ltr">`~/.codex/.tmp`</span> | [קוד מקור](https://github.com/openai/codex/blob/main/codex-rs/core-plugins/src/git_policy.rs) |
| <span dir="ltr">`~/.codex/sessions`</span><br><span dir="ltr">`~/Library/Logs/com.openai.codex`</span> | [תיעוד](https://developers.openai.com/codex/app/troubleshooting) |
| <span dir="ltr">`~/.colima/_lima`</span><br><span dir="ltr">`~/Library/Caches/colima`</span> | [תיעוד](https://github.com/abiosoft/colima/blob/main/docs/FAQ.md)<br>[קוד מקור](https://github.com/abiosoft/colima/blob/main/config/files.go) |
| <span dir="ltr">`~/.dartServer`</span> | [קוד מקור](https://github.com/dart-lang/sdk/blob/main/pkg/analyzer/lib/file_system/physical_file_system.dart) |
| <span dir="ltr">`~/.expo/expo-go`</span><br><span dir="ltr">`~/.expo/ios-simulator-app-cache`</span> | [קוד מקור](https://github.com/expo/expo/blob/main/packages/@expo/cli/src/utils/downloadExpoGoAsync.ts) |
| <span dir="ltr">`~/.expo/versions-cache`</span> | [קוד מקור](https://github.com/expo/expo/blob/main/packages/@expo/cli/src/api/getVersions.ts) |
| <span dir="ltr">`~/.gemini/antigravity-cli/brain`</span><br><span dir="ltr">`~/.gemini/antigravity/brain`</span> | התוכנה עצמה: <span dir="ltr">`Antigravity.app/Contents/Resources/bin/language_server`</span> |
| <span dir="ltr">`~/.gemini/tmp`</span> | [תיעוד](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/session-management.md) |
| <span dir="ltr">`~/.lima`</span><br><span dir="ltr">`~/Library/Caches/lima`</span> | [תיעוד](https://lima-vm.io/docs/dev/internals/) |
| <span dir="ltr">`~/.lmstudio/extensions`</span> | התוכנה עצמה: <span dir="ltr">`LM Studio.app/Contents/Resources/app`</span> |
| <span dir="ltr">`~/.lmstudio/models`</span> | [תיעוד](https://lmstudio.ai/docs/app/advanced/import-model) |
| <span dir="ltr">`~/.m2/repository`</span> | [תיעוד](https://maven.apache.org/settings.html) |
| <span dir="ltr">`~/.npm/_cacache`</span><br><span dir="ltr">`~/.npm/_logs`</span><br><span dir="ltr">`~/.npm/_npx`</span> | [קוד מקור](https://github.com/npm/cli/blob/latest/workspaces/config/lib/definitions/definitions.js) |
| <span dir="ltr">`~/.nuget/packages`</span> | [תיעוד](https://learn.microsoft.com/en-us/nuget/consume-packages/managing-the-global-packages-and-cache-folders) |
| <span dir="ltr">`~/.ollama/models`</span> | [תיעוד](https://docs.ollama.com/faq) |
| <span dir="ltr">`~/.pkg-cache`</span> | [קוד מקור](https://github.com/vercel/pkg-fetch/blob/main/lib/places.ts) |
| <span dir="ltr">`~/.platformio/.cache`</span> | [תיעוד](https://docs.platformio.org/en/latest/projectconf/sections/platformio/options/directory/cache_dir.html) |
| <span dir="ltr">`~/.platformio/packages`</span> | [תיעוד](https://docs.platformio.org/en/latest/projectconf/sections/platformio/options/directory/packages_dir.html) |
| <span dir="ltr">`~/.pub-cache/hosted`</span> | [תיעוד](https://dart.dev/tools/pub/environment-variables)<br>[קוד מקור](https://github.com/dart-lang/pub/blob/master/lib/src/system_cache.dart) |
| <span dir="ltr">`~/.yarn/berry/cache`</span> | [קוד מקור](https://github.com/yarnpkg/berry/blob/master/packages/yarnpkg-core/sources/folderUtils.ts) |
| <span dir="ltr">`~/go/pkg`</span> | [תיעוד](https://go.dev/ref/mod) |
| <span dir="ltr">`~/Library/Android/sdk/build-tools`</span><br><span dir="ltr">`~/Library/Android/sdk/ndk`</span><br><span dir="ltr">`~/Library/Android/sdk/platforms`</span><br><span dir="ltr">`~/Library/Android/sdk/sources`</span><br><span dir="ltr">`~/Library/Android/sdk/system-images`</span> | [תיעוד](https://reactnative.dev/docs/set-up-your-environment?os=macos&platform=android)<br>[קוד מקור](https://android.googlesource.com/platform/tools/base/+/refs/heads/mirror-goog-studio-main/common/src/main/java/com/android/SdkConstants.java)<br>[תיעוד](https://developer.android.com/studio/projects/install-ndk) |
| <span dir="ltr">`~/Library/Application Support/ai.opencode.desktop/Cache`</span><br><span dir="ltr">`~/Library/Application Support/ai.opencode.desktop/Code Cache`</span> | התוכנה עצמה: <span dir="ltr">`OpenCode.app/Contents/Resources/app.asar`</span><br>[תיעוד](https://www.electronjs.org/docs/latest/api/app) |
| <span dir="ltr">`~/Library/Application Support/Antigravity IDE/Cache`</span><br><span dir="ltr">`~/Library/Application Support/Antigravity IDE/CachedConfigurations`</span><br><span dir="ltr">`~/Library/Application Support/Antigravity IDE/CachedData`</span><br><span dir="ltr">`~/Library/Application Support/Antigravity IDE/CachedExtensionVSIXs`</span><br><span dir="ltr">`~/Library/Application Support/Antigravity IDE/CachedProfilesData`</span><br><span dir="ltr">`~/Library/Application Support/Antigravity IDE/Code Cache`</span><br><span dir="ltr">`~/Library/Application Support/Antigravity IDE/logs`</span> | התוכנה עצמה: <span dir="ltr">`Antigravity IDE.app/Contents/Resources/app/out`</span><br>[תיעוד](https://www.electronjs.org/docs/latest/api/app) |
| <span dir="ltr">`~/Library/Application Support/Antigravity/Cache`</span><br><span dir="ltr">`~/Library/Application Support/Antigravity/Code Cache`</span> | [תיעוד](https://www.electronjs.org/docs/latest/api/app)<br>[קוד מקור](https://github.com/chromium/chromium/blob/main/content/browser/storage_partition_impl.cc) |
| <span dir="ltr">`~/Library/Application Support/Claude/claude-code-sessions`</span><br><span dir="ltr">`~/Library/Application Support/Claude/local-agent-mode-sessions`</span><br><span dir="ltr">`~/Library/Application Support/Claude/scratch-workspaces`</span><br><span dir="ltr">`~/Library/Application Support/Claude/vm_bundles`</span> | [תיעוד](https://claude.com/docs/third-party/claude-desktop/data-storage) |
| <span dir="ltr">`~/Library/Application Support/Claude/Code Cache`</span> | [קוד מקור](https://github.com/chromium/chromium/blob/main/content/browser/storage_partition_impl.cc) |
| <span dir="ltr">`~/Library/Application Support/Claude/simulator-builds`</span> | התוכנה עצמה: <span dir="ltr">`Claude.app/Contents/Resources/app.asar`</span> |
| <span dir="ltr">`~/Library/Application Support/Code/Cache`</span><br><span dir="ltr">`~/Library/Application Support/Code/CachedConfigurations`</span><br><span dir="ltr">`~/Library/Application Support/Code/CachedData`</span><br><span dir="ltr">`~/Library/Application Support/Code/CachedExtensionVSIXs`</span><br><span dir="ltr">`~/Library/Application Support/Code/CachedProfilesData`</span><br><span dir="ltr">`~/Library/Application Support/Code/Code Cache`</span><br><span dir="ltr">`~/Library/Application Support/Code/logs`</span> | [קוד מקור](https://github.com/microsoft/vscode/blob/main/src/vs/platform/environment/common/environmentService.ts)<br>[קוד מקור](https://github.com/microsoft/vscode/blob/main/src/vs/platform/userDataProfile/common/userDataProfile.ts)<br>[קוד מקור](https://github.com/microsoft/vscode/blob/main/src/vs/workbench/services/configuration/common/configurationCache.ts)<br>[קוד מקור](https://github.com/microsoft/vscode/blob/main/src/mainImpl.ts)<br>[תיעוד](https://www.electronjs.org/docs/latest/api/app) |
| <span dir="ltr">`~/Library/Application Support/Codex/Cache`</span><br><span dir="ltr">`~/Library/Application Support/Codex/Code Cache`</span><br><span dir="ltr">`~/Library/Caches/Codex`</span> | התוכנה עצמה: <span dir="ltr">`ChatGPT.app/Contents/Resources/app.asar`</span><br>[קוד מקור](https://github.com/chromium/chromium/blob/main/chrome/common/chrome_paths_mac.mm)<br>[קוד מקור](https://github.com/chromium/chromium/blob/main/content/browser/storage_partition_impl.cc) |
| <span dir="ltr">`~/Library/Caches/.wrangler`</span> | [קוד מקור](https://github.com/cloudflare/workers-sdk/blob/main/packages/workers-utils/src/global-wrangler-config-path.ts) |
| <span dir="ltr">`~/Library/Caches/@opencodedesktop-updater`</span> | התוכנה עצמה: <span dir="ltr">`OpenCode.app/Contents/Resources/app-update.yml`</span><br>[קוד מקור](https://github.com/electron-userland/electron-builder/blob/master/packages/electron-updater/src/AppAdapter.ts) |
| <span dir="ltr">`~/Library/Caches/cargo-xwin`</span> | [קוד מקור](https://github.com/rust-cross/cargo-xwin/blob/main/src/options.rs)<br>[תיעוד](https://docs.rs/dirs/latest/dirs/fn.cache_dir.html) |
| <span dir="ltr">`~/Library/Caches/claude-cli-nodejs`</span> | התוכנה עצמה: <span dir="ltr">`claude`</span> |
| <span dir="ltr">`~/Library/Caches/com.anthropic.claudefordesktop`</span> | [תיעוד](https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/FileSystemProgrammingGuide/FileSystemOverview/FileSystemOverview.html) |
| <span dir="ltr">`~/Library/Caches/com.anthropic.claudefordesktop.ShipIt`</span> | [קוד מקור](https://github.com/Squirrel/Squirrel.Mac/blob/master/Squirrel/SQRLShipItLauncher.m)<br>[תיעוד](https://www.electronjs.org/docs/latest/api/auto-updater) |
| <span dir="ltr">`~/Library/Caches/com.google.antigravity`</span> | התוכנה עצמה: <span dir="ltr">`Antigravity.app/Contents/Resources/app-update.yml`</span> |
| <span dir="ltr">`~/Library/Caches/dotslash`</span> | [קוד מקור](https://github.com/facebook/dotslash/blob/main/src/dotslash_cache.rs) |
| <span dir="ltr">`~/Library/Caches/electron`</span> | [תיעוד](https://www.electronjs.org/docs/latest/tutorial/installation) |
| <span dir="ltr">`~/Library/Caches/go-build`</span> | [קוד מקור](https://github.com/golang/go/blob/master/src/cmd/go/internal/cache/default.go)<br>[תיעוד](https://pkg.go.dev/os#UserCacheDir) |
| <span dir="ltr">`~/Library/Caches/Homebrew`</span> | [תיעוד](https://docs.brew.sh/Manpage) |
| <span dir="ltr">`~/Library/Caches/ms-playwright`</span> | [תיעוד](https://playwright.dev/docs/browsers) |
| <span dir="ltr">`~/Library/Caches/ms-playwright-go`</span> | [קוד מקור](https://github.com/playwright-community/playwright-go/blob/main/run.go) |
| <span dir="ltr">`~/Library/Caches/node-gyp`</span> | [קוד מקור](https://github.com/nodejs/node-gyp/blob/main/bin/node-gyp.js)<br>[קוד מקור](https://github.com/sindresorhus/env-paths/blob/main/index.js) |
| <span dir="ltr">`~/Library/Caches/org.swift.swiftpm`</span> | [קוד מקור](https://github.com/swiftlang/swift-package-manager/blob/main/Sources/Basics/FileSystem/FileSystem+Extensions.swift) |
| <span dir="ltr">`~/Library/Caches/pip`</span> | [תיעוד](https://pip.pypa.io/en/stable/topics/caching/) |
| <span dir="ltr">`~/Library/Caches/pnpm`</span> | [תיעוד](https://pnpm.io/settings/other) |
| <span dir="ltr">`~/Library/Caches/Sparkle_generate_appcast`</span> | [קוד מקור](https://github.com/sparkle-project/Sparkle/blob/2.x/generate_appcast/main.swift) |
| <span dir="ltr">`~/Library/Caches/typescript`</span> | [קוד מקור](https://github.com/microsoft/TypeScript/blob/v5.9.3/src/tsserver/nodeServer.ts) |
| <span dir="ltr">`~/Library/Caches/Yarn`</span> | [קוד מקור](https://github.com/yarnpkg/yarn/blob/master/src/util/user-dirs.js) |
| <span dir="ltr">`~/Library/Developer/DVTDownloads`</span> | התוכנה עצמה: <span dir="ltr">`Xcode.app/Contents/Frameworks/IDESimulatorFoundation.framework`</span> |
| <span dir="ltr">`~/Library/Developer/Xcode/DocumentationCache`</span><br><span dir="ltr">`~/Library/Developer/Xcode/DocumentationIndex`</span> | התוכנה עצמה: <span dir="ltr">`Xcode.app/Contents/SharedFrameworks/DVTFoundation.framework`</span> |
| <span dir="ltr">`~/Library/Developer/Xcode/iOS DeviceSupport`</span><br><span dir="ltr">`~/Library/Developer/Xcode/tvOS DeviceSupport`</span><br><span dir="ltr">`~/Library/Developer/Xcode/watchOS DeviceSupport`</span><br><span dir="ltr">`~/Library/Developer/Xcode/XROS DeviceSupport`</span> | התוכנה עצמה: <span dir="ltr">`Xcode.app/Contents/SharedFrameworks/LLDB.framework`</span> |
| <span dir="ltr">`~/Library/Developer/XCTestDevices`</span> | התוכנה עצמה: <span dir="ltr">`Xcode.app/Contents/SharedFrameworks/DVTSystemPrerequisites.framework`</span> |
| <span dir="ltr">`~/Library/Logs/Claude`</span> | [תיעוד](https://modelcontextprotocol.io/docs/tools/debugging) |
| <span dir="ltr">`~/Library/pnpm/store`</span> | [תיעוד](https://github.com/pnpm/pnpm.io/blob/main/docs/settings/store.md) |

</div>
