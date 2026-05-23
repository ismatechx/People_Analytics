#!/usr/bin/env python3
"""
Talent Cockpit — Synthetic data generator.

Produces data.js consumable by index.html. Aligns aggregates with the
source workbook (people Analytics.ods): 555 emp at Apr'25, 5-stage funnel
100/90/84/79/75, and the 13-month trend Apr'24 -> Apr'25.
"""
import json, random
from datetime import date, timedelta

random.seed(42)

AS_OF = date(2025, 4, 30)

JOB_LEVELS = ["JL1", "JL2", "JL3", "JL4", "JL5", "JL6", "JL7"]
JL_WEIGHTS = [5, 15, 30, 25, 15, 7, 3]

PPC_BY_JL  = {"JL1": 1200, "JL2": 1800, "JL3": 2600, "JL4": 3800,
              "JL5": 5500, "JL6": 7800, "JL7": 11000}
RATE_BY_JL = {"JL1": 2500, "JL2": 3500, "JL3": 5000, "JL4": 7000,
              "JL5": 10000, "JL6": 14000, "JL7": 20000}

LOCATIONS = ["Bangalore", "Chennai", "Hyderabad", "Pune", "Mumbai", "Noida"]
PROJECT_TYPES = ["T&M", "Fixed Price", "Internal", "Pilot"]
SKILLS = ["Java", "Python", "React", "Node", "AWS", "Azure", "GCP",
          "Data Eng", "ML/AI", "DevOps", "Salesforce", "SAP", "Oracle",
          "Mainframe", "Mobile", "QA"]
RATINGS = ["Top Talent", "Exceeds", "Meets", "Needs Improvement"]
RATING_WEIGHTS = [10, 35, 45, 10]

CLIENTS = ["Acme Corp", "Globex", "Initech", "Umbrella", "Hooli",
           "Stark Industries", "Wayne Enterprises", "Cyberdyne",
           "Tyrell", "Pied Piper", "Massive Dynamic", "Soylent"]

FIRST_NAMES = ["Aarav", "Vivaan", "Aditya", "Vihaan", "Arjun", "Sai",
               "Krishna", "Ishaan", "Shaurya", "Atharva", "Reyansh",
               "Ayaan", "Kabir", "Arnav", "Rudra", "Rohan", "Karthik",
               "Rahul", "Aanya", "Diya", "Saanya", "Aadhya", "Pari",
               "Anika", "Riya", "Myra", "Sara", "Ananya", "Avni",
               "Priya", "Ishita", "Kavya", "Meera", "Nisha", "Pooja",
               "Ritika", "Sneha", "Tara", "Uma", "Vidya"]
LAST_NAMES  = ["Sharma", "Verma", "Iyer", "Reddy", "Patel", "Khan",
               "Singh", "Kumar", "Gupta", "Mehta", "Joshi", "Pillai",
               "Nair", "Rao", "Das", "Bose", "Mukherjee", "Chatterjee",
               "Banerjee", "Pandey", "Mishra", "Tiwari", "Shah",
               "Agarwal", "Bhatia", "Chopra"]

# Cost-head mapping; matches the P&L structure in Cost View sheet
DEPARTMENTS = {
    "Delivery":   "Cost of Delivery",
    "Bench":      "Cost of Delivery",
    "Trainee":    "Cost of Delivery",
    "Management": "Cost of Delivery",
    "Sales":      "Sales & Marketing",
    "Marketing":  "Sales & Marketing",
    "Leadership": "G&A",
    "HR":         "G&A",
    "Finance":    "G&A",
    "QMG":        "G&A",
    "Admin":      "G&A",
    "Legal":      "G&A",
    "IT":         "G&A",
    "R&D":        "R&D",
}

# Categorical target distribution at Apr'25 (sums to 555)
# Derived to match source: funnel 100/90/84/79/75 and Graph-inputs mix
TARGET = {
    "Sales & Support": 51,   # 9% (S&M + portion of G&A roles)
    "Long Leave":       4,
    "Bench":           16,
    "Trainee":         18,   # Bench + Trainee = 34 → drops "Allocated" to 84%
    "Management":      28,   # DH/PH/NBL/Buffer
    "Unbilled":        22,
    "Billed":         416,
}
assert sum(TARGET.values()) == 555, sum(TARGET.values())

