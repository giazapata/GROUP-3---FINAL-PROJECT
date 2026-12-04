"""Tests for src/visualize.py (Member 5). Run with:  pytest tests/test_visualize.py"""
import matplotlib

matplotlib.use("Agg")  # headless backend; must be set before pyplot is used

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from src import visualize as viz


@pytest.fixture
def master():
    return viz.make_mock_master(seed=1)


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


ALL_PLOTS = [
    viz.plot_density_ranking,
    viz.plot_population_regression,
    viz.plot_colocation_and_mix,
]


# ---------------- normal inputs ----------------
@pytest.mark.parametrize("func", ALL_PLOTS)
def test_returns_figure(func, master):
    fig = func(master)
    assert isinstance(fig, matplotlib.figure.Figure)
    assert len(fig.axes) >= 2


@pytest.mark.parametrize("func", ALL_PLOTS)
def test_saves_png_and_creates_folder(func, master, tmp_path):
    out = tmp_path / "nested" / "dir" / "fig.png"
    func(master, out_path=out)
    assert out.exists() and out.stat().st_size > 0


def test_generate_all_writes_three_files(master, tmp_path):
    paths = viz.generate_all(master, tmp_path)
    assert len(paths) == 3
    assert all(p.exists() for p in paths)


def test_plot_functions_do_not_modify_input(master):
    before = master.copy(deep=True)
    for func in ALL_PLOTS:
        func(master)
    pd.testing.assert_frame_equal(master, before)


def test_density_ranking_has_one_point_per_lgu(master):
    fig = viz.plot_density_ranking(master)
    ax = fig.axes[0]
    assert len(ax.get_yticklabels()) == len(master)


def test_works_without_low_coverage_flag(master):
    fig = viz.plot_population_regression(master.drop(columns="low_coverage_flag"))
    assert isinstance(fig, matplotlib.figure.Figure)


def test_flagged_lgus_get_extra_legend_entry(master):
    fig = viz.plot_population_regression(master)
    labels = [t.get_text() for t in fig.axes[0].get_legend().get_texts()]
    assert any("under-mapped" in t for t in labels)


# ---------------- service mix shares ----------------
def test_service_mix_rows_sum_to_100(master):
    shares = viz.service_mix_shares(master)
    assert shares.shape == (len(master), 7)
    np.testing.assert_allclose(shares.sum(axis=1), 100.0)


def test_service_mix_handles_zero_total(master):
    master.loc[0, list(viz.CATEGORY_COLS.values())] = 0
    shares = viz.service_mix_shares(master)
    assert (shares.iloc[0] == 0).all()
    assert not shares.isna().any().any()


# ---------------- invalid inputs ----------------
@pytest.mark.parametrize("func", ALL_PLOTS)
def test_empty_dataframe_raises(func, master):
    with pytest.raises(ValueError, match="empty"):
        func(master.iloc[0:0])


@pytest.mark.parametrize("func", ALL_PLOTS)
def test_non_dataframe_raises(func):
    with pytest.raises(TypeError):
        func([1, 2, 3])


@pytest.mark.parametrize(
    "func, col",
    [
        (viz.plot_density_ranking, "pharmacy_per_10k"),
        (viz.plot_population_regression, "clinic_std_resid"),
        (viz.plot_colocation_and_mix, "other_n"),
    ],
)
def test_missing_column_raises_and_names_it(func, col, master):
    with pytest.raises(ValueError, match=col):
        func(master.drop(columns=col))
        