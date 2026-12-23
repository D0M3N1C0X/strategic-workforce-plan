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

# ---- The link to workforce-cost-model ---------------------------------------------------------------------------
# Its settings and employer-cost rules, copied at a pinned commit and checksum (data/source): FY2027 demand is its
# headcount plan, and every cost here is computed with its rules, so the two repositories price people the same way.
WCM_REPO = "https://github.com/D0M3N1C0X/workforce-cost-model"
WCM_COMMIT = "bdcfa57"
WCM_FILES = {DATA / "source" / "wcm_config.py.txt": "7a70c7db813539b8cb5600ad6ea172945dde4c80407c73f995dc6fac84ff2fc9",
             DATA / "source" / "wcm_employer_cost.py.txt":
                 "d275a8e602f7967ed0340ee2a2894c703989e685d03e5a1d504a5b6c1e7ba2e2"}

# The browser tool prices a person and reads a staff file with the People budget tool's own files, copied unchanged.
BUDGET_COMMIT = "3f4485b"
BUDGET_FILES = {ROOT / "web" / path: digest for path, digest in {
    "budget/plan.js":
        "099cbb4f1f8aab021aa3fece5fee823dc0c8ba91aeffab84a2dd52b62b1abf33",
    "budget/staff.js":
        "b29c0fe4d822a5a2d54fb8b9ad16a992f01994243c788fcf085476defc878b98",
    "budget/tool.json":
        "8d1d7e125c67defbfece849217e326c702615f7bc9b8cbd699ac772bd6fdf912",
    "budget/workfile.js":
        "27ad905ccb42637a2b183777e5f9a02eae5389d7a417d147721185c3ea394b0e",
}.items()}

# ---- Demand after FY2027: the business's drivers, by department - illustrative -------------------------------------
# Yearly change in work volume, and in output per person (productivity or automation) taken off it. Customer
# Service's automation reaches the first two levels only: contacts the first line handled go to self-service.
VOLUME = {"Customer Service": 0.03, "Operations": 0.02, "Tech": 0.08, "Sales": 0.04, "Finance": 0.01, "HR": 0.0}
PRODUCTIVITY = {"Customer Service": 0.0, "Operations": 0.01, "Tech": 0.0, "Sales": 0.0, "Finance": 0.0, "HR": 0.0}
AUTOMATION = {"department": "Customer Service", "levels": ["L1", "L2"], "rate": 0.08}
# HR is sized on the rest of the organisation: the same ratio of HR staff to everyone else as today.
RATIO_DEPARTMENT = "HR"
# Contractors cover each vacancy while it is open, at this multiple of the loaded cost - illustrative.
CONTRACTOR_PREMIUM = 1.4

# ---- Official sources (sources.py) -------------------------------------------------------------------------------
RETIREMENT = DATA / "sources" / "retirement_ages.csv"
VACANCIES = DATA / "sources" / "eurostat_jvr.csv"
# Spain lets a long career retire at 65 (38 years 6 months of contributions from 2027); the file does not hold
# contribution years, so the plan uses the general age and shows the long-career case beside it.
ES_LONG_CAREER_AGE = 65.0
# Job vacancy rates (Eurostat jvs_q_nace2) for the sector each department hires from: a functional proxy, the
# department's labour market is not one NACE sector.
# NACE Rev. 2.1 (jvs_q_r21): O administrative and support, H transport and storage, K computer programming and
# information services, G trade, L finance and insurance, N professional, scientific and technical.
DEPT_NACE = {"Customer Service": "O", "Operations": "H", "Tech": "K", "Sales": "G", "Finance": "L", "HR": "N"}
ALL_NACE = "B-T"
VACANCY_QUARTERS = ["2025-Q4", "2026-Q1", "2026-Q2", "2026-Q3"]
# Time to hire scales with how tight the market is: workforce-cost-model's time to hire at the EU's average vacancy
# rate (all activities), more where vacancies are scarcer to fill, kept between these bounds (months).
HIRE_MONTHS_BOUNDS = (1.0, 6.0)

