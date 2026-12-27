#!/usr/bin/env python3
"""
Milestone 5 patcher & standalone APK builder for Pixel Camera 11.3.038 -> Xiaomi 15 Ultra
(25010PN30I / xuanyuan, Snapdragon 8 Elite SM8750, HyperOS 2/3/4, Android 14-17).

Cross-platform (Windows & Linux). Leaves base_apktool/ untouched and performs
all edits inside build/work/.
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PKG_OLD = "com.google.android.GoogleCamera"
PKG_NEW = "org.codeaurora.snapcam"
APP_LABEL = "GCam 11.3 X15U M5"
MIN_SDK_TARGET = "34"


def lp(path: Path) -> Path:
    """Return a Windows extended-length path (\\\\?\\...) so deep smali trees never hit MAX_PATH."""
    if os.name != "nt":
        return path
    s = os.path.abspath(str(path))
    if s.startswith("\\\\?\\"):
        return Path(s)
    if s.startswith("\\\\"):
        return Path("\\\\?\\UNC\\" + s[2:])
    return Path("\\\\?\\" + s)


def resolve_default_splits_dir() -> Path:
    """Return ./splits if base.apk exists there, otherwise repository root."""
    splits_sub = REPO_ROOT / "splits"
    if (splits_sub / "base.apk").exists():
        return splits_sub
    return REPO_ROOT


def find_apktool_jar(explicit: Path | None) -> Path:
    """Locate apktool_3.0.3.jar across CLI flag, env, repo tools/, or Linux fallback."""
    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(explicit)
    if env_val := os.environ.get("APKTOOL_JAR"):
        candidates.append(Path(env_val))
    candidates.extend(
        [
            REPO_ROOT / "tools" / "apktool_3.0.3.jar",
            Path("/home/antigravity/tools/apktool_3.0.3.jar"),
        ]
    )
    for cand in candidates:
        if cand.is_file():
            return cand
    raise FileNotFoundError(
        "Could not locate apktool_3.0.3.jar. Pass --apktool-jar or place it in ./tools/."
    )


def find_sdk_tool(name: str) -> str:
    """Locate an Android SDK build-tool binary (zipalign, apksigner) on PATH or SDK build-tools."""
    names = [f"{name}.bat", f"{name}.exe", name] if os.name == "nt" else [name]
    for candidate_name in names:
        if found := shutil.which(candidate_name):
            return found

    sdk_roots = []
    for env_var in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        if val := os.environ.get(env_var):
            sdk_roots.append(Path(val))
    if os.name == "nt" and (local_app := os.environ.get("LOCALAPPDATA")):
        sdk_roots.append(Path(local_app) / "Android" / "Sdk")
    else:
        sdk_roots.append(Path.home() / "Android" / "Sdk")

    for sdk in sdk_roots:
        bt_dir = sdk / "build-tools"
        if not bt_dir.is_dir():
            continue
        versions = sorted((p for p in bt_dir.iterdir() if p.is_dir()), reverse=True)
        for ver_dir in versions:
            for candidate_name in names:
                tool_path = ver_dir / candidate_name
                if tool_path.is_file():
                    return str(tool_path)
    raise FileNotFoundError(f"Could not find Android build-tool '{name}' on PATH or in Android SDK.")


def must_replace(path: Path, old: str, new: str, label: str) -> None:
    """Replace an exact single occurrence of `old` with `new`, failing loudly if missing/ambiguous."""
    p = lp(path)
    text = p.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"[{label}] Expected 1 match in {path}, found {count}")
    p.write_text(text.replace(old, new, 1), encoding="utf-8")
    print(f"  [OK] {label}")


def must_regex_sub(path: Path, pattern: str, replacement: str, label: str) -> None:
    """Replace a single regex match with DOTALL semantics."""
    p = lp(path)
    text = p.read_text(encoding="utf-8")
    new_text, count = re.subn(pattern, replacement, text, count=1, flags=re.DOTALL)
    if count != 1:
        raise RuntimeError(f"[{label}] Expected 1 regex match in {path}, found {count}")
    p.write_text(new_text, encoding="utf-8")
    print(f"  [OK] {label}")


def patch_device_profile_and_flags(work: Path) -> None:
    """Milestone 1-4 + M5 device spoofing, Pixel HW/TPU disables, Developer Settings, RAW & Astro."""
    print("Applying device profile & feature-flag smali patches...")

    # 1. vop.b() -> built-in generic non-Tensor profile (vop.a = true)
    must_regex_sub(
        work / "smali" / "vop.smali",
        r"\.method public static b\(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;\)Lvop;.*?\.end method",
        """.method public static b(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Lvop;
    .locals 3

    new-instance v0, Lvop;

    const-wide v1, -0x7c963b3dec50fbe5L

    invoke-direct {v0, v1, v2, v1, v2}, Lvop;-><init>(JJ)V

    return-object v0
.end method""",
        "vop.b() -> generic non-Tensor profile (vop.a = true)",
    )

    # 2. rrw.E() -> fallback to noi.a instead of throwing "Device is not recognizable. Aborting."
    must_replace(
        work / "smali" / "rrw.smali",
        """    new-instance p0, Lynx;

    const-string v0, "Device is not recognizable. Aborting."

    invoke-direct {p0, v0}, Lynx;-><init>(Ljava/lang/String;)V

    throw p0""",
        """    sget-object p0, Lnoi;->a:Lnoi;

    goto :goto_0""",
        "rrw.E() fallback to noi.a",
    )

    # 3. GxpUtils -> disable Pixel Tensor GXP DSP probing completely
    gxp_path = work / "smali" / "com" / "google" / "android" / "apps" / "camera" / "jni" / "gxp" / "GxpUtils.smali"
    must_replace(
        gxp_path,
        """    const/4 v0, 0x1

    sput-boolean v0, Lcom/google/android/apps/camera/jni/gxp/GxpUtils;->a:Z""",
        """    const/4 v0, 0x0

    sput-boolean v0, Lcom/google/android/apps/camera/jni/gxp/GxpUtils;->a:Z""",
        "GxpUtils.<clinit> disable GXP",
    )
    must_regex_sub(
        gxp_path,
        r"\.method public static declared-synchronized a\(\)Z.*?\.end method",
        """.method public static declared-synchronized a()Z
    .locals 1

    const/4 v0, 0x0

    return v0
.end method""",
        "GxpUtils.a() -> always return false",
    )

    # 4. rie.smali -> unlock built-in Developer Settings menu
    must_replace(
        work / "smali_classes2" / "rie.smali",
        """    const-string v3, "pref_category_developer"

    invoke-interface {v1, v3}, Ljava/util/List;->add(Ljava/lang/Object;)Z""",
        """    # Unlocked Developer Settings for Xiaomi 15 Ultra port tuning""",
        "rie.smali unlock Developer Settings",
    )

    # 5. kqt.smali -> disable rear ddepth, Play update, Pixel HAL sideline, and Pixel OIS API v3
    kqt_path = work / "smali" / "kqt.smali"
    must_replace(
        kqt_path,
        """    sget-object v5, Lkqt;->aT:Lkqi;

    invoke-virtual {p0, v5, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v5, Lkqt;->aT:Lkqi;

    invoke-virtual {p0, v5, v4}, Lksv;->l(Lkqi;Z)V""",
        "kqt.a() camera.ddepth_rear = false",
    )
    must_replace(
        kqt_path,
        """    sget-object v3, Lkqt;->bh:Lkqi;

    invoke-virtual {p2, v8}, Lksp;->a(Lksp;)Z

    move-result v5

    invoke-virtual {p0, v3, v5}, Lksv;->l(Lkqi;Z)V

    sget-object v3, Lkqt;->bi:Lkqi;

    invoke-virtual {p2, v0}, Lksp;->a(Lksp;)Z

    move-result p2

    invoke-virtual {p0, v3, p2}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v3, Lkqt;->bh:Lkqi;

    invoke-virtual {p0, v3, v4}, Lksv;->l(Lkqi;Z)V

    sget-object v3, Lkqt;->bi:Lkqi;

    invoke-virtual {p0, v3, v4}, Lksv;->l(Lkqi;Z)V""",
        "kqt.a() disable in-app update & Pixel HAL sideline",
    )
    must_replace(
        kqt_path,
        """    sget-object v0, Lkqt;->az:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v0, Lkqt;->az:Lkqi;

    invoke-virtual {p0, v0, v4}, Lksv;->l(Lkqi;Z)V""",
        "kqt.a() ois_api_supported = false",
    )

    # 6. kqx.smali -> disable GXP restart, Walnut ML, UW binning, Shasta PSL, ISP postview, ultra-short
    kqx_path = work / "smali" / "kqx.smali"
    must_replace(
        kqx_path,
        """    sget-object v0, Lkqx;->O:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v0, Lkqx;->O:Lkqi;

    invoke-virtual {p0, v0, v3}, Lksv;->l(Lkqi;Z)V""",
        "kqx.a() camera.hdr_gxp.RESTART = false",
    )
    must_replace(
        kqx_path,
        """    sget-object p1, Lkqx;->aC:Lkqi;

    invoke-virtual {p0, p1, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object p1, Lkqx;->aC:Lkqi;

    invoke-virtual {p0, p1, v4}, Lksv;->l(Lkqi;Z)V""",
        "kqx.a() gcam.walnut_ml = false",
    )
    must_replace(
        kqx_path,
        """    sget-object p1, Lkqx;->bt:Lkqi;

    invoke-virtual {p0, p1, v1}, Lksv;->t(Lkqi;Z)V""",
        """    sget-object p1, Lkqx;->bt:Lkqi;

    invoke-virtual {p0, p1, v4}, Lksv;->t(Lkqi;Z)V""",
        "kqx.a() camera.uw_binning_supported = false",
    )
    must_replace(
        kqx_path,
        """    sget-object v0, Lkqx;->U:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v0, Lkqx;->U:Lkqi;

    invoke-virtual {p0, v0, v4}, Lksv;->l(Lkqi;Z)V""",
        "kqx.a() camera.shasta_psl = false",
    )
    must_replace(
        kqx_path,
        """    sget-object v0, Lkqx;->ag:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->l(Lkqi;Z)V

    sget-object v0, Lkqx;->ah:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v0, Lkqx;->ag:Lkqi;

    invoke-virtual {p0, v0, v4}, Lksv;->l(Lkqi;Z)V

    sget-object v0, Lkqx;->ah:Lkqi;

    invoke-virtual {p0, v0, v4}, Lksv;->l(Lkqi;Z)V""",
        "kqx.a() camera.enable_isp_postview(_psl) = false",
    )
    must_replace(
        kqx_path,
        """    sget-object v0, Lkqx;->ao:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v0, Lkqx;->ao:Lkqi;

    invoke-virtual {p0, v0, v4}, Lksv;->l(Lkqi;Z)V""",
        "kqx.a() camera.include_ultra_short_frame = false",
    )

    # 7. krh / kpb EdgeTPU flags disabled
    krh_path = work / "smali" / "krh.smali"
    must_replace(
        krh_path,
        """    sget-object v0, Lkrh;->q:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v0, Lkrh;->q:Lkqi;

    invoke-virtual {p0, v0, v2}, Lksv;->l(Lkqi;Z)V""",
        "krh.a() camera.mts_sc_accel_tpu = false",
    )
    must_replace(
        krh_path,
        """    sget-object v0, Lkrh;->O:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->l(Lkqi;Z)V""",
        """    sget-object v0, Lkrh;->O:Lkqi;

    invoke-virtual {p0, v0, v2}, Lksv;->l(Lkqi;Z)V""",
        "krh.a() camera.mts_nima_aesthetic_tpu = false",
    )
    must_replace(
        work / "smali" / "kpb.smali",
        """    sget-object v0, Lkpb;->R:Lkqi;

    invoke-virtual {p0, v0, v1}, Lksv;->t(Lkqi;Z)V""",
        """    sget-object v0, Lkpb;->R:Lkqi;

    const/4 v2, 0x0

    invoke-virtual {p0, v0, v2}, Lksv;->t(Lkqi;Z)V""",
        "kpb.a() camera.cottage_use_tpu = false",
    )

    # 8. ksq.smali -> rename SpecialTypesProvider authority
    must_replace(
        work / "smali" / "ksq.smali",
        'const-string v5, "com.google.android.apps.camera.specialtypes.SpecialTypesProvider"',
        f'const-string v5, "{PKG_NEW}.specialtypes.SpecialTypesProvider"',
        "ksq.smali rename SpecialTypesProvider authority",
    )

    # 9. ksv.smali -> disable use_physical_raw (M4) + unlock RAW/DNG setting & Astrophotography (M5)
    ksv_path = work / "smali_classes2" / "ksv.smali"
    must_replace(
        ksv_path,
        """    :cond_c
    iget-boolean v0, p2, Lvop;->a:Z

    if-eqz v0, :cond_d

    sget-object p1, Lkqt;->aP:Lkqi;

    invoke-virtual {p0, p1, v7}, Lksv;->k(Lkqi;Z)V""",
        """    :cond_c
    iget-boolean v0, p2, Lvop;->a:Z

    if-eqz v0, :cond_d

    sget-object p1, Lkqt;->aP:Lkqi;

    invoke-virtual {p0, p1, v6}, Lksv;->k(Lkqi;Z)V""",
        "ksv.smali disable use_physical_raw (kqt.aP = false) on vop.a",
    )
    must_replace(
        ksv_path,
        """    sget-object p1, Lkqt;->bo:Lkqi;

    invoke-virtual {p0, p1, v6}, Lksv;->k(Lkqi;Z)V

    goto/16 :goto_2""",
        """    sget-object p1, Lkqt;->bo:Lkqi;

    invoke-virtual {p0, p1, v6}, Lksv;->k(Lkqi;Z)V

    # Milestone 5: unlock native RAW/DNG toggle in Settings & Night Sight Astrophotography
    sget-object p1, Lkqt;->bC:Lkqi;

    invoke-virtual {p0, p1, v7}, Lksv;->s(Lkqi;Z)V

    sget-object p1, Lkrj;->E:Lkqi;

    invoke-virtual {p0, p1, v7}, Lksv;->k(Lkqi;Z)V

    goto/16 :goto_2""",
        "ksv.smali M5 unlock RAW setting (kqt.bC) & Astrophotography (krj.E)",
    )


