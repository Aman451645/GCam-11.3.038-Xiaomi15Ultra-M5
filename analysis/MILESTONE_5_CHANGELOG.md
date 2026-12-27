# Milestone 5 — Android 14–17 Compatibility, Complete `RAW_SENSOR (32)` Parity, CPU HDR+ Assets & Settings Unlocks

## Audit Findings Beyond Milestone 4
A full decompiled bytecode + native binary audit (`base_jadx/`, `base_apktool/`, `libgcastartup.so`, and all 78 split APKs) identified several compatibility and feature gaps left open after Milestone 4:

1. **Android 14 / 15 / 16 Compatibility (`minSdkVersion=37` & `Build.VERSION.SDK_INT_FULL`):**
   - Stock `apktool.yml` required `minSdkVersion: 37` (Android 17 DEV), blocking installation on HyperOS 2/3 (Android 14–16).
   - `hmc.a()` (`SettingsThemeHelper`) and `li.a()` (called by `RecyclerView`) directly read `Build.VERSION.SDK_INT_FULL`, a field introduced in Android 16 (API 36) that throws `NoSuchFieldError` on Android 14/15 (`API 34/35`).
   - `AndroidManifest.xml` included `<meta-data android:name="com.android.device.restriction" .../>` restricting brand/deviceName strictly to Google Pixels.
2. **Remaining `RAW10`/`RAW12`-only FrameServer & Moments Checks (`RAW_SENSOR 32` Gaps):**
   - `qby.i(Lvfc;)Z` (used by `nhj`, `qbh`, `qia`, `qib` for FrameServer stream selection and unused RAW buffer release) still only accepted formats `37` (`RAW10`) and `38` (`RAW12`), excluding `32` (`RAW_SENSOR`).
   - `ozd.smali` (FastMomentsHdr / Top Shot) explicitly threw `IllegalStateException("Wrong format for input ImageProxy. Got %s, expected RAW10 or RAW12 (%s)")` on format `32`.
   - `phc.smali` (`phf$lambda`) queried `noj.I(vknVar, 37, true)` without falling back to `32` (`RAW_SENSOR`) when `RAW10` sizes were empty.
3. **Hidden RAW/DNG Toggle & Astrophotography on `vop.a`:**
   - On `vop.a` (generic profile), `kqt.bC` (`camera.enable_raw_setting`) was never enabled, causing `rie.java:84` to hide the native **RAW/JPEG+DNG** setting (`pref_camera_raw_output_option_available_key`).
   - `krj.E` (`camera.hollywood` / Night Sight Astrophotography) defaulted to `false` under `adbq.i()`.
4. **CPU-Safe HDR+ / AWB Assets Not Yet Merged:**
   - Scanning all `.tflite` models inside `split_hdrplus_asset_module_p22.apk` confirmed `awb_multi_cluts.bin`, `deblur_04_20_2023_v0.tflite.uncompressed`, `deblur_06_20_2023_pwcnet_v0.tflite.uncompressed`, `hawk_05_18_2023_pwcnet_v0_transformed.tflite.uncompressed`, and `hawk_06_15_2022_v1.tflite.uncompressed` contain **zero** EdgeTPU/Darwinn custom ops.

---

## Milestone 5 Changes (`scripts/build_xiaomi15ultra.py`)
1. **Android 14–17 Support:**
   - Lowered `minSdkVersion` from `37` to `34` in `apktool.yml` (keeping `targetSdkVersion: 37`).
   - Patched `li.a()` to read `Build.VERSION.SDK_INT_FULL` via safe reflection only on API ≥ 36 and return `Build.VERSION.SDK_INT * 100000` on API < 36.
   - Patched `hmc.a()` to call `Lli;->a()I`, eliminating all direct `SDK_INT_FULL` bytecode field references.
   - Stripped `<meta-data android:name="com.android.device.restriction" .../>` from `AndroidManifest.xml`.
2. **Complete `RAW_SENSOR (32)` Pipeline Parity:**
   - `smali/qby.smali` (`qby.i()`): Added `0x20` (`32`) alongside `0x25` (`37`) and `0x26` (`38`).
   - `smali_classes2/ozd.smali`: Added `0x20` (`32`) acceptance in FastMomentsHdr's input ImageProxy check.
   - `smali/phc.smali`: Added `noj.I(vknVar, 37, true)` → `noj.I(vknVar, 32, true)` fallback for analysis/viewfinder sizing.
3. **Settings & Feature Unlocks (`smali_classes2/ksv.smali`):**
   - Enabled `kqt.bC` (`camera.enable_raw_setting = true`) and `krj.E` (`camera.hollywood = true`) inside `vop.a`.
4. **CPU-Safe HDR+ / AWB Split Assets Merged (`split_hdrplus_asset_module_p22.apk`):**
   - Merged `assets/awb/default_target/default_camera/awb_multi_cluts.bin` and the 4 non-TPU CPU deblur/fusion-zoom `.tflite.uncompressed` models (kept stored uncompressed in `apktool.yml` for `AssetManager.openFd()`).
5. **Cross-Platform Builder:**
   - Updated `scripts/build_xiaomi15ultra.py` for both Windows and Linux (`apktool_3.0.3.jar`, Android SDK `zipalign`/`apksigner` auto-discovery, Windows-escaped `con#.smali`/`aux#.smali`/`prn#.smali`/`nul#.smali` compatibility).
6. **App Label & Artifact:**
   - App Label: `GCam 11.3 X15U M5` (`org.codeaurora.snapcam`)
   - Output signed APK: `dist/GCam_11.3.038_Xiaomi15Ultra_M5_snapcam.apk`
