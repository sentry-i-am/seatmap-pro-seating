import tomllib
from pathlib import Path

import pytest

import seatmap_pro
from seatmap_pro.apps import PretixMeta

PYPROJECT = Path(__file__).parents[1] / 'pyproject.toml'


@pytest.mark.skipif(not PYPROJECT.exists(), reason='runs from the plugin repository only')
def test_version_comes_from_the_package():
    project = tomllib.loads(PYPROJECT.read_text())['project']
    assert project['name'] == 'seatmap-pro-seating'
    assert seatmap_pro.__version__ == project['version']
    assert PretixMeta.version == seatmap_pro.__version__