def patch_xiaomi_optics_and_raw(work: Path) -> None:
    """Milestone 3-4 + M5 Xiaomi 15 Ultra 6-lens SensorId mapping & complete RAW_SENSOR (32) parity."""
    print("Applying Xiaomi 15 Ultra optics & SM8750 RAW_SENSOR (32) patches...")

    # 1. vkw.a() -> keep Xiaomi 15 Ultra's verified 6-lens matrix ("0".."5")
    must_replace(
        work / "smali_classes2" / "vkw.smali",
        """.method public final a()Ljava/util/List;
    .locals 5

    :try_start_0
    iget-object v0, p0, Lvkw;->a:Landroid/hardware/camera2/CameraManager;

    invoke-virtual {v0}, Landroid/hardware/camera2/CameraManager;->getCameraIdList()[Ljava/lang/String;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/Object;->getClass()Ljava/lang/Class;

    array-length v1, v0

    if-eqz v1, :cond_1

    new-instance v2, Ljava/util/ArrayList;

    invoke-direct {v2, v1}, Ljava/util/ArrayList;-><init>(I)V

    const/4 v3, 0x0

    :goto_0
    if-ge v3, v1, :cond_0

    aget-object v4, v0, v3

    invoke-static {v4}, Lvkq;->b(Ljava/lang/String;)Lvkq;

    move-result-object v4

    invoke-interface {v2, v4}, Ljava/util/List;->add(Ljava/lang/Object;)Z

    add-int/lit8 v3, v3, 0x1

    goto :goto_0

    :cond_0
    invoke-static {v2}, Lyuu;->j(Ljava/util/Collection;)Lyuu;

    move-result-object p0

    return-object p0""",
        """.method public final a()Ljava/util/List;
    .locals 6

    :try_start_0
    iget-object v0, p0, Lvkw;->a:Landroid/hardware/camera2/CameraManager;

    invoke-virtual {v0}, Landroid/hardware/camera2/CameraManager;->getCameraIdList()[Ljava/lang/String;

    move-result-object v0

    invoke-virtual {v0}, Ljava/lang/Object;->getClass()Ljava/lang/Class;

    array-length v1, v0

    if-eqz v1, :cond_1

    new-instance v2, Ljava/util/ArrayList;

    invoke-direct {v2, v1}, Ljava/util/ArrayList;-><init>(I)V

    const/4 v3, 0x0

    :goto_0
    if-ge v3, v1, :cond_0

    aget-object v4, v0, v3

    const-string v5, "0"

    invoke-virtual {v5, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-nez v5, :cond_x15u_keep

    const-string v5, "1"

    invoke-virtual {v5, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-nez v5, :cond_x15u_keep

    const-string v5, "2"

    invoke-virtual {v5, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-nez v5, :cond_x15u_keep

    const-string v5, "3"

    invoke-virtual {v5, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-nez v5, :cond_x15u_keep

    const-string v5, "4"

    invoke-virtual {v5, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-nez v5, :cond_x15u_keep

    const-string v5, "5"

    invoke-virtual {v5, v4}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v5

    if-eqz v5, :cond_x15u_next

    :cond_x15u_keep
    invoke-static {v4}, Lvkq;->b(Ljava/lang/String;)Lvkq;

    move-result-object v4

    invoke-interface {v2, v4}, Ljava/util/List;->add(Ljava/lang/Object;)Z

    :cond_x15u_next
    add-int/lit8 v3, v3, 0x1

    goto :goto_0

    :cond_0
    invoke-interface {v2}, Ljava/util/List;->isEmpty()Z

    move-result v3

    if-eqz v3, :cond_x15u_done

    const/4 v3, 0x0

    :goto_x15u_fb
    if-ge v3, v1, :cond_x15u_done

    aget-object v4, v0, v3

    invoke-static {v4}, Lvkq;->b(Ljava/lang/String;)Lvkq;

    move-result-object v4

    invoke-interface {v2, v4}, Ljava/util/List;->add(Ljava/lang/Object;)Z

    add-int/lit8 v3, v3, 0x1

    goto :goto_x15u_fb

    :cond_x15u_done
    invoke-static {v2}, Lyuu;->j(Ljava/util/Collection;)Lyuu;

    move-result-object p0

    return-object p0""",
        "vkw.a() filter camera IDs to Xiaomi 15 Ultra matrix (0..5)",
    )

    # 2. vac.a() -> filter physical sub-camera IDs to 0..5
    must_replace(
        work / "smali" / "vac.smali",
        """    iget-object v2, v2, Lpo;->a:Ljava/lang/String;

    new-instance v3, Lvkq;

    :try_start_0
    invoke-static {v2}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result v4

    invoke-static {v4}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v4
    :try_end_0
    .catch Ljava/lang/NumberFormatException; {:try_start_0 .. :try_end_0} :catch_0

    goto :goto_1

    :catch_0
    const/4 v4, 0x0

    :goto_1
    invoke-direct {v3, v4, v2}, Lvkq;-><init>(Ljava/lang/Integer;Ljava/lang/String;)V

    invoke-interface {v5, v3}, Ljava/util/Collection;->add(Ljava/lang/Object;)Z

    goto :goto_0""",
        """    iget-object v2, v2, Lpo;->a:Ljava/lang/String;

    :try_start_0
    invoke-static {v2}, Ljava/lang/Integer;->parseInt(Ljava/lang/String;)I

    move-result v4

    if-ltz v4, :cond_x15u_skip_phys

    const/4 v3, 0x5

    if-gt v4, v3, :cond_x15u_skip_phys

    invoke-static {v4}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v4
    :try_end_0
    .catch Ljava/lang/NumberFormatException; {:try_start_0 .. :try_end_0} :catch_0

    new-instance v3, Lvkq;

    invoke-direct {v3, v4, v2}, Lvkq;-><init>(Ljava/lang/Integer;Ljava/lang/String;)V

    invoke-interface {v5, v3}, Ljava/util/Collection;->add(Ljava/lang/Object;)Z

    :catch_0
    :cond_x15u_skip_phys
    goto :goto_0""",
        "vac.a() filter physical camera IDs to 0..5",
    )

    # 3. aais.r() -> deterministic unique SensorId per Xiaomi 15 Ultra lens
    must_replace(
        work / "smali" / "aais.smali",
        """.method public static r(Lvkn;Lvpd;)Laaew;
    .locals 11

    invoke-interface {p0}, Lvkn;->m()Lvky;""",
        """.method public static r(Lvkn;Lvpd;)Laaew;
    .locals 11

    invoke-interface {p0}, Lvkn;->k()Lvkq;

    move-result-object v0

    if-eqz v0, :cond_x15u_stock

    iget-object v0, v0, Lvkq;->a:Ljava/lang/String;

    if-eqz v0, :cond_x15u_stock

    const-string v1, "0"

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_x15u_id1

    if-nez p1, :cond_x15u_stock

    sget-object v0, Laaew;->t:Laaew;

    return-object v0

    :cond_x15u_id1
    const-string v1, "1"

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_x15u_id2

    sget-object v0, Laaew;->u:Laaew;

    return-object v0

    :cond_x15u_id2
    const-string v1, "2"

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_x15u_id3

    sget-object v0, Laaew;->b:Laaew;

    return-object v0

    :cond_x15u_id3
    const-string v1, "3"

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_x15u_id4

    sget-object v0, Laaew;->o:Laaew;

    return-object v0

    :cond_x15u_id4
    const-string v1, "4"

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_x15u_id5

    sget-object v0, Laaew;->j:Laaew;

    return-object v0

    :cond_x15u_id5
    const-string v1, "5"

    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_x15u_stock

    sget-object v0, Laaew;->l:Laaew;

    return-object v0

    :cond_x15u_stock
    invoke-interface {p0}, Lvkn;->m()Lvky;""",
        "aais.r() unique SensorId map for Xiaomi 15 Ultra 6-lens matrix",
    )

    # 4. qdc.smali -> RAW_SENSOR (32) in RAW format array & d() fallback
    qdc_path = work / "smali" / "qdc.smali"
    must_replace(
        qdc_path,
        """    const/16 v0, 0x26

    const/16 v1, 0x25

    filled-new-array {v0, v1}, [I

    move-result-object v0

    sput-object v0, Lqdc;->a:[I""",
        """    const/16 v0, 0x26

    const/16 v1, 0x25

    const/16 v2, 0x20

    filled-new-array {v0, v1, v2}, [I

    move-result-object v0

    sput-object v0, Lqdc;->a:[I""",
        "qdc.<clinit> add RAW_SENSOR (32) to RAW format array",
    )
    must_replace(
        qdc_path,
        """.method public static varargs d(Lvkn;[I)Lvln;
    .locals 1

    const/4 v0, 0x0

    aget p1, p1, v0

    invoke-interface {p0, p1}, Lvkn;->C(I)Ljava/util/List;

    move-result-object p0

    invoke-static {p0, p1}, Lqdc;->f(Ljava/util/List;I)Lvln;

    move-result-object p0

    if-eqz p0, :cond_0

    return-object p0

    :cond_0
    new-instance p0, Ljava/lang/IllegalStateException;

    const-string p1, "No supported output sizes found!!"

    invoke-direct {p0, p1}, Ljava/lang/IllegalStateException;-><init>(Ljava/lang/String;)V

    throw p0
.end method""",
        """.method public static varargs d(Lvkn;[I)Lvln;
    .locals 3

    const/4 v0, 0x0

    aget v1, p1, v0

    invoke-interface {p0, v1}, Lvkn;->C(I)Ljava/util/List;

    move-result-object v2

    invoke-static {v2, v1}, Lqdc;->f(Ljava/util/List;I)Lvln;

    move-result-object v2

    if-eqz v2, :cond_x15u_fb

    return-object v2

    :cond_x15u_fb
    const/16 v0, 0x25

    if-eq v1, v0, :cond_x15u_try_raw

    const/16 v0, 0x26

    if-eq v1, v0, :cond_x15u_try_raw

    const/16 v0, 0x20

    if-ne v1, v0, :cond_x15u_fail

    :cond_x15u_try_raw
    const/16 v0, 0x20

    invoke-interface {p0, v0}, Lvkn;->C(I)Ljava/util/List;

    move-result-object v2

    invoke-static {v2, v0}, Lqdc;->f(Ljava/util/List;I)Lvln;

    move-result-object v2

    if-eqz v2, :cond_x15u_try_raw10

    return-object v2

    :cond_x15u_try_raw10
    const/16 v0, 0x25

    invoke-interface {p0, v0}, Lvkn;->C(I)Ljava/util/List;

    move-result-object v2

    invoke-static {v2, v0}, Lqdc;->f(Ljava/util/List;I)Lvln;

    move-result-object v2

    if-eqz v2, :cond_x15u_fail

    return-object v2

    :cond_x15u_fail
    new-instance p0, Ljava/lang/IllegalStateException;

    const-string p1, "No supported output sizes found!!"

    invoke-direct {p0, p1}, Ljava/lang/IllegalStateException;-><init>(Ljava/lang/String;)V

    throw p0
.end method""",
        "qdc.d() RAW10/RAW12 -> RAW_SENSOR (32) fallback",
    )

    # 5. qfm.smali -> RAW_SENSOR (32) in FrameServer RAW stream matcher
    must_replace(
        work / "smali" / "qfm.smali",
        """.method static constructor <clinit>()V
    .locals 2

    const/16 v0, 0x26

    const/16 v1, 0x25

    filled-new-array {v0, v1}, [I

    move-result-object v0

    sput-object v0, Lqfm;->a:[I""",
        """.method static constructor <clinit>()V
    .locals 3

    const/16 v0, 0x26

    const/16 v1, 0x25

    const/16 v2, 0x20

    filled-new-array {v0, v1, v2}, [I

    move-result-object v0

    sput-object v0, Lqfm;->a:[I""",
        "qfm.<clinit> add RAW_SENSOR (32) to RAW stream matcher",
    )

    # 6. ptu.smali -> strip emulator-only USAGE_CPU_WRITE_OFTEN (0x30)
    must_replace(
        work / "smali" / "ptu.smali",
        """    iget-boolean v6, v6, Lvop;->a:Z

    if-eqz v6, :cond_d

    invoke-virtual {v7}, Ljava/lang/Long;->longValue()J

    move-result-wide v6

    const-wide/16 v15, 0x30

    or-long/2addr v6, v15

    invoke-static {v6, v7}, Ljava/lang/Long;->valueOf(J)Ljava/lang/Long;

    move-result-object v7

    :cond_d""",
        """    # Stripped emulator-only USAGE_CPU_WRITE_OFTEN (0x30) for SM8750 Camera2 HAL compatibility

    :cond_d""",
        "ptu.smali strip emulator USAGE_CPU_WRITE_OFTEN (0x30) on RAW stream",
    )

    # 7. tgx.n() -> support 4-lens rear array & select 1x Main Wide (< 10.0mm)
    must_replace(
        work / "smali" / "tgx.smali",
        """    const/4 v9, 0x0

    if-ne v4, v8, :cond_9

    invoke-virtual {v5}, Lyrn;->k()Ljava/util/Set;

    move-result-object v4

    invoke-interface {v4}, Ljava/util/Set;->iterator()Ljava/util/Iterator;

    move-result-object v4

    :cond_8
    invoke-interface {v4}, Ljava/util/Iterator;->hasNext()Z

    move-result v8

    if-eqz v8, :cond_9

    invoke-interface {v4}, Ljava/util/Iterator;->next()Ljava/lang/Object;

    move-result-object v8

    check-cast v8, Ljava/lang/Float;

    invoke-virtual {v8}, Ljava/lang/Float;->floatValue()F

    move-result v10

    cmpl-float v10, v10, v2

    if-lez v10, :cond_8

    invoke-virtual {v8}, Ljava/lang/Float;->floatValue()F

    move-result v10

    cmpg-float v10, v10, v3

    if-gez v10, :cond_8

    sget-object v4, Ltgw;->c:Ltgw;""",
        """    const/4 v9, 0x0

    if-lt v4, v8, :cond_9

    invoke-virtual {v5}, Lyrn;->k()Ljava/util/Set;

    move-result-object v4

    invoke-interface {v4}, Ljava/util/Set;->iterator()Ljava/util/Iterator;

    move-result-object v4

    :cond_8
    invoke-interface {v4}, Ljava/util/Iterator;->hasNext()Z

    move-result v8

    if-eqz v8, :cond_9

    invoke-interface {v4}, Ljava/util/Iterator;->next()Ljava/lang/Object;

    move-result-object v8

    check-cast v8, Ljava/lang/Float;

    invoke-virtual {v8}, Ljava/lang/Float;->floatValue()F

    move-result v10

    cmpl-float v10, v10, v2

    if-lez v10, :cond_8

    invoke-virtual {v8}, Ljava/lang/Float;->floatValue()F

    move-result v10

    cmpg-float v10, v10, v3

    if-gez v10, :cond_8

    iget v10, v1, Ltgx;->a:I

    const/4 v11, 0x3

    if-le v10, v11, :cond_x15u_accept_wide

    invoke-virtual {v8}, Ljava/lang/Float;->floatValue()F

    move-result v10

    const v11, 0x41200000    # 10.0f

    cmpg-float v10, v10, v11

    if-gez v10, :cond_8

    :cond_x15u_accept_wide
    sget-object v4, Ltgw;->c:Ltgw;""",
        "tgx.n() support Xiaomi 15 Ultra 4-lens rear array (selects 1x wide < 10mm)",
    )

    # 8. Milestone 5 — qby.i(Lvfc;)Z: recognize RAW_SENSOR (0x20 / 32) across nhj, qbh, qia, qib
    must_replace(
        work / "smali" / "qby.smali",
        """.method public static i(Lvfc;)Z
    .locals 4

    invoke-interface {p0}, Lvfc;->Q()I

    move-result p0

    int-to-long v0, p0

    const-wide/16 v2, 0x25

    cmp-long p0, v0, v2

    if-eqz p0, :cond_0

    const-wide/16 v2, 0x26

    cmp-long p0, v0, v2

    if-eqz p0, :cond_0

    const/4 p0, 0x0

    goto :goto_0

    :cond_0
    const/4 p0, 0x1

    :goto_0
    return p0
.end method""",
        """.method public static i(Lvfc;)Z
    .locals 4

    invoke-interface {p0}, Lvfc;->Q()I

    move-result p0

    int-to-long v0, p0

    const-wide/16 v2, 0x25

    cmp-long p0, v0, v2

    if-eqz p0, :cond_0

    const-wide/16 v2, 0x26

    cmp-long p0, v0, v2

    if-eqz p0, :cond_0

    const-wide/16 v2, 0x20

    cmp-long p0, v0, v2

    if-eqz p0, :cond_0

    const/4 p0, 0x0

    goto :goto_0

    :cond_0
    const/4 p0, 0x1

    :goto_0
    return p0
.end method""",
        "qby.i() M5 recognize RAW_SENSOR (32) in FrameServer stream selectors",
    )

    # 9. Milestone 5 — ozd.smali: accept RAW_SENSOR (0x20 / 32) in FastMomentsHdr ImageProxy format check
    must_replace(
        work / "smali_classes2" / "ozd.smali",
        """    invoke-interface/range {v16 .. v16}, Lvpi;->a()I

    move-result v5

    const/16 v6, 0x25

    if-eq v5, v6, :cond_10

    invoke-interface/range {v16 .. v16}, Lvpi;->a()I

    move-result v5

    const/16 v7, 0x26

    if-eq v5, v7, :cond_10""",
        """    invoke-interface/range {v16 .. v16}, Lvpi;->a()I

    move-result v5

    const/16 v6, 0x25

    if-eq v5, v6, :cond_10

    invoke-interface/range {v16 .. v16}, Lvpi;->a()I

    move-result v5

    const/16 v7, 0x26

    if-eq v5, v7, :cond_10

    invoke-interface/range {v16 .. v16}, Lvpi;->a()I

    move-result v5

    const/16 v7, 0x20

    if-eq v5, v7, :cond_10""",
        "ozd.smali M5 accept RAW_SENSOR (32) in FastMomentsHdr input check",
    )

    # 10. Milestone 5 — phc.smali (phf$lambda): fall back RAW10 (37) -> RAW_SENSOR (32) in sizing
    must_replace(
        work / "smali" / "phc.smali",
        """    if-eqz v10, :cond_f

    const/16 v10, 0x25

    const/4 v15, 0x1

    invoke-static {v11, v10, v15}, Lnoj;->I(Lvkn;IZ)Ljava/util/List;

    move-result-object v10

    invoke-interface {v10}, Ljava/util/List;->isEmpty()Z

    move-result v11

    if-nez v11, :cond_f

    invoke-static {v10}, Lufz;->eP(Ljava/util/List;)Landroid/util/Size;

    move-result-object v12

    :cond_f""",
        """    if-eqz v10, :cond_f

    const/16 v10, 0x25

    const/4 v15, 0x1

    invoke-static {v11, v10, v15}, Lnoj;->I(Lvkn;IZ)Ljava/util/List;

    move-result-object v10

    invoke-interface {v10}, Ljava/util/List;->isEmpty()Z

    move-result v15

    if-eqz v15, :cond_x15u_phc_ok

    const/16 v10, 0x20

    const/4 v15, 0x1

    invoke-static {v11, v10, v15}, Lnoj;->I(Lvkn;IZ)Ljava/util/List;

    move-result-object v10

    invoke-interface {v10}, Ljava/util/List;->isEmpty()Z

    move-result v15

    if-nez v15, :cond_f

    :cond_x15u_phc_ok
    invoke-static {v10}, Lufz;->eP(Ljava/util/List;)Landroid/util/Size;

    move-result-object v12

    :cond_f""",
        "phc.smali M5 fall back RAW10 (37) -> RAW_SENSOR (32) in viewfinder sizing",
    )

    # 11. ixq.smali -> log uncaught Java exceptions under tag GCamX15U
    must_replace(
        work / "smali" / "ixq.smali",
        """.method public final uncaughtException(Ljava/lang/Thread;Ljava/lang/Throwable;)V
    .locals 7

    invoke-virtual {p0, p2}, Lixq;->a(Ljava/lang/Throwable;)V""",
        """.method public final uncaughtException(Ljava/lang/Thread;Ljava/lang/Throwable;)V
    .locals 7

    const-string v0, "GCamX15U"

    const-string v1, "Uncaught exception in GCam 11.3 X15U M5"

    invoke-static {v0, v1, p2}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I

    invoke-virtual {p0, p2}, Lixq;->a(Ljava/lang/Throwable;)V""",
        "ixq.uncaughtException() emit GCamX15U Logcat diagnostics",
    )


