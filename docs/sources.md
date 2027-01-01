*English · [עברית](sources.he.md)*

# Where each public instruction was verified

Only what can be verified enters the [public instructions](rulebook.md). Each of them has a source here that anyone can check, last checked on 2027-01-01:

- **Documentation**: the path is in the official documentation of the tool, or follows from a rule that is written there.
- **Source code**: the path is in the published code of the tool.
- **The program itself**: the code is closed, and the name of the folder is in the program that its maker distributes. This is the weakest of the three.

What was verified is the path, and the tool that makes it. What happens after deleting follows from what the folder holds, and was not tried
for each one.

| Path | Source |
|---|---|
| `/Library/Developer/CoreSimulator/Caches`<br>`/System/Library/AssetsV2/com_apple_MobileAsset_appleTVOSSimulatorRuntime`<br>`/System/Library/AssetsV2/com_apple_MobileAsset_iOSSimulatorRuntime`<br>`/System/Library/AssetsV2/com_apple_MobileAsset_watchOSSimulatorRuntime`<br>`/System/Library/AssetsV2/com_apple_MobileAsset_xrOSSimulatorRuntime`<br>`~/Library/Developer/CoreSimulator/Caches`<br>`~/Library/Developer/CoreSimulator/Devices` | the program itself: `/Library/Developer/PrivateFrameworks/CoreSimulator.framework`<br>the program itself: `xcrun simctl runtime list -v` |
| `/private/tmp/claude-{uid}`<br>`~/.claude/debug`<br>`~/.claude/file-history`<br>`~/.claude/projects` | [documentation](https://code.claude.com/docs/en/claude-directory)<br>[documentation](https://code.claude.com/docs/en/env-vars) |
| `{project}/.build` | [source code](https://github.com/swiftlang/swift-package-manager/blob/main/Sources/CoreCommands/SwiftCommandState.swift) |
| `{project}/.dart_tool` | [documentation](https://dart.dev/tools/pub/package-layout) |
| `{project}/.gradle`<br>`~/.gradle/caches`<br>`~/.gradle/daemon`<br>`~/.gradle/wrapper` | [documentation](https://docs.gradle.org/current/userguide/directory_layout.html) |
| `{project}/.next` | [documentation](https://nextjs.org/docs/app/api-reference/config/next-config-js/distDir) |
| `{project}/.pytest_cache` | [documentation](https://docs.pytest.org/en/stable/how-to/cache.html) |
| `{project}/.turbo` | [documentation](https://turborepo.com/docs/reference/configuration) |
| `{project}/.venv`<br>`{project}/venv` | [documentation](https://docs.python.org/3/library/venv.html) |
| `{project}/.wrangler` | [documentation](https://developers.cloudflare.com/workers/development-testing/local-data/) |
| `{project}/__pycache__` | [documentation](https://docs.python.org/3/tutorial/modules.html) |
| `{project}/build` | [documentation](https://docs.gradle.org/current/userguide/directory_layout.html) |
| `{project}/coverage` | [documentation](https://github.com/istanbuljs/nyc/blob/main/README.md)<br>[source code](https://github.com/jestjs/jest/blob/main/packages/jest-config/src/normalize.ts) |
| `{project}/DerivedData`<br>`~/Library/Developer/Xcode/Archives`<br>`~/Library/Developer/Xcode/DerivedData` | [documentation](https://help.apple.com/xcode/mac/current/en.lproj/deva52afe8a4.html) |
| `{project}/dist` | [documentation](https://vite.dev/config/build-options) |
| `{project}/gen/apple/Externals` | [source code](https://github.com/tauri-apps/tauri/blob/dev/crates/tauri-cli/src/mobile/ios/xcode_script.rs)<br>[source code](https://github.com/tauri-apps/cargo-mobile2/blob/dev/src/apple/config/mod.rs) |
| `{project}/node_modules` | [documentation](https://docs.npmjs.com/cli/v11/configuring-npm/folders) |
| `{project}/out` | [documentation](https://nextjs.org/docs/app/guides/static-exports) |
| `{project}/Pods`<br>`~/Library/Caches/CocoaPods` | [source code](https://github.com/CocoaPods/CocoaPods/blob/master/lib/cocoapods/config.rb) |
| `{project}/target` | [documentation](https://doc.rust-lang.org/cargo/reference/build-cache.html)<br>[documentation](https://maven.apache.org/guides/introduction/introduction-to-the-standard-directory-layout.html) |
| `{user_cache}/clang` | [source code](https://github.com/llvm/llvm-project/blob/main/clang/lib/Driver/ToolChains/Clang.cpp)<br>[source code](https://github.com/llvm/llvm-project/blob/main/llvm/lib/Support/Unix/Path.inc) |
| `~/.android/avd` | [documentation](https://developer.android.com/tools/variables) |
| `~/.android/cache` | [source code](https://android.googlesource.com/platform/tools/base/+/refs/heads/mirror-goog-studio-main/sdklib/src/main/java/com/android/sdklib/repository/legacy/LegacyDownloader.java) |
| `~/.bun/install/cache` | [documentation](https://bun.sh/docs/install/cache) |
| `~/.cache/chroma/onnx_models` | [source code](https://github.com/chroma-core/chroma/blob/main/chromadb/utils/embedding_functions/onnx_mini_lm_l6_v2.py) |
| `~/.cache/codex-runtimes` | [source code](https://github.com/openai/codex/blob/main/codex-rs/core-plugins/src/marketplace_policy.rs) |
| `~/.cache/huggingface/hub`<br>`~/.cache/huggingface/xet` | [documentation](https://huggingface.co/docs/huggingface_hub/package_reference/environment_variables)<br>[documentation](https://huggingface.co/docs/huggingface_hub/guides/manage-cache) |
| `~/.cache/node/corepack` | [source code](https://github.com/nodejs/corepack/blob/main/sources/folderUtils.ts) |
| `~/.cache/opencode` | [documentation](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/v1/content/troubleshooting.mdx) |
| `~/.cache/pre-commit` | [documentation](https://pre-commit.com/) |
| `~/.cache/puppeteer` | [documentation](https://pptr.dev/guides/configuration) |
| `~/.cache/uv` | [documentation](https://docs.astral.sh/uv/concepts/cache/) |
| `~/.cache/whisper` | [source code](https://github.com/openai/whisper/blob/main/whisper/__init__.py) |
| `~/.cargo/git`<br>`~/.cargo/registry` | [documentation](https://doc.rust-lang.org/cargo/guide/cargo-home.html) |
| `~/.codex/.tmp` | [source code](https://github.com/openai/codex/blob/main/codex-rs/core-plugins/src/git_policy.rs) |
| `~/.codex/sessions`<br>`~/Library/Logs/com.openai.codex` | [documentation](https://developers.openai.com/codex/app/troubleshooting) |
| `~/.colima/_lima`<br>`~/Library/Caches/colima` | [documentation](https://github.com/abiosoft/colima/blob/main/docs/FAQ.md)<br>[source code](https://github.com/abiosoft/colima/blob/main/config/files.go) |
| `~/.dartServer` | [source code](https://github.com/dart-lang/sdk/blob/main/pkg/analyzer/lib/file_system/physical_file_system.dart) |
| `~/.expo/expo-go`<br>`~/.expo/ios-simulator-app-cache` | [source code](https://github.com/expo/expo/blob/main/packages/@expo/cli/src/utils/downloadExpoGoAsync.ts) |
| `~/.expo/versions-cache` | [source code](https://github.com/expo/expo/blob/main/packages/@expo/cli/src/api/getVersions.ts) |
| `~/.gemini/antigravity-cli/brain`<br>`~/.gemini/antigravity/brain` | the program itself: `Antigravity.app/Contents/Resources/bin/language_server` |
| `~/.gemini/tmp` | [documentation](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/session-management.md) |
| `~/.lima`<br>`~/Library/Caches/lima` | [documentation](https://lima-vm.io/docs/dev/internals/) |
| `~/.lmstudio/extensions` | the program itself: `LM Studio.app/Contents/Resources/app` |
| `~/.lmstudio/models` | [documentation](https://lmstudio.ai/docs/app/advanced/import-model) |
| `~/.m2/repository` | [documentation](https://maven.apache.org/settings.html) |
| `~/.npm/_cacache`<br>`~/.npm/_logs`<br>`~/.npm/_npx` | [source code](https://github.com/npm/cli/blob/latest/workspaces/config/lib/definitions/definitions.js) |
| `~/.nuget/packages` | [documentation](https://learn.microsoft.com/en-us/nuget/consume-packages/managing-the-global-packages-and-cache-folders) |
| `~/.ollama/models` | [documentation](https://docs.ollama.com/faq) |
| `~/.pkg-cache` | [source code](https://github.com/vercel/pkg-fetch/blob/main/lib/places.ts) |
| `~/.platformio/.cache` | [documentation](https://docs.platformio.org/en/latest/projectconf/sections/platformio/options/directory/cache_dir.html) |
| `~/.platformio/packages` | [documentation](https://docs.platformio.org/en/latest/projectconf/sections/platformio/options/directory/packages_dir.html) |
| `~/.pub-cache/hosted` | [documentation](https://dart.dev/tools/pub/environment-variables)<br>[source code](https://github.com/dart-lang/pub/blob/master/lib/src/system_cache.dart) |
| `~/.yarn/berry/cache` | [source code](https://github.com/yarnpkg/berry/blob/master/packages/yarnpkg-core/sources/folderUtils.ts) |
| `~/go/pkg` | [documentation](https://go.dev/ref/mod) |
| `~/Library/Android/sdk/build-tools`<br>`~/Library/Android/sdk/ndk`<br>`~/Library/Android/sdk/platforms`<br>`~/Library/Android/sdk/sources`<br>`~/Library/Android/sdk/system-images` | [documentation](https://reactnative.dev/docs/set-up-your-environment?os=macos&platform=android)<br>[source code](https://android.googlesource.com/platform/tools/base/+/refs/heads/mirror-goog-studio-main/common/src/main/java/com/android/SdkConstants.java)<br>[documentation](https://developer.android.com/studio/projects/install-ndk) |
| `~/Library/Application Support/ai.opencode.desktop/Cache`<br>`~/Library/Application Support/ai.opencode.desktop/Code Cache` | the program itself: `OpenCode.app/Contents/Resources/app.asar`<br>[documentation](https://www.electronjs.org/docs/latest/api/app) |
| `~/Library/Application Support/Antigravity IDE/Cache`<br>`~/Library/Application Support/Antigravity IDE/CachedConfigurations`<br>`~/Library/Application Support/Antigravity IDE/CachedData`<br>`~/Library/Application Support/Antigravity IDE/CachedExtensionVSIXs`<br>`~/Library/Application Support/Antigravity IDE/CachedProfilesData`<br>`~/Library/Application Support/Antigravity IDE/Code Cache`<br>`~/Library/Application Support/Antigravity IDE/logs` | the program itself: `Antigravity IDE.app/Contents/Resources/app/out`<br>[documentation](https://www.electronjs.org/docs/latest/api/app) |
| `~/Library/Application Support/Antigravity/Cache`<br>`~/Library/Application Support/Antigravity/Code Cache` | [documentation](https://www.electronjs.org/docs/latest/api/app)<br>[source code](https://github.com/chromium/chromium/blob/main/content/browser/storage_partition_impl.cc) |
| `~/Library/Application Support/Claude/claude-code-sessions`<br>`~/Library/Application Support/Claude/local-agent-mode-sessions`<br>`~/Library/Application Support/Claude/scratch-workspaces`<br>`~/Library/Application Support/Claude/vm_bundles` | [documentation](https://claude.com/docs/third-party/claude-desktop/data-storage) |
| `~/Library/Application Support/Claude/Code Cache` | [source code](https://github.com/chromium/chromium/blob/main/content/browser/storage_partition_impl.cc) |
| `~/Library/Application Support/Claude/simulator-builds` | the program itself: `Claude.app/Contents/Resources/app.asar` |
| `~/Library/Application Support/Code/Cache`<br>`~/Library/Application Support/Code/CachedConfigurations`<br>`~/Library/Application Support/Code/CachedData`<br>`~/Library/Application Support/Code/CachedExtensionVSIXs`<br>`~/Library/Application Support/Code/CachedProfilesData`<br>`~/Library/Application Support/Code/Code Cache`<br>`~/Library/Application Support/Code/logs` | [source code](https://github.com/microsoft/vscode/blob/main/src/vs/platform/environment/common/environmentService.ts)<br>[source code](https://github.com/microsoft/vscode/blob/main/src/vs/platform/userDataProfile/common/userDataProfile.ts)<br>[source code](https://github.com/microsoft/vscode/blob/main/src/vs/workbench/services/configuration/common/configurationCache.ts)<br>[source code](https://github.com/microsoft/vscode/blob/main/src/mainImpl.ts)<br>[documentation](https://www.electronjs.org/docs/latest/api/app) |
| `~/Library/Application Support/Codex/Cache`<br>`~/Library/Application Support/Codex/Code Cache`<br>`~/Library/Caches/Codex` | the program itself: `ChatGPT.app/Contents/Resources/app.asar`<br>[source code](https://github.com/chromium/chromium/blob/main/chrome/common/chrome_paths_mac.mm)<br>[source code](https://github.com/chromium/chromium/blob/main/content/browser/storage_partition_impl.cc) |
| `~/Library/Caches/.wrangler` | [source code](https://github.com/cloudflare/workers-sdk/blob/main/packages/workers-utils/src/global-wrangler-config-path.ts) |
| `~/Library/Caches/@opencodedesktop-updater` | the program itself: `OpenCode.app/Contents/Resources/app-update.yml`<br>[source code](https://github.com/electron-userland/electron-builder/blob/master/packages/electron-updater/src/AppAdapter.ts) |
| `~/Library/Caches/cargo-xwin` | [source code](https://github.com/rust-cross/cargo-xwin/blob/main/src/options.rs)<br>[documentation](https://docs.rs/dirs/latest/dirs/fn.cache_dir.html) |
| `~/Library/Caches/claude-cli-nodejs` | the program itself: `claude` |
| `~/Library/Caches/com.anthropic.claudefordesktop` | [documentation](https://developer.apple.com/library/archive/documentation/FileManagement/Conceptual/FileSystemProgrammingGuide/FileSystemOverview/FileSystemOverview.html) |
| `~/Library/Caches/com.anthropic.claudefordesktop.ShipIt` | [source code](https://github.com/Squirrel/Squirrel.Mac/blob/master/Squirrel/SQRLShipItLauncher.m)<br>[documentation](https://www.electronjs.org/docs/latest/api/auto-updater) |
| `~/Library/Caches/com.google.antigravity` | the program itself: `Antigravity.app/Contents/Resources/app-update.yml` |
| `~/Library/Caches/dotslash` | [source code](https://github.com/facebook/dotslash/blob/main/src/dotslash_cache.rs) |
| `~/Library/Caches/electron` | [documentation](https://www.electronjs.org/docs/latest/tutorial/installation) |
| `~/Library/Caches/go-build` | [source code](https://github.com/golang/go/blob/master/src/cmd/go/internal/cache/default.go)<br>[documentation](https://pkg.go.dev/os#UserCacheDir) |
| `~/Library/Caches/Homebrew` | [documentation](https://docs.brew.sh/Manpage) |
| `~/Library/Caches/ms-playwright` | [documentation](https://playwright.dev/docs/browsers) |
| `~/Library/Caches/ms-playwright-go` | [source code](https://github.com/playwright-community/playwright-go/blob/main/run.go) |
| `~/Library/Caches/node-gyp` | [source code](https://github.com/nodejs/node-gyp/blob/main/bin/node-gyp.js)<br>[source code](https://github.com/sindresorhus/env-paths/blob/main/index.js) |
| `~/Library/Caches/org.swift.swiftpm` | [source code](https://github.com/swiftlang/swift-package-manager/blob/main/Sources/Basics/FileSystem/FileSystem+Extensions.swift) |
| `~/Library/Caches/pip` | [documentation](https://pip.pypa.io/en/stable/topics/caching/) |
| `~/Library/Caches/pnpm` | [documentation](https://pnpm.io/settings/other) |
| `~/Library/Caches/Sparkle_generate_appcast` | [source code](https://github.com/sparkle-project/Sparkle/blob/2.x/generate_appcast/main.swift) |
| `~/Library/Caches/typescript` | [source code](https://github.com/microsoft/TypeScript/blob/v5.9.3/src/tsserver/nodeServer.ts) |
| `~/Library/Caches/Yarn` | [source code](https://github.com/yarnpkg/yarn/blob/master/src/util/user-dirs.js) |
| `~/Library/Developer/DVTDownloads` | the program itself: `Xcode.app/Contents/Frameworks/IDESimulatorFoundation.framework` |
| `~/Library/Developer/Xcode/DocumentationCache`<br>`~/Library/Developer/Xcode/DocumentationIndex` | the program itself: `Xcode.app/Contents/SharedFrameworks/DVTFoundation.framework` |
| `~/Library/Developer/Xcode/iOS DeviceSupport`<br>`~/Library/Developer/Xcode/tvOS DeviceSupport`<br>`~/Library/Developer/Xcode/watchOS DeviceSupport`<br>`~/Library/Developer/Xcode/XROS DeviceSupport` | the program itself: `Xcode.app/Contents/SharedFrameworks/LLDB.framework` |
| `~/Library/Developer/XCTestDevices` | the program itself: `Xcode.app/Contents/SharedFrameworks/DVTSystemPrerequisites.framework` |
| `~/Library/Logs/Claude` | [documentation](https://modelcontextprotocol.io/docs/tools/debugging) |
| `~/Library/pnpm/store` | [documentation](https://github.com/pnpm/pnpm.io/blob/main/docs/settings/store.md) |
