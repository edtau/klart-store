"""Ett litet exempel för KLART Kod."""
from pathlib import Path


def hitta_anteckningar(mapp: Path, sökord: str) -> list[Path]:
    """Hitta Markdown-filer med sökordet i namnet."""
    filer = mapp.rglob("*.md")
    return sorted(
        fil for fil in filer
        if sökord.casefold() in fil.stem.casefold()
    )


if __name__ == "__main__":
    hem = Path.home() / "Anteckningar"
    träffar = hitta_anteckningar(hem, "projekt")

    for nummer, fil in enumerate(träffar, start=1):
        print(f"{nummer:02}  {fil.stem}")
