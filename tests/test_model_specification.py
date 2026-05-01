from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
MODEL_RESULTS = ROOT / "results" / "model_outputs" / "model_results.csv"


def test_model_result_files_exist():
    assert MODEL_RESULTS.exists()
    assert (ROOT / "results" / "model_outputs" / "model_results_robust.csv").exists()


def test_capm_contains_market_beta_only():
    results = pd.read_csv(MODEL_RESULTS)
    capm = results[results["model"] == "CAPM"]
    assert capm["market_beta"].notna().all()
    assert capm["SMB_beta"].isna().all()
    assert capm["HML_beta"].isna().all()


def test_ff3_contains_market_smb_and_hml_betas():
    results = pd.read_csv(MODEL_RESULTS)
    ff3 = results[results["model"] == "FF3"]
    assert ff3["market_beta"].notna().all()
    assert ff3["SMB_beta"].notna().all()
    assert ff3["HML_beta"].notna().all()


def test_adjusted_r_squared_is_within_valid_range():
    results = pd.read_csv(MODEL_RESULTS)
    assert (results["adjusted_r_squared"] <= 1.0).all()
    assert (results["adjusted_r_squared"] > -1.0).all()

