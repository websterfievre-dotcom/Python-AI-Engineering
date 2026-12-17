"""Create the local configuration without overwriting an existing .env."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def ensure_env(root: Path = ROOT) -> bool:
    target = root / ".env"
    if target.exists():
        return False
    template = (root / ".env.example").read_bytes()
    try:
        with target.open("xb") as file:
            file.write(template)
    except FileExistsError:
        # Another process may have created it since the first check.
        return False
    return True


def main() -> None:
    if ensure_env():
        print(".env criado. Abra o arquivo e preencha suas chaves.")
    else:
        print(".env já existe. Nenhum valor foi alterado.")


if __name__ == "__main__":
    main()