# ---- Skills and internal mobility (skills.py) --------------------------------------------------------------------
# One ESCO occupation per department and seniority band (L1-L3, L4-L6): the closest the EU's classification has to
# the work, a proxy a client would replace with its own job architecture.
# ESCO v1.2.0 as job-search-agent packs it: its occupation matcher and packed data are a dependency pinned to a
# commit (requirements.txt), and skill URIs and full names come from the crawl it keeps on its `esco` branch, read
# at a pinned commit and checksum by fetch_esco.py. One ESCO version for the whole portfolio.
ESCO_VERSION = "v1.2.0"
ESCO_LANGUAGES = ("en", "it", "pl", "de", "es")       # English and the four countries' languages
COUNTRY_LANGUAGE = {"IT": "it", "PL": "pl", "DE": "de", "ES": "es"}
JSA_REPO = "https://github.com/D0M3N1C0X/job-search-agent"
ESCO_DUMP_COMMIT = "3fc87715e16b0ab2189429f8b909e59d48876ff3"
ESCO_DUMP_URL = f"https://raw.githubusercontent.com/D0M3N1C0X/job-search-agent/{ESCO_DUMP_COMMIT}/esco-dump.json.gz"
ESCO_DUMP_SHA256 = "c90d4ade60e47ed3d024556392bc43d1d7d558899be3103c30da6ce09a2ebdf4"
ESCO_SKILL_NAMES = DATA / "sources" / "esco_skill_names.json.gz"
ESCO_OCCUPATIONS = {
    ("Customer Service", "junior"): "0ededdc2-050a-4ec3-8e70-6295105fcd19",    # call centre agent
    ("Customer Service", "senior"): "9d2aae3e-cbfe-409f-86cc-7cef9cd0435a",    # contact centre supervisor
    ("Operations", "junior"): "b2e81332-0972-4e0f-9a4d-1d15c9c9513b",          # back office specialist
    ("Operations", "senior"): "823db06f-25e1-4658-b063-d6ef956b41f5",          # logistics and distribution manager
    ("Tech", "junior"): "bd272aee-adc9-4a06-a15c-a73b4b4a46a7",                # ICT application developer
    ("Tech", "senior"): "d0aa0792-4345-474b-9365-686cf4869d2e",                # software architect
    ("Sales", "junior"): "2eac08c2-a81a-46fc-8d75-eb0e0f3e0f6d",               # sales account manager
    ("Sales", "senior"): "a7594892-ff23-4e2a-aedf-2f967ebca15c",               # sales manager
    ("Finance", "junior"): "bfe142b9-a049-4d41-89c4-fd2f34ac56b6",             # accounting assistant
    ("Finance", "senior"): "30f3ea93-882a-4525-841c-1d5b4b64076f",             # financial manager
    ("HR", "junior"): "d3e32e5e-7f24-48e3-b939-e4f800eb62fb",                  # human resources officer
    ("HR", "senior"): "f605bcd2-90b6-45a0-a558-d05016d68a77",                  # human resources manager
}
JOB_TITLES_FILE = DATA / "source" / "job_titles.csv"       # synthetic: the titles an HRIS would hold, by cell
ESCO_OCC_FILE = DATA / "sources" / "esco_occupations.csv"
ESCO_SKILLS_FILE = DATA / "sources" / "esco_skills.csv"
OPTIONAL_WEIGHT = 0.5          # an optional skill counts half an essential one in the overlap
# A move is open when the two roles share at least this much of their skills (weighted Jaccard), in the same
# country, at the same level; retraining takes up to MAX_RETRAIN_MONTHS, in proportion to the share of the new role's
# essential skills the old one lacks - illustrative.
MOVE_THRESHOLD = 0.10
MAX_RETRAIN_MONTHS = 6.0
# Talent pools: for the POOL_CELLS hardest cells to fill, the POOL_SIZE closest outside ESCO occupations.
POOL_CELLS = 3
POOL_SIZE = 5