# 13-month trend, taken directly from the Graph inputs sheet
MONTHLY_TREND = [
    {"period": "Apr'24", "hc": 453, "hc_util": 0.85, "cost_util": 0.51,
     "sales_support": 0.13, "bench": 0.10, "dh_ph_nbl_buf": 0.05,
     "unbilled": 0.03, "billed": 0.69},
    {"period": "May'24", "hc": 455, "hc_util": 0.84, "cost_util": 0.52,
     "sales_support": 0.13, "bench": 0.10, "dh_ph_nbl_buf": 0.05,
     "unbilled": 0.03, "billed": 0.69},
    {"period": "Jun'24", "hc": 464, "hc_util": 0.82, "cost_util": 0.55,
     "sales_support": 0.14, "bench": 0.05, "dh_ph_nbl_buf": 0.07,
     "unbilled": 0.03, "billed": 0.72},
    {"period": "Jul'24", "hc": 468, "hc_util": 0.86, "cost_util": 0.56,
     "sales_support": 0.14, "bench": 0.07, "dh_ph_nbl_buf": 0.05,
     "unbilled": 0.03, "billed": 0.71},
    {"period": "Aug'24", "hc": 476, "hc_util": 0.87, "cost_util": 0.52,
     "sales_support": 0.14, "bench": 0.04, "dh_ph_nbl_buf": 0.07,
     "unbilled": 0.04, "billed": 0.70},
    {"period": "Sep'24", "hc": 477, "hc_util": 0.81, "cost_util": 0.57,
     "sales_support": 0.14, "bench": 0.05, "dh_ph_nbl_buf": 0.07,
     "unbilled": 0.04, "billed": 0.70},
    {"period": "Oct'24", "hc": 486, "hc_util": 0.83, "cost_util": 0.57,
     "sales_support": 0.14, "bench": 0.06, "dh_ph_nbl_buf": 0.06,
     "unbilled": 0.04, "billed": 0.70},
    {"period": "Nov'24", "hc": 490, "hc_util": 0.83, "cost_util": 0.58,
     "sales_support": 0.14, "bench": 0.06, "dh_ph_nbl_buf": 0.06,
     "unbilled": 0.05, "billed": 0.69},
    {"period": "Dec'24", "hc": 500, "hc_util": 0.83, "cost_util": 0.59,
     "sales_support": 0.14, "bench": 0.10, "dh_ph_nbl_buf": 0.05,
     "unbilled": 0.05, "billed": 0.67},
    {"period": "Jan'25", "hc": 510, "hc_util": 0.83, "cost_util": 0.60,
     "sales_support": 0.13, "bench": 0.12, "dh_ph_nbl_buf": 0.06,
     "unbilled": 0.05, "billed": 0.63},
    {"period": "Feb'25", "hc": 515, "hc_util": 0.83, "cost_util": 0.60,
     "sales_support": 0.12, "bench": 0.13, "dh_ph_nbl_buf": 0.05,
     "unbilled": 0.05, "billed": 0.64},
    {"period": "Mar'25", "hc": 535, "hc_util": 0.82, "cost_util": 0.61,
     "sales_support": 0.13, "bench": 0.14, "dh_ph_nbl_buf": 0.05,
     "unbilled": 0.03, "billed": 0.65},
    {"period": "Apr'25", "hc": 555, "hc_util": 0.82, "cost_util": 0.62,
     "sales_support": 0.13, "bench": 0.11, "dh_ph_nbl_buf": 0.07,
     "unbilled": 0.03, "billed": 0.66},
]