def patch_android_sdk_compat(work: Path) -> None:
    """Milestone 5: remove direct Build.VERSION.SDK_INT_FULL bytecode refs for Android 14/15 safety."""
    print("Applying Android 14-17 (SDK_INT_FULL) compatibility patches...")

    # li.a(): reflect Build.VERSION.SDK_INT_FULL only on API >= 36, else SDK_INT * 100000
    must_replace(
        work / "smali_classes2" / "li.smali",
        """.method public static a()I
    .locals 1

    sget v0, Landroid/os/Build$VERSION;->SDK_INT_FULL:I

    return v0
.end method""",
        """.method public static a()I
    .locals 2

    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I

    const/16 v1, 0x24

    if-lt v0, v1, :cond_below_36

    :try_start_0
    const-class v0, Landroid/os/Build$VERSION;

    const-string v1, "SDK_INT_FULL"

    invoke-virtual {v0, v1}, Ljava/lang/Class;->getField(Ljava/lang/String;)Ljava/lang/reflect/Field;

    move-result-object v0

    const/4 v1, 0x0

    invoke-virtual {v0, v1}, Ljava/lang/reflect/Field;->getInt(Ljava/lang/Object;)I

    move-result v0
    :try_end_0
    .catchall {:try_start_0 .. :try_end_0} :catchall_0

    return v0

    :catchall_0
    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I

    :cond_below_36
    const v1, 0x186a0

    mul-int/2addr v0, v1

    return v0
.end method""",
        "li.a() M5 reflective SDK_INT_FULL with API < 36 fallback",
    )

    # hmc.a(): route through Lli;->a()I instead of direct Build$VERSION;->SDK_INT_FULL sget
    must_replace(
        work / "smali_classes2" / "hmc.smali",
        """    sget p0, Landroid/os/Build$VERSION;->SDK_INT_FULL:I""",
        """    invoke-static {}, Lli;->a()I

    move-result p0""",
        "hmc.a() M5 delegate SDK_INT_FULL check to safe Lli;->a()I",
    )


