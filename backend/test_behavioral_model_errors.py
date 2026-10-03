import sys
from pathlib import Path

import pytest

sys.path.append(str(Path(__file__).parent.parent))

from backend.behavioral_model import prepare_behavioral_data


def test_invalid_dataset_input():
    with pytest.raises(AttributeError):
        prepare_behavioral_data(None)


def test_invalid_text_input():
    dataset = {
        "Normal": [123]
    }

    with pytest.raises(ValueError):
        prepare_behavioral_data(dataset)


def test_empty_dataset():
    features, labels = prepare_behavioral_data({})

    assert features == []
    assert labels == []