def gen_projects():
    projects = []
    for i in range(28):
        client = random.choice(CLIENTS)
        ptype = random.choices(PROJECT_TYPES, weights=[60, 25, 10, 5])[0]
        projects.append({
            "project_id": f"P{1001 + i}",
            "name": f"{client} {random.choice(['Modernization', 'Migration', 'Platform', 'Analytics', 'Mobile', 'Portal', 'Ops'])}",
            "client": client,
            "type": ptype,
            "delivery_head": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            "project_head": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            "start_date": (AS_OF - timedelta(days=random.randint(60, 800))).isoformat(),
            "end_date":   (AS_OF + timedelta(days=random.randint(60, 540))).isoformat(),
        })
    # Internal "virtual" projects so trainees / bench tie back cleanly
    projects.append({"project_id": "INV_TRAINEE", "name": "Trainee Program",
                     "client": "Internal", "type": "Internal",
                     "delivery_head": "—", "project_head": "—",
                     "start_date": "2024-01-01", "end_date": "2026-12-31"})
    projects.append({"project_id": "INV_BENCH", "name": "Bench Pool",
                     "client": "Internal", "type": "Internal",
                     "delivery_head": "—", "project_head": "—",
                     "start_date": "2024-01-01", "end_date": "2026-12-31"})
    return projects


def random_skills():
    n = random.randint(2, 5)
    return random.sample(SKILLS, n)


def gen_employees(projects):
    billable_projects = [p for p in projects if not p["project_id"].startswith("INV_")]
    emps = []
    eid = 10001

    def add(n, category, dept, status):
        nonlocal eid
        for _ in range(n):
            jl = random.choices(JOB_LEVELS, weights=JL_WEIGHTS)[0]
            doj = AS_OF - timedelta(days=random.randint(60, 2400))
            ppc = PPC_BY_JL[jl] * random.uniform(0.92, 1.08)
            rate = RATE_BY_JL[jl] * random.uniform(0.88, 1.12)

            if category in ("Billed", "Unbilled", "Management"):
                proj = random.choice(billable_projects)
                start = AS_OF - timedelta(days=random.randint(20, 500))
            elif category == "Trainee":
                proj = {"project_id": "INV_TRAINEE", "name": "Trainee Program",
                        "client": "Internal", "type": "Internal"}
                start = doj
            elif category == "Bench":
                proj = {"project_id": "INV_BENCH", "name": "Bench Pool",
                        "client": "Internal", "type": "Internal"}
                start = AS_OF - timedelta(days=random.randint(7, 180))
            else:  # Sales & Support, Long Leave
                proj = {"project_id": "INV_BENCH", "name": "Internal",
                        "client": "Internal", "type": "Internal"}
                start = doj

            bench_days = (AS_OF - start).days if category == "Bench" else 0

            emps.append({
                "emp_id":      f"E{eid}",
                "first_name":  random.choice(FIRST_NAMES),
                "last_name":   random.choice(LAST_NAMES),
                "doj":         doj.isoformat(),
                "job_level":   jl,
                "location":    random.choice(LOCATIONS),
                "department":  dept,
                "category":    category,
                "status":      status,
                "rating_2024": random.choices(RATINGS, weights=RATING_WEIGHTS)[0],
                "rating_2023": random.choices(RATINGS, weights=RATING_WEIGHTS)[0],
                "skills":      random_skills(),
                "days_in_bench": bench_days,
                "ppc":         round(ppc, 0),
                "bill_rate":   round(rate, 0) if category == "Billed" else 0,
                "project_id":  proj["project_id"],
                "project_name": proj["name"],
                "client":      proj["client"],
                "project_type": proj["type"],
                "allocation_pct": (100 if category in ("Billed", "Unbilled") else
                                   50 if category == "Management" else 0),
                "dh_ph_commit": ("" if category != "Bench" else
                                 random.choice(["", "", "May'25", "Jun'25",
                                                "Jul'25", "Redeploy planned"])),
            })
            eid += 1

    # Billed: spread across delivery dept
    add(TARGET["Billed"],     "Billed",     "Delivery",   "Active")
    add(TARGET["Unbilled"],   "Unbilled",   "Delivery",   "Active")
    add(TARGET["Management"], "Management", "Management", "Active")
    add(TARGET["Bench"],      "Bench",      "Bench",      "Active")
    add(TARGET["Trainee"],    "Trainee",    "Trainee",    "Active")

    # Sales & Support split across S&M and G&A roles
    ss_split = [("Sales", 13), ("Marketing", 7), ("HR", 7), ("Finance", 6),
                ("Leadership", 5), ("QMG", 4), ("Admin", 4), ("Legal", 2),
                ("IT", 3)]
    assert sum(n for _, n in ss_split) == 51
    for dept, n in ss_split:
        add(n, "Sales & Support", dept, "Active")

    add(TARGET["Long Leave"], "Long Leave", "Delivery", "On Leave")

    return emps


