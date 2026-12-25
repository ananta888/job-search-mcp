"""Installiert StepStone in der aktuellen MCP-venv und prüft den Browser lokal."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main() -> None:
    if sys.prefix == sys.base_prefix:
        raise SystemExit("Bitte mit dem Python der MCP-venv starten.")
    root = Path(__file__).resolve().parents[1]
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "--no-input", "-e", ".[stepstone]"],
        cwd=root,
        check=True,
    )
    from job_search_mcp.infrastructure.browser import CamoufoxEngine, camoufox_bereit

    if not camoufox_bereit():
        # Ab v159 heißt das Programm camoucat, camoufox 0.5.4 erwartet camoufox.
        version = os.environ.get("CAMOUFOX_VERSION", "official/stable/158.0.1-beta.41")
        command = [sys.executable, "-m", "camoufox"]
        with tempfile.TemporaryDirectory(dir=sys.prefix) as tmp:
            env = {**os.environ, "TMPDIR": tmp, "TEMP": tmp, "TMP": tmp}
            subprocess.run([*command, "fetch", version], check=True, env=env)
            subprocess.run([*command, "set", version], check=True, env=env)
    with CamoufoxEngine().oeffne_sitzung(headless=True) as (page, _):
        page.set_content("<title>StepStone-Test</title>")
        if page.title() != "StepStone-Test":
            raise RuntimeError("Browser-Test fehlgeschlagen.")
    print("StepStone bereit. Server neu starten und StepStone als Quelle wählen.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit(
            f"StepStone nicht bereit: {exc}\nDie Basissuche bleibt verfügbar. "
            "Download, Speicherplatz und Browser-Bibliotheken prüfen und erneut starten."
        ) from exc
