"""
The one module that names Home Assistant's pytest plugin.

``pytest-homeassistant-custom-component`` ended at Home Assistant 2026.10; its
successor is ``pytest-homeassistant``. Both locked projects install the old one
and the nightly environment installs the new one, so every test takes these
helpers from here. Both plugins register their fixtures through a pytest entry
point; this module only re-exports the helpers the tests import by name.
"""

try:
    import pytest_homeassistant  # noqa: F401 — presence check only
except ModuleNotFoundError as err:
    # Only "the successor is not installed" selects the old plugin; an import
    # error from inside an installed successor must surface.
    if err.name != "pytest_homeassistant":
        raise
    from pytest_homeassistant_custom_component.common import MockConfigEntry
    from pytest_homeassistant_custom_component.components.recorder.common import (
        async_recorder_block_till_done,
    )
else:
    from pytest_homeassistant.common import MockConfigEntry
    from pytest_homeassistant.components.recorder.common import (
        async_recorder_block_till_done,
    )

__all__ = ["MockConfigEntry", "async_recorder_block_till_done"]