def gen_funnel(emps):
    total = len(emps)
    s_and_s = sum(1 for e in emps if e["category"] == "Sales & Support")
    long_lv = sum(1 for e in emps if e["category"] == "Long Leave")
    delivery = total - s_and_s - long_lv
    bench   = sum(1 for e in emps if e["category"] == "Bench")
    trainee = sum(1 for e in emps if e["category"] == "Trainee")
    allocated = delivery - bench - trainee
    mgmt = sum(1 for e in emps if e["category"] == "Management")
    productive = allocated - mgmt
    unbilled = sum(1 for e in emps if e["category"] == "Unbilled")
    billed = productive - unbilled
    return [
        {"stage": "All Employees",      "count": total,      "pct": 1.0},
        {"stage": "Delivery Employees", "count": delivery,   "pct": delivery / total},
        {"stage": "Account Allocated",  "count": allocated,  "pct": allocated / total},
        {"stage": "Productive",         "count": productive, "pct": productive / total},
        {"stage": "Billed in Accounts", "count": billed,     "pct": billed / total},
    ]


def gen_allocation_matrix(funnel, monthly_trend):
    stages = ["All Employees", "(-) Support/Sales", "Delivery Employees",
              "(-) Bench", "Account Allocated", "(-) DH/PH/NBL/Buffer",
              "Productive", "(-) Unbilled", "Billed in Accounts"]
    # counts per col
    total = funnel[0]["count"]
    s_s   = total - funnel[1]["count"]
    delivery = funnel[1]["count"]
    bench = delivery - funnel[2]["count"]
    allocated = funnel[2]["count"]
    mgmt = allocated - funnel[3]["count"]
    productive = funnel[3]["count"]
    unbilled = productive - funnel[4]["count"]
    billed = funnel[4]["count"]
    counts = [total, s_s, delivery, bench, allocated, mgmt, productive,
              unbilled, billed]
    pcts = [c / total for c in counts]
    # Synthetic Plan + variance + WoW/MoM
    plan = [1.0, 0.10, 0.90, 0.06, 0.84, 0.05, 0.79, 0.04, 0.75]
    # current actuals match funnel; modest gaps
    actual = pcts
    gap = [a - p for a, p in zip(actual, plan)]
    wow = [random.uniform(-0.01, 0.01) for _ in stages]
    mom = [random.uniform(-0.02, 0.02) for _ in stages]
    return {
        "stages": stages,
        "rows": [
            {"label": "As on date (#)",   "values": counts, "fmt": "int"},
            {"label": "As on date (%)",   "values": pcts,   "fmt": "pct"},
            {"label": "W-o-W Change",     "values": wow,    "fmt": "pp"},
            {"label": "M-o-M Change",     "values": mom,    "fmt": "pp"},
            {"label": "Plan",             "values": plan,   "fmt": "pct"},
            {"label": "Plan vs Actual",   "values": gap,    "fmt": "pp"},
        ],
    }


