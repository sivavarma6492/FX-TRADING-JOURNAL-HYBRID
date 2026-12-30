# Android build

The latest paired React workspace is already embedded in android/assets. The independent offline/direct application shell remains, with its own existing capabilities. No Windows WebView2 host can run on Android; the mobile viewer and pairing use Android activities and their existing providers.

## Build from source checkout (no prior installed APK needed)
Install JDK 17 or later, Android Studio/SDK platform 35 and build-tools 35.0.0, Python 3.12 and Node.js 24. Open a terminal in repository root:

    cd android/paired-frontend
    npm ci --ignore-scripts --legacy-peer-deps
    npm run build
    cd ../..
    python tools/prepare_android_assets.py
    python tools/build_android.py "$ANDROID_HOME" --editable

Windows PowerShell: replace "$ANDROID_HOME" with "$env:ANDROID_HOME". If SDK is elsewhere, quote its full path. Build output: stage/android/FX-Journal-7.2.1-unsigned.apk. To build the published default assets directly (no Node build), run the same builder without --editable. To update the default assets in Git, use python tools/prepare_android_assets.py --publish after building the UI.

The default preserves the recovered original compatible classes.dex while compiling the current extension Java files. The reconstructed Java core is provided in native-source-reconstructed; exact equivalence to the historical binary is not established. For an opt-in experimental all-Java compile, add --from-source. Do not use that path to replace a personal APK before demo testing its pairing, local storage and broker access.

## Sign on your own computer
Use apksigner from your Android SDK build-tools 35.0.0. For in-place updates, use the same old private signing keystore as the installed app. Do not store the keystore/password here or in public GitHub. For a fresh installation, create and securely back up your own key (Android Studio or keytool). Example, with placeholders:

    apksigner sign --ks /private/path/to/your-key.jks --out FX-Journal-7.2.1.apk stage/android/FX-Journal-7.2.1-unsigned.apk
    apksigner verify --verbose FX-Journal-7.2.1.apk

The signing tool prompts for the key password; do not put it in shell history. Install the signed APK on a test phone first. Back up a previous installation and do not uninstall to bypass an incompatible signature.

## GitHub Actions
After pushing, open Actions > Android unsigned APK > Run workflow. Compatibility mode is the default. GitHub will provide the unsigned build as a workflow artifact if the build succeeds. No credentials or signing secrets are needed for this workflow. The optional reconstructed-native build is not established production parity.
