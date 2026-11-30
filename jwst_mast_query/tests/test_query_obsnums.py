"""The --obsnums selection must not be hidden by the --lookbacktime window.

Regression test for GO-6882 obs 63 (RXCJ0949+1707): those data were taken in
2025, so the default/one-day or 120-day lookback window excluded them and the
tool reported "no results" even though --obsnums named them explicitly.
"""
import pytest
from astropy.time import Time

from jwst_mast_query import jwst_query
from jwst_mast_query.utils.constants import PARAM_DEFAULTS


def _bare(params=None, verbose=1):
	"""A query_mast instance with only the attributes get_mjd_limits needs."""
	obj = object.__new__(jwst_query.query_mast)
	obj.params = dict(PARAM_DEFAULTS)
	if params:
		obj.params.update(params)
	obj.verbose = verbose
	return obj


def test_lookbacktime_skipped_when_obsnums_given(capsys):
	obj = _bare({'lookbacktime': 120.0, 'obsnums': [63]})
	mjd_min, mjd_max = obj.get_mjd_limits()
	assert mjd_min is None
	assert mjd_max is not None
	assert '--obsnums given' in capsys.readouterr().out


def test_lookbacktime_applied_without_obsnums():
	obj = _bare({'lookbacktime': 120.0, 'obsnums': None})
	mjd_min, mjd_max = obj.get_mjd_limits()
	assert mjd_min is not None
	assert mjd_max - mjd_min == pytest.approx(120.0, abs=0.2)


def test_explicit_date_select_still_wins():
	obj = _bare({'lookbacktime': 120.0, 'obsnums': [63], 'date_select': ['60000', '60010']})
	mjd_min, mjd_max = obj.get_mjd_limits()
	assert mjd_min == pytest.approx(60000.0)
	assert mjd_max == pytest.approx(60010.0)


def test_default_lookbacktime_is_100_days():
	"""The default window must be wide enough to reach archived programmes."""
	assert PARAM_DEFAULTS['lookbacktime'] == 100.0
	obj = _bare({'obsnums': None})
	mjd_min, _ = obj.get_mjd_limits()
	assert Time.now().mjd - mjd_min == pytest.approx(100.0, abs=0.2)
