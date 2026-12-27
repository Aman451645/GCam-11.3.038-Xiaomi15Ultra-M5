# Pixel Camera 11.3.038 — Xiaomi 15 Ultra Port (Milestone 5)

Complete reverse-engineering, decompilation, and reproducible patching workspace for **Google Pixel Camera `11.3.038.1034874806.21`** (`com.google.android.GoogleCamera`, `versionCode 69858666`, `arm64-v8a`), ported to **Xiaomi 15 Ultra (`25010PN30I` / `xuanyuan`, Snapdragon 8 Elite `SM8750`, HyperOS 2/3/4, Android 14–17)**.

---

## Porting Progress

| Milestone | Status | Key Changes & Fixed Crashes |
|---|---|---|
| **Milestone 1** | Verified | Spoofed `vop.b()` → built-in non-Tensor profile (`vop.a = true`, `InitParams.allow_unknown_devices = true`, CPU Wiener HDR+); patched `rrw.E()` fallback, disabled `GxpUtils` & GXP/Walnut/Sideline/Update/Rear-DDepth flags; unlocked built-in **Developer Settings** (`rie.smali`); renamed package to `org.codeaurora.snapcam`; merged `libgcastartup.so`, `assets/camera_vkp/`, `libcyclops.so`, `liblightcycle.so`, `libsmartcapture_native.so`. ([Changelog](analysis/MILESTONE_1_CHANGELOG.md)) |
| **Milestone 2** | Verified | Patched `libgcastartup.so` @ `0x641da3c` (`tbz w9, #0` → `nop`) so `AionContext` returns gracefully with `valid_ = false` when Pixel's `lib_aion_buffer.so` is absent; merged non-TPU Portrait (`split_portrait_asset_module.apk`, 7 models), Hotshot, and SmartZoom modules. ([Changelog](analysis/MILESTONE_2_CHANGELOG.md)) |
| **Milestone 3** | Verified | Filtered `vkw.a()` and `vac.a()` to Xiaomi 15 Ultra's verified 6-lens optical matrix (`"0"`–`"5"`), mapped each lens to a unique GCam `SensorId` in `aais.r()` (`"0"`→`kRearLogical`, `"1"`→`kFrontRegular`, `"2"`→`kRearRegular`, `"3"`→`kRearUltrawide`, `"4"`→`kRearTelephoto`, `"5"`→`kRearTelephotoRemosaicked`), disabled `camera.uw_binning_supported`. ([Changelog](analysis/MILESTONE_3_CHANGELOG.md)) |
| **Milestone 4** | Verified | Fixed Qualcomm SM8750 `RAW10`/`RAW12` → `RAW_SENSOR (32)` fallback (`qdc.d`, `qdc.a`, `qfm.a`), stripped emulator `USAGE_CPU_WRITE_OFTEN` (`0x30`) on RAW `ImageReader` (`ptu.smali`), disabled 4-stream `use_physical_raw` (`ksv.smali`), fixed quad-lens Main Wide selection in `tgx.n()`, disabled Pixel OIS API v3 / ISP postview / PSL Shasta / EdgeTPU flags (`kqt`, `kqx`, `krh`, `kpb`), and added `GCamX15U` Logcat diagnostics (`ixq.smali`). ([Changelog](analysis/MILESTONE_4_CHANGELOG.md)) |
| **Milestone 5** | **Latest** | Added **Android 14–17 compatibility** (`minSdkVersion` `37` → `34`, reflective/safe `Build.VERSION.SDK_INT_FULL` in `li.smali` & `hmc.smali`, stripped `com.android.device.restriction`); completed **`RAW_SENSOR (32)` parity** (`qby.i()`, `ozd.smali` FastMomentsHdr, `phc.smali` sizing fallback); unlocked **RAW/DNG toggle** (`kqt.bC = true`) and **Astrophotography** (`krj.E = true`); merged zero-TPU CPU HDR+/AWB assets (`awb_multi_cluts.bin`, `deblur_*`, `hawk_*`) from `split_hdrplus_asset_module_p22.apk`. ([Changelog](analysis/MILESTONE_5_CHANGELOG.md)) |

---

## Repository & Release Assets (Complete Bundle — Zero Files Omitted)

Because GitHub rejects git objects over 100 MB (15 of the 79 stock APKs range from 125 MB to 370 MB, totaling 3.70 GB), all files are hosted across Git + GitHub Releases and cryptographically indexed in [`SHA256SUMS.txt`](SHA256SUMS.txt) and [`analysis/stock_bundle_manifest.json`](analysis/stock_bundle_manifest.json):

| Location | Contents |
|---|---|
| **Git (`main` branch)** | Complete `base_apktool/` (`apktool 3.0.3` decode), complete `base_jadx/` (`jadx 1.5.7` Java decompilation — 22,139 `.java` files, Windows-safe filenames), `analysis/` (Milestones 1–5, HAL profile, native audit, symbol tables), `bundle_meta/` (`info.json`, `icon.png`, `APKM_installer.url`, `META-INF/`), `scripts/`, `SHA256SUMS.txt` |
| **GitHub Release `v11.3.038-M5`** | Signed standalone APK: `GCam_11.3.038_Xiaomi15Ultra_M5_snapcam.apk` + SHA-256 |
| **GitHub Release `stock-v11.3.038`** | All **79 original stock APKs** (`base.apk` + 78 `split_*.apk`) + bundle metadata (3.70 GB complete mirror) |

---

## Building Locally (Windows & Linux)

1. Restore and SHA-256 verify all 79 stock APKs into `./splits/`:
   ```bash
   python scripts/fetch_splits.py
   ```
2. Place `apktool_3.0.3.jar` in `./tools/apktool_3.0.3.jar` (or pass `--apktool-jar`), ensure `zipalign` & `apksigner` are on `PATH` or in your Android SDK `build-tools`, and run:
   ```bash
   python scripts/build_xiaomi15ultra.py
   ```
   Output signed APK: `dist/GCam_11.3.038_Xiaomi15Ultra_M5_snapcam.apk`
