from types import SimpleNamespace

import numpy as np
import pytest

from hls4ml.model.layers import BatchNormalization, Dense
from hls4ml.model.optimizer.passes.bn_fuse import FuseBatchNormalization
from hls4ml.model.types import UnspecifiedPrecisionType


@pytest.mark.parametrize("missing", ["weight", "previous_bias", "scale", "current_bias"])
def test_fusion_skips_when_unquantized_source_is_missing(monkeypatch, missing):
    previous = object.__new__(Dense)
    current = object.__new__(BatchNormalization)
    data = np.ones((1,), dtype=np.float32)
    previous.weights = {
        "weight": SimpleNamespace(data=data.copy(), data_unquantized=data.copy()),
        "bias": SimpleNamespace(data=data.copy(), data_unquantized=data.copy()),
    }
    current.weights = {
        "scale": SimpleNamespace(data=data.copy(), data_unquantized=data.copy()),
        "bias": SimpleNamespace(data=data.copy(), data_unquantized=data.copy()),
    }
    targets = {
        "weight": previous.weights["weight"],
        "previous_bias": previous.weights["bias"],
        "scale": current.weights["scale"],
        "current_bias": current.weights["bias"],
    }
    del targets[missing].data_unquantized
    monkeypatch.setattr(BatchNormalization, "get_input_node", lambda self: previous)
    monkeypatch.setattr(Dense, "get_output_variable", lambda self: SimpleNamespace(type=SimpleNamespace(precision=UnspecifiedPrecisionType())))
    monkeypatch.setattr(Dense, "get_attr", lambda self, key, default=None: default)
    assert FuseBatchNormalization().match(current) is False


def test_fusion_still_matches_when_unquantized_sources_exist(monkeypatch):
    previous = object.__new__(Dense)
    current = object.__new__(BatchNormalization)
    data = np.ones((1,), dtype=np.float32)
    weight = lambda: SimpleNamespace(data=data.copy(), data_unquantized=data.copy())
    previous.weights = {"weight": weight(), "bias": weight()}
    current.weights = {"scale": weight(), "bias": weight()}
    monkeypatch.setattr(BatchNormalization, "get_input_node", lambda self: previous)
    monkeypatch.setattr(Dense, "get_output_variable", lambda self: SimpleNamespace(type=SimpleNamespace(precision=UnspecifiedPrecisionType())))
    monkeypatch.setattr(Dense, "get_attr", lambda self, key, default=None: default)
    monkeypatch.setattr(BatchNormalization, "get_attr", lambda self, key, default=None: default)
    assert FuseBatchNormalization().match(current) is True
