"""
Reproduce the integration brand logo from the repository's approved wordmark.

The icons (icon, icon@2x, dark_icon, dark_icon@2x) are design exports and are
committed as they are; this script does not generate them.
"""

from pathlib import Path

from PIL import Image


def main() -> None:
    """Copy the wordmark into the brand folder unchanged."""
    root = Path(__file__).resolve().parents[1]
    brand = root / "custom_components/airbeld/brand"
    source = Image.open(root / "images/airbeld.png").convert("RGBA")
    source.save(brand / "logo.png")


if __name__ == "__main__":
    main()