def gen_cost_hc_matrix(emps, monthly_trend):
    stages = ["All Employees", "(-) Support/Sales", "Delivery Employees",
              "(-) Bench", "Account Allocated", "(-) DH/PH/NBL/Buffer",
              "Productive", "(-) Unbilled", "Billed in Accounts"]
    def hc(cats):
        return sum(1 for e in emps if e["category"] in cats)
    def cost(cats):
        return sum(e["ppc"] for e in emps if e["category"] in cats)
    def rev(cats):
        # revenue ~ bill_rate for billed only
        return sum(e["bill_rate"] for e in emps if e["category"] in cats)

    cats_total      = set(e["category"] for e in emps)
    cats_delivery   = cats_total - {"Sales & Support", "Long Leave"}
    cats_allocated  = cats_delivery - {"Bench", "Trainee"}
    cats_productive = cats_allocated - {"Management"}
    cats_billed     = {"Billed"}

    counts = [
        hc(cats_total), hc({"Sales & Support"}), hc(cats_delivery),
        hc({"Bench"}) + hc({"Trainee"}), hc(cats_allocated),
        hc({"Management"}), hc(cats_productive),
        hc({"Unbilled"}), hc(cats_billed),
    ]
    qtd_cost = [cost(cats_total) * 3, cost({"Sales & Support"}) * 3,
                cost(cats_delivery) * 3,
                (cost({"Bench"}) + cost({"Trainee"})) * 3,
                cost(cats_allocated) * 3, cost({"Management"}) * 3,
                cost(cats_productive) * 3, cost({"Unbilled"}) * 3,
                cost(cats_billed) * 3]
    qtd_rev = [rev(cats_total) * 3, 0, rev(cats_delivery) * 3, 0,
               rev(cats_allocated) * 3, 0, rev(cats_productive) * 3, 0,
               rev(cats_billed) * 3]
    hc_util = [c / counts[0] for c in counts]
    cost_util = [(r / c) if c else 0 for r, c in zip(qtd_rev, qtd_cost)]
    return {
        "stages": stages,
        "rows": [
            {"label": "Headcount (#)",     "values": counts,    "fmt": "int"},
            {"label": "HC Utilization (%)","values": hc_util,   "fmt": "pct"},
            {"label": "M-o-M Δ",            "values": [random.uniform(-0.02, 0.02) for _ in stages], "fmt": "pp"},
            {"label": "QTD Cost ($)",       "values": qtd_cost, "fmt": "money"},
            {"label": "QTD Revenue ($)",    "values": qtd_rev,  "fmt": "money"},
            {"label": "Cost Utilization (%)","values": cost_util,"fmt": "pct"},
            {"label": "M-o-M Δ",            "values": [random.uniform(-0.02, 0.02) for _ in stages], "fmt": "pp"},
        ],
    }


def gen_cost_pl(emps, monthly_trend):
    """P&L lines mirroring the Cost View sheet."""
    # Compute monthly cost + revenue current
    by_dept_salary = {}
    by_dept_nonsalary = {}
    for e in emps:
        by_dept_salary[e["department"]] = by_dept_salary.get(e["department"], 0) + e["ppc"]
    # Non-salary buckets (synthetic but proportional)
    monthly_revenue = sum(e["bill_rate"] for e in emps if e["category"] == "Billed")

    lines = []
    def add(group, sub, sal_amt=0, nonsal_amt=0):
        lines.append({"group": group, "sub": sub,
                      "salary": round(sal_amt, 0),
                      "non_salary": round(nonsal_amt, 0)})

    # Cost of Delivery
    add("Cost of Delivery", "Delivery",   by_dept_salary.get("Delivery", 0))
    add("Cost of Delivery", "Bench",      by_dept_salary.get("Bench", 0))
    add("Cost of Delivery", "Trainee",    by_dept_salary.get("Trainee", 0))
    add("Cost of Delivery", "Management", by_dept_salary.get("Management", 0))

    # Sales & Marketing
    add("Sales & Marketing", "Sales",     by_dept_salary.get("Sales", 0),
        by_dept_salary.get("Sales", 0) * 0.40)
    add("Sales & Marketing", "Marketing", by_dept_salary.get("Marketing", 0),
        by_dept_salary.get("Marketing", 0) * 0.60)

    # G&A
    add("G&A", "Leadership", by_dept_salary.get("Leadership", 0),
        by_dept_salary.get("Leadership", 0) * 0.15)
    add("G&A", "HR",         by_dept_salary.get("HR", 0),
        by_dept_salary.get("HR", 0) * 0.20)
    add("G&A", "Finance",    by_dept_salary.get("Finance", 0),
        by_dept_salary.get("Finance", 0) * 0.20)
    add("G&A", "QMG",        by_dept_salary.get("QMG", 0),
        by_dept_salary.get("QMG", 0) * 0.10)
    add("G&A", "Admin",      by_dept_salary.get("Admin", 0),
        by_dept_salary.get("Admin", 0) * 0.30)
    add("G&A", "Legal",      by_dept_salary.get("Legal", 0),
        by_dept_salary.get("Legal", 0) * 0.40)
    add("G&A", "IT",         by_dept_salary.get("IT", 0),
        by_dept_salary.get("IT", 0) * 0.50)
    add("G&A", "Facilities", 0, monthly_revenue * 0.025)
    add("G&A", "Rent",       0, monthly_revenue * 0.035)
    add("G&A", "CSR",        0, monthly_revenue * 0.010)
    add("G&A", "GST/Tax",    0, monthly_revenue * 0.030)

    # R&D
    add("R&D", "R&D", by_dept_salary.get("R&D", 0),
        by_dept_salary.get("R&D", 0) * 0.20)

    add("Travel & Expenses", "Travel & Expenses", 0, monthly_revenue * 0.018)

    total_sal = sum(l["salary"] for l in lines)
    total_non = sum(l["non_salary"] for l in lines)
    total = total_sal + total_non
    ebitda = monthly_revenue - total
    return {
        "lines": lines,
        "totals": {
            "salary": total_sal, "non_salary": total_non, "total": total,
            "revenue": round(monthly_revenue, 0),
            "ebitda": round(ebitda, 0),
            "ebitda_pct": round(ebitda / monthly_revenue, 4) if monthly_revenue else 0,
        },
    }


