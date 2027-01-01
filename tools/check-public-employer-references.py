"""Flag former-employer names in public marketing copy.

The professional CV is excluded because factual employment history
can name employers. Review those separately before publishing.
"""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EMPLOYERS = re.compile(
    r"\b(?:Updoc|FIG\s+Health|Zambrero|Sine\s*[/&]\s*Honeywell|"
    r"Honeywell|Eyemagnet|ANZ)\b",
    re.IGNORECASE,
)


def public_copy_files():
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z"], cwd=ROOT, text=True
    ).split("\0")
    generators = {
        "tools/generate-french-pages.py",
        "tools/generate-service-pages.py",
        "tools/professional-pdfs/pierre-henry-soria-consulting-and-services.html",
    }
    for name in tracked:
        path = Path(name)
        if name in generators or (
            len(path.parts) == 1 and path.suffix in {".html", ".md", ".txt", ".xml"}
        ):
            yield path


def main():
    findings = []
    for path in public_copy_files():
        for number, line in enumerate((ROOT / path).read_text(encoding="utf-8").splitlines(), 1):
            if EMPLOYERS.search(line):
                findings.append(f"{path}:{number}")
    if findings:
        print("Review employer references in public copy:")
        print("\n".join(findings))
        return 1
    print("No former-employer names found in public marketing copy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