def patch_manifest_and_resources(work: Path) -> None:
    """Update AndroidManifest.xml, strings.xml, shortcuts.xml, and apktool.yml."""
    print("Patching AndroidManifest.xml, resources, and apktool.yml...")

    manifest_path = work / "AndroidManifest.xml"
    m = manifest_path.read_text(encoding="utf-8")

    m = m.replace(' android:requiredSplitTypes=""', "")
    m = m.replace(' android:splitTypes=""', "")

    old_ge = '<uses-feature android:name="com.google.android.feature.GOOGLE_EXPERIENCE" android:required="true"/>'
    new_ge = '<uses-feature android:name="com.google.android.feature.GOOGLE_EXPERIENCE" android:required="false"/>'
    if old_ge not in m:
        raise RuntimeError("GOOGLE_EXPERIENCE uses-feature not found")
    m = m.replace(old_ge, new_ge, 1)

    if 'android:extractNativeLibs="false"' not in m:
        raise RuntimeError("extractNativeLibs=false not found")
    m = m.replace('android:extractNativeLibs="false"', 'android:extractNativeLibs="true"', 1)

    m = m.replace(PKG_OLD, PKG_NEW)

    old_st = 'android:authorities="com.google.android.apps.camera.specialtypes.SpecialTypesProvider"'
    new_st = f'android:authorities="{PKG_NEW}.specialtypes.SpecialTypesProvider"'
    if old_st not in m:
        raise RuntimeError("SpecialTypesProvider authority not found in manifest")
    m = m.replace(old_st, new_st, 1)

    for meta_name in (
        "com.android.stamp.source",
        "com.android.stamp.type",
        "com.android.vending.splits",
        "com.android.vending.derived.apk.id",
        "com.android.device.restriction",
    ):
        m = re.sub(
            rf'^\s*<meta-data android:name="{re.escape(meta_name)}"[^>]*/>\r?\n',
            "",
            m,
            flags=re.MULTILINE,
        )

    manifest_path.write_text(m, encoding="utf-8")
    print(f"  [OK] AndroidManifest.xml patched (package={PKG_NEW}, restriction & split metadata stripped)")

    shortcuts_path = work / "res" / "xml" / "shortcuts.xml"
    shortcuts_path.write_text(shortcuts_path.read_text(encoding="utf-8").replace(PKG_OLD, PKG_NEW), encoding="utf-8")
    print("  [OK] res/xml/shortcuts.xml targetPackage updated")

    must_replace(
        work / "res" / "values" / "strings.xml",
        '<string name="app_name">Camera</string>',
        f'<string name="app_name">{APP_LABEL}</string>',
        f"strings.xml app_name -> {APP_LABEL}",
    )

    yml_path = work / "apktool.yml"
    y = yml_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if "minSdkVersion: 37" not in y:
        raise RuntimeError("minSdkVersion: 37 not found in apktool.yml")
    y = y.replace("minSdkVersion: 37", f"minSdkVersion: {MIN_SDK_TARGET}", 1)
    y = y.replace("\n- so\n", "\n")
    if "\n- uncompressed\n" not in y:
        y = y.replace("doNotCompress:\n", "doNotCompress:\n- uncompressed\n", 1)
    if "\n- bin\n" not in y:
        y = y.replace("doNotCompress:\n", "doNotCompress:\n- bin\n", 1)
    yml_path.write_text(y, encoding="utf-8")
    print(f"  [OK] apktool.yml updated (minSdkVersion={MIN_SDK_TARGET}, .uncompressed/.bin stored)")


