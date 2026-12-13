"""Build or check the standalone Android 10 DD-Turnip experimental package."""
import argparse
import io
import json
from pathlib import Path
import zipfile

from verify_package import ROOT, DRIVER, WRAPPER, PINS, Elf, sha256, c11

RELEASE = "https://github.com/Droid-Deck/Drivers/releases/tag/DD-Turnip-v1.5.0"
ARCHIVE = "81ad2747e37f5bb2df8611c9e95694b3f49e7dcd5be69c265729a3cef715838f"
BINARY = "63aecc357a8c56993f855faf4185c89fd5bdbb9c08a113b32e2d5da0090751b1"
NAME = "Turnip-27.0.0-devel-Android10-experimental-1.zip"
META = dict(schemaVersion=1, name="Turnip 27.0.0-devel Android 10 EXP1",
            description="Experimental DD-Turnip Emu 1.5.0 with Android 10 C11 support. Untested on device.",
            author="huner-c, DroidDeck, Mesa and AOSP contributors", packageVersion="1",
            vendor="Mesa", driverVersion="27.0.0-devel (34f66dd5a0) EXP1",
            minApi=29, libraryName=WRAPPER)


def check(data):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        if len(set(names)) != len(names) or z.testzip() is not None:
            raise ValueError("Duplicate or corrupt entries")
        if {n for n in names if n.endswith(".so")} != {DRIVER, WRAPPER}:
            raise ValueError("Unexpected libraries")
        if json.loads(z.read("meta.json")) != META:
            raise ValueError("Incorrect metadata")
        for path in ("NOTICE", "LICENSES/GPL-3.0.txt", "LICENSES/mesa/MIT", "README.md"):
            if not z.read(path):
                raise ValueError(path)
        for path, digest in [(DRIVER, BINARY), (WRAPPER, PINS["testedWrapperSha256"]),
                             ("compat/threads_compat.c", PINS["threadsSourceSha256"])]:
            if sha256(z.read(path)) != digest:
                raise ValueError("Checksum mismatch: " + path)
        driver, wrapper = Elf(z.read(DRIVER)), Elf(z.read(WRAPPER))
        if sorted(wrapper.needed()) != sorted([DRIVER, "libc.so"]):
            raise ValueError("Unexpected wrapper dependencies")
        imports = sorted(n for n, s in driver.symbols().items() if c11(n) and not s["defined"])
        exports, versions = wrapper.symbols(), wrapper.version_names()
        if len(imports) != 14 or "call_once" not in imports:
            raise ValueError("Unexpected driver ABI")
        for n in imports:
            s = exports[n]
            if not (s["defined"] and s["binding"] == 1 and s["visibility"] == 0
                    and versions.get(s["version"]) == "LIBC_R"):
                raise ValueError("Incompatible export: " + n)
        return dict(sha256=sha256(data), c11Imports=imports, deviceTested=False)


def build(upstream):
    if sha256(upstream) != ARCHIVE:
        raise ValueError("Expected the original DD-Turnip-Emu-v1.5.0.zip")
    with zipfile.ZipFile(io.BytesIO(upstream)) as z:
        files = {n: z.read(n) for n in z.namelist() if n != "meta.json"}
        files["upstream/meta.json"] = z.read("meta.json")
    files["meta.json"] = (json.dumps(META, indent=2) + "\n").encode()
    files["README.md"] = (ROOT / "docs/TURNIP27.md").read_bytes()
    files["SOURCE.txt"] = (RELEASE + "\nDD-Turnip-Emu-v1.5.0.zip SHA256 " + ARCHIVE +
                           "\nUnmodified driver SHA256 " + BINARY + "\n").encode()
    for name in ("LICENSE", "driver.json", "tools/turnip27.py", "tools/verify_package.py",
                 "docs/TURNIP27.md", "compat/threads_compat.c", "compat/threads_compat.map",
                 "compat/threads_test.c", "compat/DroidDeckCompatProbe.java"):
        files[name] = (ROOT / name).read_bytes()
    for path in (ROOT / "licenses").glob("AOSP*.txt"):
        files["LICENSES/" + path.name] = path.read_bytes()
    wrapper = ROOT / "prebuilt" / WRAPPER
    files[WRAPPER] = (wrapper if wrapper.exists() else ROOT / WRAPPER).read_bytes()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for name, content in sorted(files.items()):
            info = zipfile.ZipInfo(name, (2026, 12, 13, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return out.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--verify", action="store_true", help="Check a built EXP1 zip")
    args = parser.parse_args()
    data = args.archive.read_bytes()
    if not args.verify:
        data = build(data)
    print(json.dumps(check(data), indent=2))
    if not args.verify:
        folder = ROOT / "dist/experimental"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / NAME).write_bytes(data)
        (folder / "SHA256SUMS.txt").write_text(sha256(data) + "  " + NAME + "\n", encoding="ascii")
