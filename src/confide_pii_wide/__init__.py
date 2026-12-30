"""Wide-only local review draft. Inspect all unmasked text before sharing."""

import importlib.util
from pathlib import Path

from confide_pii_build.notice import WARNING
from ._data import Bundle

__all__ = ["Review", "WARNING"]


class Review:
    """Verify and open a snapshot of local dictionaries for wide-mode review."""

    def __init__(self, directory):
        bundle = Bundle(directory)
        # Each instance owns a grammar module. No data directory enters sys.path.
        spec = importlib.util.spec_from_file_location(
            "confide_pii_wide._grammar", Path(__file__).with_name("_grammar.py")
        )
        if spec is None or spec.loader is None:
            raise ImportError("Missing review grammar")
        module = importlib.util.module_from_spec(spec)
        module._bundle = bundle
        spec.loader.exec_module(module)
        self._scan_wide = module._review

    def spans(self, text):
        """Return proposed masks in Unicode code points, end exclusive."""
        if not isinstance(text, str):
            raise TypeError("Expected one Unicode string")
        return self._scan_wide(text)

    def draft(self, text):
        """Replace spans with type labels. Undetected material remains visible."""
        result = []
        cursor = 0
        for start, end, kind, _ in self.spans(text):
            result.extend((text[cursor:start], "[" + kind + "]"))
            cursor = end
        result.append(text[cursor:])
        return "".join(result)
