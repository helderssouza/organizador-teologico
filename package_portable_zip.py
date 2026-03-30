from __future__ import annotations

from pathlib import Path
import zipfile


ROOT_DIR = Path(__file__).resolve().parent
APP_DIR = ROOT_DIR / "dist" / "TEOliv"
OUTPUT_ZIP = ROOT_DIR / "dist" / "TEOliv-portable.zip"


def main() -> None:
    if not (APP_DIR / "TEOliv.exe").exists():
        raise SystemExit("Executavel nao encontrado em dist\\TEOliv\\TEOliv.exe. Rode build_exe.bat primeiro.")

    with zipfile.ZipFile(OUTPUT_ZIP, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in APP_DIR.rglob("*"):
            if path.is_file():
                archive.write(path, arcname=str(Path("TEOliv") / path.relative_to(APP_DIR)))

    print(OUTPUT_ZIP)


if __name__ == "__main__":
    main()
