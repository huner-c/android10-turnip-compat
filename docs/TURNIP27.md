# Turnip 27.0.0-devel for Android 10 · EXP1

**Untested on any device.** This is an experiment for ARM64 Adrenotools loaders.
No device test, Winlator
compatibility result or performance measurement is available for this build.
The official package specifies API 30. EXP1 targets API 29 using the earlier
26.3 project wrapper to supply 14 C11 imports. Other runtime requirements
may still prevent loading. This package contains no Linux driver.

Download `Turnip-27.0.0-devel-Android10-experimental-1.zip` from the
[beta release](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.1.0-beta.1).
The source archives are for developers. For tested Android 10 builds, see the
[v1.2.0 driver pack](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.2.0)
(recommended) or the [v1.0.0 Turnip 26.3.0 baseline](https://github.com/huner-c/android10-turnip-compat/releases/tag/v1.0.0).

## Compare with 26.3

Keep the working ZIP and record its current selection. Use a duplicate test
container if available. Import EXP1 as a custom GPU driver only if the loader
supports multiple libraries and honors meta.json. Select EXP1, fully restart
the session and verify the active Vulkan renderer and version in the game log.
If the importer replaces the working driver, stop and keep the original.
If rendering fails, reselect 26.3 and restart the session.

Use one slow game and the same save, camera route, resolution, DXVK version,
translation settings and FPS limit. Warm shaders separately for both builds.
Alternate builds for three 60-second runs each with similar starting temperatures.
Compare median FPS, 1% lows if available, stutter and graphical errors. Report
the device, Android and app versions with the results. Omit private logs.

## Source and reproducibility

Download DD-Turnip-Emu-v1.5.0.zip from the
[upstream release](https://github.com/Droid-Deck/Drivers/releases/tag/DD-Turnip-v1.5.0).
From the repository or extracted EXP1 directory run:

    python tools/turnip27.py DD-Turnip-Emu-v1.5.0.zip
    python tools/turnip27.py --verify dist/experimental/Turnip-27.0.0-devel-Android10-experimental-1.zip

The original driver is unchanged. See NOTICE and LICENSES for DD-Turnip
GPLv3 and Mesa terms. Corresponding upstream source is available as
[DD-Turnip-v1.5.0-source.tar.xz](https://github.com/Droid-Deck/Drivers/releases/download/DD-Turnip-v1.5.0/DD-Turnip-v1.5.0-source.tar.xz).
The separate project wrapper uses the AOSP-derived sources in compat/.
driver.json records the original 26.3 project pins used to authenticate
the wrapper and C source. The EXP1 driver pins are in tools/turnip27.py
and SOURCE.txt. Only the wrapper was previously tested with 26.3.
