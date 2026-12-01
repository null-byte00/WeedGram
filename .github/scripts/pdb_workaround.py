"""Apply the PDB workaround from AyuGram's Windows build notes.

The upstream docs patch two files in the cmake submodule. Doing it in
Python keeps the edit working whether the checkout uses LF or CRLF.
"""

from pathlib import Path


def newline_of(text):
    return "\r\n" if "\r\n" in text else "\n"


def patch_options(path):
    text = path.read_text(encoding="utf-8")
    needle = "/MP     # Enable multi process build."
    if needle not in text:
        if "/FS" in text:
            return
        raise SystemExit(f"{path}: /MP line not found")
    nl = newline_of(text)
    text = text.replace(
        needle,
        "/FS     # One compiler process. /MP blows the 16 GB runner heap.",
        1,
    )
    path.write_bytes(text.encode("utf-8"))


def patch_variables(path):
    text = path.read_text(encoding="utf-8")
    marker = "set(CMAKE_MSVC_DEBUG_INFORMATION_FORMAT"
    start = text.find(marker)
    if start < 0:
        raise SystemExit(f"{path}: debug information format not found")
    end = text.find(")", start)
    if end < 0:
        raise SystemExit(f"{path}: debug information format is truncated")
    block = text[start:end + 1]
    if "Debug,RelWithDebInfo" in block and "FORCE" in block:
        return
    old = (
        '"$<$<CONFIG:Debug>:ProgramDatabase>'
        '$<$<NOT:$<CONFIG:Debug>>:Embedded>"'
    )
    new = (
        '"$<$<CONFIG:Debug,RelWithDebInfo>:ProgramDatabase>'
        '$<$<CONFIG:Release,MinSizeRel>:Embedded>"'
    )
    if old not in block:
        raise SystemExit(f"{path}: expected generator expression was not in the block")
    new_block = block.replace(old, new, 1)
    if not new_block.endswith("FORCE)"):
        new_block = new_block[:-1] + " FORCE)"
    text = text[:start] + new_block + text[end + 1:]
    path.write_bytes(text.encode("utf-8"))


def repo_root():
    root = Path(__file__).resolve()
    while not (root / "Telegram" / "configure.bat").exists():
        if root.parent == root:
            raise SystemExit("repo root not found from " + str(Path(__file__)))
        root = root.parent
    return root


def main():
    root = repo_root()
    patch_options(root / "cmake" / "options_win.cmake")
    patch_variables(root / "cmake" / "variables.cmake")
    print("pdb workaround applied")


if __name__ == "__main__":
    main()
