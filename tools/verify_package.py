"""Check package integrity and the Android AArch64 C11 symbol contract."""

import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import struct
import zipfile

ROOT = Path(__file__).resolve().parents[1]
PINS = json.loads((ROOT / "driver.json").read_text(encoding="utf-8"))
DRIVER = "libvulkan_freedreno.so"
WRAPPER = "libdd_turnip_android10.so"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


class Elf:
    def __init__(self, data):
        if (data[:6] != b"\x7fELF\x02\x01"
                or struct.unpack_from("<H", data, 18)[0] != 183
                or struct.unpack_from("<H", data, 16)[0] != 3):
            raise ValueError("Expected an ELF64 little-endian AArch64 shared library")
        self.data = data
        offset = struct.unpack_from("<Q", data, 40)[0]
        size, count, names_index = struct.unpack_from("<HHH", data, 58)
        self.sections = [struct.unpack_from("<IIQQQQIIQQ", data, offset + i * size)
                         for i in range(count)]
        names = self.contents(self.sections[names_index])
        self.named = {self.string(names, section[0]): section for section in self.sections}

    @staticmethod
    def string(data, offset):
        return data[offset:data.index(b"\0", offset)].decode("utf-8")

    def contents(self, section):
        return self.data[section[4]:section[4] + section[5]]

    def strings_for(self, section):
        return self.contents(self.sections[section[6]])

    def needed(self):
        section = self.named[".dynamic"]
        strings = self.strings_for(section)
        return [self.string(strings, value)
                for tag, value in struct.iter_unpack("<QQ", self.contents(section)) if tag == 1]

    def symbols(self):
        section = self.named[".dynsym"]
        strings = self.strings_for(section)
        version_data = self.contents(self.named[".gnu.version"])
        versions = [value[0] & 0x7fff for value in struct.iter_unpack("<H", version_data)]
        result = {}
        for index, symbol in enumerate(struct.iter_unpack("<IBBHQQ", self.contents(section))):
            name, info, other, section_index, _, _ = symbol
            if name:
                result[self.string(strings, name)] = {
                    "defined": section_index != 0, "version": versions[index],
                    "binding": info >> 4, "visibility": other & 3,
                }
        return result

    def version_names(self):
        section = self.named[".gnu.version_d"]
        data, strings = self.contents(section), self.strings_for(section)
        result, offset = {}, 0
        while offset < len(data):
            _, _, index, _, _, auxiliary, next_offset = struct.unpack_from("<HHHHIII", data, offset)
            name = struct.unpack_from("<I", data, offset + auxiliary)[0]
            result[index] = self.string(strings, name)
            if next_offset == 0:
                break
            offset += next_offset
        return result


def c11(name):
    return name == "call_once" or name.startswith(("mtx_", "cnd_", "thrd_"))


def verify(data, require_tested=False):
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate ZIP entries")
        for entry in archive.infolist():
            path = PurePosixPath(entry.filename)
            if path.is_absolute() or ".." in path.parts or "\\" in entry.filename:
                raise ValueError("Unsafe ZIP member path")
            if entry.file_size > 32 * 1024 * 1024:
                raise ValueError("Unexpectedly large ZIP member")
        shared = {name for name in names if name.endswith(".so")}
        if shared != {DRIVER, WRAPPER}:
            raise ValueError("Only the original driver and compatibility wrapper may be shipped")
        required = {
            "meta.json", "provenance.json", "driver.json", "SOURCE.txt", "README.md",
            "LICENSE", "THIRD_PARTY_NOTICES.md", "licenses/AOSP-BSD-2-Clause.txt",
            "licenses/mesa/MIT", "licenses/mesa/license.rst", "docs/TESTING.md",
            "docs/BUILDING.md", "tools/build_driver.py", "tools/verify_package.py",
            "compat/threads_compat.c", "compat/threads_compat.map",
            "compat/threads_test.c", "compat/DroidDeckCompatProbe.java",
        }
        if not required.issubset(names):
            raise ValueError("Missing package source, documentation, or license notices")
        if json.loads(archive.read("driver.json")) != PINS:
            raise ValueError("Package pins differ from repository pins")
        meta = json.loads(archive.read("meta.json"))
        if meta.get("libraryName") != WRAPPER or meta.get("minApi") != 29:
            raise ValueError("Incorrect display-driver metadata")
        driver, wrapper = archive.read(DRIVER), archive.read(WRAPPER)
        if sha256(driver) != PINS["driverSha256"]:
            raise ValueError("Upstream driver checksum mismatch")
        if sha256(archive.read("compat/threads_compat.c")) != PINS["threadsSourceSha256"]:
            raise ValueError("Phone-tested C source checksum mismatch")
        tested = sha256(wrapper) == PINS["testedWrapperSha256"]
        if require_tested and not tested:
            raise ValueError("Wrapper differs from the phone-tested binary")
        provenance = json.loads(archive.read("provenance.json"))
        if (provenance.get("driverSha256") != sha256(driver)
                or provenance.get("wrapperSha256") != sha256(wrapper)):
            raise ValueError("Provenance payload checksums do not match")
        driver_elf, wrapper_elf = Elf(driver), Elf(wrapper)
        if sorted(wrapper_elf.needed()) != sorted([DRIVER, "libc.so"]):
            raise ValueError("Unexpected wrapper dependencies")
        imports = {name for name, symbol in driver_elf.symbols().items()
                   if c11(name) and not symbol["defined"]}
        exports = {name: symbol for name, symbol in wrapper_elf.symbols().items()
                   if c11(name) and symbol["defined"]}
        versions = wrapper_elf.version_names()
        if "call_once" not in imports or not imports.issubset(exports):
            raise ValueError("Wrapper does not satisfy the driver's C11 imports")
        for name in imports:
            symbol = exports[name]
            if (versions.get(symbol["version"]) != "LIBC_R"
                    or symbol["binding"] != 1 or symbol["visibility"] != 0):
                raise ValueError("Incorrect symbol version or visibility: " + name)
        return {
            "archiveSha256": sha256(data), "driverSha256": sha256(driver),
            "wrapperSha256": sha256(wrapper), "matchesPhoneTestedBinaries": tested,
            "c11ImportsSatisfied": sorted(imports), "members": len(names),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--require-tested-binaries", action="store_true")
    args = parser.parse_args()
    print(json.dumps(verify(args.archive.read_bytes(), args.require_tested_binaries), indent=2))


if __name__ == "__main__":
    main()