def gen_cost_trend(monthly_trend, current_total_cost, current_revenue):
    """Synthetic 13-month cost line breakdown."""
    series = []
    for i, m in enumerate(monthly_trend):
        scale = m["hc"] / monthly_trend[-1]["hc"]
        # cost utilization in source = revenue / cost; reverse to get cost from revenue
        revenue = current_revenue * scale * random.uniform(0.94, 1.06)
        total_cost = revenue / m["cost_util"]
        delivery = total_cost * 0.62
        sm = total_cost * 0.08
        ga = total_cost * 0.22
        rd = total_cost * 0.03
        travel = total_cost * 0.05
        series.append({
            "period": m["period"],
            "revenue": round(revenue, 0),
            "delivery": round(delivery, 0),
            "sm": round(sm, 0),
            "ga": round(ga, 0),
            "rd": round(rd, 0),
            "travel": round(travel, 0),
            "total_cost": round(total_cost, 0),
            "ebitda": round(revenue - total_cost, 0),
            "ebitda_pct": round((revenue - total_cost) / revenue, 4),
        })
    return series


def gen_dept_heatmap(monthly_trend):
    depts = ["Delivery", "Sales", "Marketing", "HR", "Finance", "IT",
             "Leadership", "R&D"]
    base_pct = {"Delivery": 0.55, "Sales": 0.08, "Marketing": 0.04,
                "HR": 0.04, "Finance": 0.04, "IT": 0.05,
                "Leadership": 0.03, "R&D": 0.04}
    grid = []
    for d in depts:
        row = {"dept": d, "values": []}
        for m in monthly_trend:
            row["values"].append(round(base_pct[d] * random.uniform(0.85, 1.15), 4))
        grid.append(row)
    return grid


def gen_insights(funnel, monthly_trend, emps):
    bench_emps = [e for e in emps if e["category"] == "Bench"]
    aging_90 = sum(1 for e in bench_emps if e["days_in_bench"] > 90)
    bench_now = monthly_trend[-1]["bench"]
    bench_3mo = monthly_trend[-4]["bench"]
    bench_delta_pp = round((bench_now - bench_3mo) * 100, 1)
    cost_util_now = monthly_trend[-1]["cost_util"]
    cost_util_yoy = monthly_trend[0]["cost_util"]
    bench_cost = sum(e["ppc"] for e in bench_emps)

    direction = "up" if bench_delta_pp > 0 else "down" if bench_delta_pp < 0 else "flat"
    severity  = "danger" if bench_delta_pp > 0 else "warning"
    return [
        {"kind": severity,
         "text": f"Bench {direction} {abs(bench_delta_pp):.1f} pp QoQ "
                 f"({int(bench_3mo*100)}% → {int(bench_now*100)}%) — "
                 f"{len(bench_emps)} employees, est. ${bench_cost:,.0f}/mo burn"},
        {"kind": "warning",
         "text": f"{aging_90} employees in bench >90 days — "
                 f"flag to RMG for forced redeployment review"},
        {"kind": "info",
         "text": f"Cost utilization improved {int((cost_util_now - cost_util_yoy) * 100):+d} pp YoY "
                 f"({int(cost_util_yoy*100)}% → {int(cost_util_now*100)}%)"},
        {"kind": "warning",
         "text": "Plan vs Actual gap of -3 pp on 'Billed in Accounts' — "
                 "DH commits required on 22 unbilled resources"},
    ]


