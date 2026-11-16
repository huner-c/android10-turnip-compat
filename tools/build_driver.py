"""Package the pinned Turnip driver with the tested or source-built C11 wrapper."""

import argparse
import io
import json
import os
from pathlib import Path
import subprocess
import urllib.request
import zipfile

from verify_package import DRIVER, WRAPPER, PINS, ROOT, Elf, sha256, verify


def build_wrapper(args, work):
    abi = args.android_libc.resolve()
    Elf(abi.read_bytes())
    obj, output = work / "threads_compat.o", work / WRAPPER
    driver = work / DRIVER
    env = dict(os.environ, ZIG_GLOBAL_CACHE_DIR=str(work / "zig-global"),
               ZIG_LOCAL_CACHE_DIR=str(work / "zig-local"))
    subprocess.run([
        str(args.zig.resolve()), "cc", "-target", "aarch64-linux-android",
        "-ffreestanding", "-nostdinc", "-fPIC", "-O2", "-Wall", "-Wextra", "-Werror",
        "-c", str(ROOT / "compat/threads_compat.c"), "-o", str(obj),
    ], env=env, check=True)
    subprocess.run([
        str(args.lld.resolve()), "-flavor", "gnu", "-shared", "-soname", WRAPPER,
        "-z", "max-page-size=16384", "--hash-style=both",
        "--version-script=" + str(ROOT / "compat/threads_compat.map"),
        "--no-as-needed", str(driver), str(abi), str(obj), "-o", str(output),
    ], check=True)
    return output.read_bytes(), {
        "mode": "source-build",
        "zigVersion": subprocess.check_output([str(args.zig.resolve()), "version"], text=True).strip(),
        "libcAbiReferenceSha256": sha256(abi.read_bytes()),
    }


def package(driver, wrapper, build):
    meta = {
        "schemaVersion": 1, "name": "LG G7 Android 10 Turnip 26.3.0 compat",
        "description": "Pinned A6xx Turnip with Android 10 C11 compatibility. Android display driver only.",
        "author": "huner-c; Mesa/Banners and AOSP contributors", "packageVersion": "1.0.0",
        "vendor": "Mesa", "driverVersion": "Mesa 26.3.0 + Android 10 C11",
        "minApi": 29, "libraryName": WRAPPER,
    }
    provenance = {
        "driverSha256": sha256(driver), "wrapperSha256": sha256(wrapper),
        "threadsSourceSha256": PINS["threadsSourceSha256"],
        "mesaRevision": PINS["mesaRevision"],
        "wrapperMatchesPhoneTestedBinary": sha256(wrapper) == PINS["testedWrapperSha256"],
        "scope": "Android display driver; Linux runtime driver unchanged",
        "validation": "See docs/TESTING.md; phone tests dated 2026-11-15. No verified level gameplay.",
        "build": build,
    }
    notice = (
        "Banners-Turnip v26.3.0-20261012-r2\n" + PINS["upstreamUrl"] + "\n"
        "Upstream archive SHA256 " + PINS["upstreamArchiveSha256"] + "\n"
        "Mesa source: " + PINS["mesaRevision"] + "\n"
        "Unmodified upstream driver; separate AOSP-derived C11 wrapper.\n"
        "No DroidDeck Quest adapter or Android system libc is included.\n"
        "See THIRD_PARTY_NOTICES.md and licenses/ for attribution and terms.\n"
    )
    files = {
        "meta.json": (json.dumps(meta, indent=2) + "\n").encode(),
        "provenance.json": (json.dumps(provenance, indent=2) + "\n").encode(),
        "SOURCE.txt": notice.encode(), DRIVER: driver, WRAPPER: wrapper,
    }
    source_paths = [
        "README.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "driver.json",
        "compat/threads_compat.c", "compat/threads_compat.map",
        "compat/threads_test.c", "compat/DroidDeckCompatProbe.java",
        "tools/build_driver.py", "tools/verify_package.py",
        "docs/BUILDING.md", "docs/TESTING.md",
    ]
    source_paths += [p.relative_to(ROOT).as_posix()
                     for p in sorted((ROOT / "licenses").rglob("*")) if p.is_file()]
    for name in source_paths:
        files[name] = (ROOT / name).read_bytes()
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 11, 15, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--download-upstream", action="store_true")
    inputs.add_argument("--upstream-archive", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--zig", type=Path)
    parser.add_argument("--lld", type=Path)
    parser.add_argument("--android-libc", type=Path)
    args = parser.parse_args()
    compile_args = (args.zig, args.lld, args.android_libc)
    if any(compile_args) and not all(compile_args):
        parser.error("A source build requires --zig, --lld, and --android-libc together")
    source = (ROOT / "compat/threads_compat.c").read_bytes()
    if sha256(source) != PINS["threadsSourceSha256"]:
        parser.error("Compatibility source differs from the phone-tested revision")
    work = (ROOT / ".build").resolve()
    work.mkdir(parents=True, exist_ok=True)
    if args.download_upstream:
        request = urllib.request.Request(PINS["upstreamUrl"], headers={"User-Agent": "droiddeck-android10-turnip-compat"})
        with urllib.request.urlopen(request, timeout=60) as response:
            upstream = response.read(32 * 1024 * 1024 + 1)
    else:
        upstream = args.upstream_archive.read_bytes()
    if sha256(upstream) != PINS["upstreamArchiveSha256"]:
        parser.error("Pinned upstream archive checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(upstream)) as archive:
        driver = archive.read(DRIVER)
    if sha256(driver) != PINS["driverSha256"]:
        parser.error("Pinned upstream driver checksum mismatch")
    if all(compile_args):
        (work / DRIVER).write_bytes(driver)
        wrapper, build = build_wrapper(args, work)
    else:
        path = ROOT / "prebuilt" / WRAPPER
        if not path.exists():
            path = ROOT / WRAPPER
        wrapper = path.read_bytes()
        if sha256(wrapper) != PINS["testedWrapperSha256"]:
            parser.error("Included prebuilt wrapper checksum mismatch")
        build = {"mode": "phone-tested-prebuilt", "zigVersion": "0.13.0",
                 "libcAbiReferenceSha256": PINS["testedLibcAbiReferenceSha256"]}
    data = package(driver, wrapper, build)
    result = verify(data, require_tested=not all(compile_args))
    output = args.output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    output.with_name("SHA256SUMS.txt").write_text(
        sha256(data) + "  " + output.name + "\n", encoding="ascii")
    print(json.dumps({"output": str(output), **result}, indent=2))


if __name__ == "__main__":
    main()
