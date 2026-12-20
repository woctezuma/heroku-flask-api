import os
from unittest.mock import patch

from run import debug_enabled


def test_debug_disabled_by_default():
    with patch.dict(os.environ, {}, clear=True):
        assert not debug_enabled()


def test_debug_environment_values():
    for value in ("1", "true", "TRUE", "yes", "on"):
        with patch.dict(os.environ, {"FLASK_DEBUG": value}, clear=True):
            assert debug_enabled()

    for value in ("0", "false", "no", "off", ""):
        with patch.dict(os.environ, {"FLASK_DEBUG": value}, clear=True):
            assert not debug_enabled()