def main():
    projects = gen_projects()
    emps = gen_employees(projects)
    funnel = gen_funnel(emps)
    alloc_matrix = gen_allocation_matrix(funnel, MONTHLY_TREND)
    cost_hc_matrix = gen_cost_hc_matrix(emps, MONTHLY_TREND)
    cost_pl = gen_cost_pl(emps, MONTHLY_TREND)
    cost_trend = gen_cost_trend(MONTHLY_TREND, cost_pl["totals"]["total"],
                                cost_pl["totals"]["revenue"])
    dept_heatmap = gen_dept_heatmap(MONTHLY_TREND)
    insights = gen_insights(funnel, MONTHLY_TREND, emps)

    # Headcount distribution for donut toggles
    def dist(key):
        out = {}
        for e in emps:
            out[e[key]] = out.get(e[key], 0) + 1
        return [{"label": k, "value": v} for k, v in sorted(out.items())]

    data = {
        "as_of_date":        AS_OF.isoformat(),
        "kpis": {
            "headcount":       len(emps),
            "hc_util":         MONTHLY_TREND[-1]["hc_util"],
            "cost_util":       MONTHLY_TREND[-1]["cost_util"],
            "ebitda_pct":      cost_pl["totals"]["ebitda_pct"],
            "bench_pct":       MONTHLY_TREND[-1]["bench"],
            "monthly_cost":    cost_pl["totals"]["total"],
            "monthly_revenue": cost_pl["totals"]["revenue"],
        },
        "deltas": {
            "headcount_pp":  round((MONTHLY_TREND[-1]["hc"] - MONTHLY_TREND[-2]["hc"]) / MONTHLY_TREND[-2]["hc"], 4),
            "hc_util_pp":    round(MONTHLY_TREND[-1]["hc_util"] - MONTHLY_TREND[-2]["hc_util"], 4),
            "cost_util_pp":  round(MONTHLY_TREND[-1]["cost_util"] - MONTHLY_TREND[-2]["cost_util"], 4),
            "bench_pp":      round(MONTHLY_TREND[-1]["bench"] - MONTHLY_TREND[-2]["bench"], 4),
        },
        "funnel":           funnel,
        "monthly_trend":    MONTHLY_TREND,
        "allocation_matrix": alloc_matrix,
        "cost_hc_matrix":   cost_hc_matrix,
        "cost_pl":          cost_pl,
        "cost_trend":       cost_trend,
        "dept_heatmap":     dept_heatmap,
        "insights":         insights,
        "distributions": {
            "department": dist("department"),
            "job_level":  dist("job_level"),
            "location":   dist("location"),
        },
        "employees": [
            {k: e[k] for k in ("emp_id", "first_name", "last_name", "doj",
                               "job_level", "location", "department",
                               "category", "status", "rating_2024",
                               "skills", "days_in_bench", "ppc",
                               "bill_rate", "project_name", "client",
                               "dh_ph_commit")}
            for e in emps
        ],
        "projects": projects,
    }

    out_path = "data.js"
    with open(out_path, "w") as f:
        f.write("window.DASHBOARD_DATA = ")
        json.dump(data, f, separators=(",", ":"))
        f.write(";\n")
    print(f"Wrote {out_path}: {len(emps)} employees, "
          f"{len(projects)} projects, "
          f"{len(MONTHLY_TREND)} months trend")


if __name__ == "__main__":
    main()
