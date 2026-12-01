"""Point the Windows library prepare script at packages MSYS2 still ships.

The mingw64 build of diffutils is gone from the current mirrors. The msys
package still provides diff.exe, so the prepare script has to install that
and keep usr\\bin on PATH for later stages.
"""

from pathlib import Path


def repo_root():
    root = Path(__file__).resolve()
    while not (root / "Telegram" / "configure.bat").exists():
        if root.parent == root:
            raise SystemExit("repo root not found")
        root = root.parent
    return root


def main():
    path = repo_root() / "Telegram" / "build" / "prepare" / "prepare.py"
    text = path.read_text(encoding="utf-8")
    old_pkg = "mingw-w64-x86_64-diffutils"
    if old_pkg not in text and "diffutils ^" in text and "msys64\\\\usr\\\\bin" in text:
        print("msys packages already adjusted")
        return
    if old_pkg not in text:
        raise SystemExit("mingw diffutils package line not found")
    text = text.replace(old_pkg, "diffutils", 1)
    needle = "'ThirdParty\\\\msys64\\\\mingw64\\\\bin',"
    insert = "'ThirdParty\\\\msys64\\\\usr\\\\bin',\n    " + needle
    if needle not in text:
        raise SystemExit("msys PATH prefix not found")
    if "msys64\\\\usr\\\\bin" not in text:
        text = text.replace(needle, insert, 1)
    path.write_bytes(text.encode("utf-8"))
    print("msys packages adjusted")


if __name__ == "__main__":
    main()