def merge_splits(work: Path, splits_dir: Path) -> None:
    """Merge non-TPU native libraries, Portrait models, VKP assets, and CPU HDR+/AWB assets."""
    print(f"Merging required split native libs & non-TPU CPU assets from {splits_dir}...")
    merges: list[tuple[str, list[str]]] = [
        ("split_startup_jni_split_module.apk", ["lib/arm64-v8a/libgcastartup.so"]),
        ("split_camera_vkp_asset_module.apk", ["assets/camera_vkp/"]),
        ("split_portrait_asset_module.apk", ["assets/"]),
        ("split_imax_split_module.apk", ["lib/arm64-v8a/libcyclops.so"]),
        ("split_lightcycle_asset_module.apk", ["lib/arm64-v8a/liblightcycle.so"]),
        ("split_smartcapture_split_module.apk", ["lib/arm64-v8a/libsmartcapture_native.so"]),
        ("split_hotshot_split_module.apk", ["lib/arm64-v8a/libhotshot_object_detector_jni.so"]),
        (
            "split_smartzoom_split_module.apk",
            [
                "lib/arm64-v8a/libsaliency_predictor_jni.so",
                "lib/arm64-v8a/libsegmentation_predictor_jni.so",
            ],
        ),
        # Milestone 5: verified pure-CPU / data assets from hdrplus_p22 (zero darwinn/edgetpu custom_op)
        (
            "split_hdrplus_asset_module_p22.apk",
            [
                "assets/awb/default_target/default_camera/awb_multi_cluts.bin",
                "assets/deblur_04_20_2023_v0.tflite.uncompressed",
                "assets/deblur_06_20_2023_pwcnet_v0.tflite.uncompressed",
                "assets/hawk_05_18_2023_pwcnet_v0_transformed.tflite.uncompressed",
                "assets/hawk_06_15_2022_v1.tflite.uncompressed",
            ],
        ),
    ]
    for apk_name, prefixes in merges:
        apk_path = splits_dir / apk_name
        if not apk_path.exists():
            raise FileNotFoundError(f"Missing required split APK: {apk_path}")
        copied = 0
        with zipfile.ZipFile(apk_path, "r") as zf:
            for member in zf.namelist():
                if member == "assets/com.android.hints.pins.txt" or member.endswith("/"):
                    continue
                if any(member == p or member.startswith(p) for p in prefixes):
                    dst = lp(work / member)
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    with zf.open(member) as src, open(dst, "wb") as out:
                        shutil.copyfileobj(src, out)
                    copied += 1
        if copied == 0:
            raise RuntimeError(f"No files matched {prefixes} in {apk_name}")
        print(f"  [OK] Merged {copied} file(s) from {apk_name}")


