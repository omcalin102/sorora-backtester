# Sorora Lab

Sorora Lab is a lightweight research and tooling repo for simulated trading competitions such as IMC Prosperity.

It focuses on:
- Monte Carlo stress testing
- strategy comparison
- interactive local dashboards
- scenario-based robustness analysis
- lightweight manual-side helper tools

## Current features

- Calibrated Monte Carlo backtester for Round 1 style products
- Streamlit dashboard with:
  - MC Report
  - Strategy Compare
  - Path Inspector
  - Manual Tools
  - Team Strategies overview
- Scenario system with configurable market assumptions
- Strategy registry for clean comparison across variants
- Exportable CSV outputs from dashboard pages

## Repo structure

sorora-lab/
  configs/
    scenarios/
    shared/

  data/
    public/
    synthetic/
    processed/
    exports/

  reports/
    generated/

  src/
    sorora/
      core/
      mc/
      analysis/
      dashboard/
      official/
      strategies/

  scripts/
  notebooks/
  tests/

## Installation

Create and activate a virtual environment, then install dependencies:

    py -m venv .venv
    .\.venv\Scripts\Activate.ps1
    py -m pip install -U pip
    py -m pip install -r requirements.txt

## Run the dashboard

    streamlit run src\sorora\dashboard\app.py

## Run the Monte Carlo script

    python scripts\run_mc.py

## Notes on calibration

This repo includes a semi-calibrated Monte Carlo framework designed to be useful for:
- relative strategy comparison
- robustness testing
- scenario stress testing

It is not an exact reproduction of the official IMC Prosperity simulator and should not be treated as a direct predictor of hidden evaluation scores.

## Public vs private work

This public repo is intended to hold:
- reusable tooling
- research infrastructure
- dashboards
- generic strategy templates
- calibration workflow

It should not be treated as the place for private team alpha or live competition edge.

## Team

Sorora

Members:
- Oisin
- Oliver
- Kyan
- Chris