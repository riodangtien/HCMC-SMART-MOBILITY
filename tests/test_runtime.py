import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.dummy import DummyRegressor


def test_scientific_runtime():
    features = np.arange(3).reshape(-1, 1)
    target = pd.Series([3, 6, 9])
    predictions = DummyRegressor(strategy="mean").fit(features, target).predict(features)
    assert np.allclose(predictions, [6, 6, 6])
    assert norm.cdf(0) == 0.5