def patch_native_libs(work: Path) -> None:
    """Patch AionContext::AionContext in libgcastartup.so to allow graceful non-Tensor fallback."""
    print("Patching native libraries...")
    so_path = work / "lib" / "arm64-v8a" / "libgcastartup.so"
    offset = 0x641DA3C
    expected = struct.pack("<I", 0x360000A9)  # tbz w9, #0, 0x641da50
    replacement = struct.pack("<I", 0xD503201F)  # nop
    with open(so_path, "r+b") as f:
        f.seek(offset)
        actual = f.read(4)
        if actual != expected:
            raise RuntimeError(
                f"libgcastartup.so mismatch at 0x{offset:x}: got {actual.hex()}, expected {expected.hex()}"
            )
        f.seek(offset)
        f.write(replacement)
    print(f"  [OK] libgcastartup.so @ 0x{offset:x}: tbz w9,#0 -> nop (AionContext non-fatal fallback)")


def ensure_keystore(keystore_path: Path) -> None:
    """Create the signing keystore on first run if not already present."""
    if keystore_path.exists():
        return
    keystore_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            "keytool",
            "-genkeypair",
            "-v",
            "-keystore",
            str(keystore_path),
            "-storepass",
            "x15uport123",
            "-keypass",
            "x15uport123",
            "-alias",
            "gcamx15u",
            "-keyalg",
            "RSA",
            "-keysize",
            "2048",
            "-validity",
            "10000",
            "-dname",
            "CN=GCam11.3-X15U, OU=PersonalPort, O=Xiaomi15Ultra, C=IN",
        ],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build GCam 11.3.038 Xiaomi 15 Ultra Milestone 5 APK")
    parser.add_argument("--splits-dir", type=Path, default=resolve_default_splits_dir())
    parser.add_argument("--apktool-jar", type=Path, default=None)
    parser.add_argument(
        "--out",
        type=Path,
        default=REPO_ROOT / "dist" / "GCam_11.3.038_Xiaomi15Ultra_M5_snapcam.apk",
    )
    parser.add_argument("--keystore", type=Path, default=REPO_ROOT / "build" / "x15u_test.jks")
    parser.add_argument("--keep-work", action="store_true", help="Keep build/work and intermediate APKs")
    args = parser.parse_args()

    apktool_jar = find_apktool_jar(args.apktool_jar)
    zipalign_bin = find_sdk_tool("zipalign")
    apksigner_bin = find_sdk_tool("apksigner")

    build_dir = REPO_ROOT / "build"
    work_dir = build_dir / "work"
    unsigned_apk = build_dir / "unsigned.apk"
    aligned_apk = build_dir / "aligned.apk"
    args.out.parent.mkdir(parents=True, exist_ok=True)

    if lp(work_dir).exists():
        shutil.rmtree(lp(work_dir))
    for tmp in (unsigned_apk, aligned_apk):
        if lp(tmp).exists():
            lp(tmp).unlink()

    print(f"Copying base_apktool -> {work_dir} ...")
    shutil.copytree(lp(REPO_ROOT / "base_apktool"), lp(work_dir))

    patch_device_profile_and_flags(work_dir)
    patch_xiaomi_optics_and_raw(work_dir)
    patch_android_sdk_compat(work_dir)
    patch_manifest_and_resources(work_dir)
    merge_splits(work_dir, args.splits_dir)
    patch_native_libs(work_dir)

    print(f"Building APK with apktool ({apktool_jar})...")
    subprocess.run(
        ["java", "-Xmx4g", "-jar", str(apktool_jar), "b", str(work_dir), "-o", str(unsigned_apk)],
        check=True,
    )

    print(f"Aligning APK with zipalign ({zipalign_bin})...")
    subprocess.run([zipalign_bin, "-p", "-f", "4", str(unsigned_apk), str(aligned_apk)], check=True)
    subprocess.run([zipalign_bin, "-c", "-p", "4", str(aligned_apk)], check=True)

    print(f"Signing APK with apksigner ({apksigner_bin})...")
    ensure_keystore(args.keystore)
    subprocess.run(
        [
            apksigner_bin,
            "sign",
            "--ks",
            str(args.keystore),
            "--ks-pass",
            "pass:x15uport123",
            "--ks-key-alias",
            "gcamx15u",
            "--key-pass",
            "pass:x15uport123",
            "--v1-signing-enabled",
            "false",
            "--v2-signing-enabled",
            "true",
            "--v3-signing-enabled",
            "true",
            "--out",
            str(args.out),
            str(aligned_apk),
        ],
        check=True,
    )

    print("Verifying final APK signature...")
    subprocess.run([apksigner_bin, "verify", "--verbose", str(args.out)], check=True)

    if not args.keep_work:
        shutil.rmtree(lp(work_dir), ignore_errors=True)
        for tmp in (unsigned_apk, aligned_apk):
            if lp(tmp).exists():
                lp(tmp).unlink()

    sz_mb = args.out.stat().st_size / (1024 * 1024)
    print(f"\nSUCCESS! Built signed APK: {args.out} ({sz_mb:.2f} MB)")


if __name__ == "__main__":
    main()
