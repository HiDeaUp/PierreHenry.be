"""Flag employer names outside the public pages where attribution was reviewed.

Names and high-level responsibilities can establish professional context.
Review new references for accuracy and confidentiality before allowing them here.
"""
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
EMPLOYERS = {
    "ANZ": r"\bANZ\b",
    "Zambrero": r"\bZambrero\b",
    "Sine": r"\bSine\b",
    "Honeywell": r"\bHoneywell\b",
    "Updoc": r"\bUpdoc\b",
    "FIG Health": r"\bFIG\s+Health\b",
    "Eyemagnet": r"\bEyemagnet\b",
}
PATTERNS = {name: re.compile(pattern, re.IGNORECASE) for name, pattern in EMPLOYERS.items()}
EXPERIENCE = frozenset(EMPLOYERS)
APPROVED = {
    "index.html": EXPERIENCE,
    "index-fr.html": EXPERIENCE,
    "tools/generate-french-pages.py": EXPERIENCE,
    "case-ordering-reliability.html": {"Zambrero"},
    "case-ordering-reliability-fr.html": {"Zambrero"},
    "case-cloud-healthcare.html": {"FIG Health"},
    "case-cloud-healthcare-fr.html": {"FIG Health"},
    "tools/generate-service-pages.py": {"Zambrero", "FIG Health"},
}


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


def unreviewed_references(path, content):
    approved = APPROVED.get(str(path), set())
    for number, line in enumerate(content.splitlines(), 1):
        for name, pattern in PATTERNS.items():
            if name not in approved and pattern.search(line):
                yield number, name


def main():
    findings = []
    for path in public_copy_files():
        for number, name in unreviewed_references(path, (ROOT / path).read_text(encoding="utf-8")):
            findings.append(f"{path}:{number}: {name}")
    if findings:
        print("Review new employer references in public copy:")
        print("\n".join(findings))
        return 1
    print("No unreviewed employer references found in public marketing copy.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
