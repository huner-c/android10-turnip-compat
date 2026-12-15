"""Package the three exact upstream Android ZIPs with Android 10 C11 compatibility."""
import argparse
import io
import json
import struct
import zipfile
from pathlib import Path
from verify_package import Elf, WRAPPER, DRIVER, ROOT, PINS, sha256, c11

DRIVERS = {
    "Turnip_v27.0.0-R4-Unified": {
        "sha256": "ca48c45e297cd8d946d07eadb06758d861d710fd58747b379357849f7218fb4e",
        "output": "Turnip_v27.0.0-R4-Unified-Android10.zip",
        "name": "Turnip v27.0.0 R4 Unified (Android 10)",
        "description": "Unofficial Android 10 C11 wrapper. Recommended balanced quality & compatibility build (tested on Android 10 / Adreno 630).",
    },
    "TurnipZ-0.5.0": {
        "sha256": "fc60f2012aae6dfafcb6f122641f86e24224d347b37ec00962b81729a8cbeed7",
        "output": "TurnipZ-0.5.0-Android10.zip",
        "name": "TurnipZ 0.5.0 (Android 10)",
        "description": "Unofficial Android 10 C11 wrapper. Performance-oriented TurnipZ build (upstream tuned for Adreno 650/740; community-tested on Android 10).",
    },
    "Turnip_v27.0.0-R4": {
        "sha256": "d4405b137f5938ee5de11f70a718bd81786d1607420e205d62ad35d63ea4aed6",
        "output": "Turnip_v27.0.0-R4-Android10.zip",
        "name": "Turnip v27.0.0 R4 (Android 10)",
        "description": "Unofficial Android 10 C11 wrapper. Standard StevenMXZ R4 build (community-tested on Android 10).",
    },
}


def require(condition):
    if not condition:
        raise ValueError("Driver package or C11 contract mismatch")


def versions(elf):
    sec = elf.named[".gnu.version_r"]
    data, strings = elf.contents(sec), elf.strings_for(sec)
    result, off = {}, 0
    while True:
        _, count, dep, aux, nxt = struct.unpack_from("<HHIII", data, off)
        pos = off + aux
        for _ in range(count):
            _, _, idx, name, delta = struct.unpack_from("<IHHII", data, pos)
            result[idx] = (elf.string(strings, dep), elf.string(strings, name))
            pos += delta
        if not nxt:
            return result
        off += nxt


def build(folder, out):
    out.mkdir(parents=True, exist_ok=True)
    wrapper = (ROOT / "prebuilt" / WRAPPER).read_bytes()
    require(sha256(wrapper) == PINS["testedWrapperSha256"])
    w = Elf(wrapper)
    require(set(w.needed()) == {DRIVER, "libc.so"})
    checks = []
    for label, spec in DRIVERS.items():
        digest = spec["sha256"]
        path = folder / (label + ".zip")
        require(sha256(path.read_bytes()) == digest)
        with zipfile.ZipFile(path) as original:
            driver = original.read(DRIVER)
            meta = json.loads(original.read("meta.json"))
        e = Elf(driver)
        v = versions(e)
        imports = {n for n,s in e.symbols().items() if not s["defined"] and c11(n)}
        require(len(imports) == 14)
        require({n for n, sym in e.symbols().items()
                 if v.get(sym["version"]) == ("libc.so", "LIBC_R")} == imports)
        for n in imports:
            require(v[e.symbols()[n]["version"]] == ("libc.so", "LIBC_R"))
            sym = w.symbols()[n]
            require(sym["defined"] and sym["binding"] == 1 and sym["visibility"] == 0)
            require(w.version_names()[sym["version"]] == "LIBC_R")
        meta.update(name=spec["name"], minApi=29, libraryName=WRAPPER,
                    description=spec["description"])
        dest = out / spec["output"]
        files = {"meta.json":(json.dumps(meta,indent=2)+"\n").encode(), DRIVER:driver, WRAPPER:wrapper,
                 "SOURCE.txt":(path.name+" SHA256 "+digest+"\nUnmodified upstream driver paired with the Android 10 C11-to-pthread wrapper. Keep a backup of your working driver.\n").encode()}
        for f in ["LICENSE","compat/threads_compat.c","compat/threads_compat.map","LICENSES/AOSP-BSD-2-Clause.txt","LICENSES/AOSP-pthread-types-BSD-2-Clause.txt"]:
            files[f]=(ROOT/f.replace("LICENSES/", "licenses/")).read_bytes()
        license_file = "TurnipZ-MIT.txt" if label.startswith("TurnipZ") else "StevenMXZ-GPL-3.0.txt"
        files["LICENSES/" + license_file] = (ROOT / "docs/driver-licenses" / license_file).read_bytes()
        files["README.md"] = (ROOT / "docs/DRIVER-PACK.md").read_bytes()
        for item in sorted((ROOT / "licenses/mesa").rglob("*")):
            if item.is_file():
                files["LICENSES/mesa/" + item.relative_to(ROOT / "licenses/mesa").as_posix()] = item.read_bytes()
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for n, b in sorted(files.items()):
                info = zipfile.ZipInfo(n, date_time=(2026, 12, 15, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                z.writestr(info, b)
        dest.write_bytes(stream.getvalue())
        with zipfile.ZipFile(dest) as z:
            require(z.testzip() is None and all(z.read(n)==b for n,b in files.items()))
            require(json.loads(z.read("meta.json"))["libraryName"]==WRAPPER)
        checks.append(sha256(dest.read_bytes())+"  "+dest.name)
    (out/"SHA256SUMS.txt").write_text("\n".join(checks)+"\n",encoding="ascii")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, help="Directory containing the original ZIPs")
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "driver-pack")
    args = parser.parse_args()
    build(args.inputs, args.output)
