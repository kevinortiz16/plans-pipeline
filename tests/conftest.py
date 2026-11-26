import copy
import json
from pathlib import Path

import pytest

from plans_pipeline.config import load_config

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@pytest.fixture(scope="session")
def cfg():
    return load_config()


def _load(name):
    return json.loads((EXAMPLES / name).read_text(encoding="utf-8"))


@pytest.fixture
def guide_data():
    return copy.deepcopy(_load("guide-dmv-diciembre.json"))


@pytest.fixture
def scripts_data():
    return copy.deepcopy(_load("scripts-dmv-diciembre.json"))


@pytest.fixture
def prompts_data():
    return copy.deepcopy(_load("image-prompts-dmv-diciembre.json"))
