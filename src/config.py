"""
Every assumption the plan uses, in one place. The employer is the one the rest of the portfolio analyses: the
4,000-person organisation of hr-people-analytics in Milan, Kraków, Munich and Barcelona, the same file with the same
checksum as in workforce-cost-model and pay-transparency-readiness-kit.
"""
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
REPORTS = ROOT / "reports"
SOURCE_EMPLOYEES = DATA / "source" / "employees.csv"
SOURCE_REPO = "https://github.com/D0M3N1C0X/hr-people-analytics"
SOURCE_COMMIT = "201495b"
SOURCE_SHA256 = "372723241e92aa3d233c9298f8a0d2e713e72ff8f0c989e24a7bf743fc7da79c"

COUNTRIES = ["IT", "PL", "DE", "ES"]
SITES = {"IT": "Milan", "PL": "Kraków", "DE": "Munich", "ES": "Barcelona"}
DEPARTMENTS = ["Customer Service", "Operations", "Tech", "Sales", "Finance", "HR"]
LEVELS = ["L1", "L2", "L3", "L4", "L5", "L6"]

# The history: the hr-people-analytics window, FY2026 = 1 July 2025 to 30 June 2026. Exits are known only inside it.
WINDOW_START = date(2025, 7, 1)
SNAPSHOT = date(2026, 6, 30)
# The plan: three fiscal years from the snapshot, FY2027 to FY2029, each to 30 June.
YEARS = ["FY2027", "FY2028", "FY2029"]

SEED = 2027
SIMULATIONS = 2000
# Shrinkage: a cell's rate borrows this many person-years from its parent (country and department), so a cell of
# five people does not get a rate of 0% or 40% from one leaver. Chosen by the backtest (supply.backtest).
SHRINK = 20.0
INTERVAL = 0.80
