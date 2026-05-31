"""Wrapper around the `dart` CLI from invest-skills/dart."""
import json
import subprocess
from typing import Any


def _run(args: list[str]) -> Any:
    result = subprocess.run(["dart"] + args, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"dart error: {result.stderr.strip()}")
    text = result.stdout.strip()
    if not text:
        return None
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return text


class DARTClient:
    """Access DART disclosure data via the `dart` CLI."""

    def company(self, name: str) -> dict:
        """Company overview by exact name."""
        return _run(["company", name])

    def search_company(self, partial_name: str) -> list[dict]:
        """Find companies by partial name match."""
        result = _run(["company-by-name", partial_name])
        return result if isinstance(result, list) else [result]

    def finstate(self, company: str, year: int) -> list[dict]:
        """Annual financial statements for *company* and *year*."""
        return _run(["finstate", company, str(year)])

    def shareholders(self, company: str) -> list[dict]:
        """Major shareholders list."""
        return _run(["shareholders", company])

    def disclosures(
        self,
        company: str,
        start: str,
        end: str | None = None,
        kind: str | None = None,
    ) -> list[dict]:
        """Recent filings for *company*."""
        args = ["list", company, "--start", start]
        if end:
            args += ["--end", end]
        if kind:
            args += ["--kind", kind]
        result = _run(args)
        return result if isinstance(result, list) else []

    def report(self, company: str, item: str, year: int) -> Any:
        """Business report section (e.g., '배당', '직원')."""
        return _run(["report", company, item, str(year)])

    def find_corp_code(self, code_or_name: str) -> str:
        """Return DART corp_code for a stock code or company name."""
        result = _run(["find-corp-code", code_or_name])
        if isinstance(result, dict):
            return result.get("corp_code", "")
        return str(result)
