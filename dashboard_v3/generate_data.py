#!/usr/bin/env python3
"""
People Analytics v3 — Synthetic data generator.

Extends v2 with:
- Per-employee `active_from_idx` (month index), so monthly HC trend can
  cascade from any filter (dept/location/category/project/skills/etc.)
- Richer employee fields: DRC, hire date (DOH), 2023 rating, Apr'25 hour
  split, billable utilization %, remarks
- Attrition events: joiners & leavers per month per department
- Project ledger: budget hours, billed hours, cost, revenue, margin, RAG
- Skills supply: per-skill headcount split by category
- Tenure buckets, bench aging cohorts, JL pyramid current vs prior year

Aggregate anchors come from the Graph inputs sheet in the source .ods.
"""
import json
import random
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

TARGET = {
    "Sales & Support": 51,
    "Long Leave":       4,
    "Bench":           16,
    "Trainee":         18,
    "Management":      28,
    "Unbilled":        22,
    "Billed":         416,
}
assert sum(TARGET.values()) == 555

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

MONTH_END_DATES = [
    date(2024, 4, 30), date(2024, 5, 31), date(2024, 6, 30),
    date(2024, 7, 31), date(2024, 8, 31), date(2024, 9, 30),
    date(2024, 10, 31), date(2024, 11, 30), date(2024, 12, 31),
    date(2025, 1, 31), date(2025, 2, 28), date(2025, 3, 31),
    date(2025, 4, 30),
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
    return random.sample(SKILLS, random.randint(2, 5))


def doj_for_active_from(active_from_idx):
    if active_from_idx == 0:
        # range covers <1y up to 12y so all tenure buckets populate
        return AS_OF - timedelta(days=random.randint(120, 4400))
    target_end = MONTH_END_DATES[active_from_idx]
    prev_end = MONTH_END_DATES[active_from_idx - 1]
    return prev_end + timedelta(days=random.randint(1, (target_end - prev_end).days))


def gen_employees(projects):
    billable_projects = [p for p in projects if not p["project_id"].startswith("INV_")]
    target_hc = [m["hc"] for m in MONTHLY_TREND]
    joiners = [target_hc[0]] + [max(0, target_hc[i] - target_hc[i-1]) for i in range(1, 13)]
    deficit = target_hc[-1] - sum(joiners)
    if deficit:
        joiners[0] += deficit

    slots = []
    for idx, n in enumerate(joiners):
        slots.extend([idx] * n)
    random.shuffle(slots)

    emps = []
    eid = 10001
    cur = 0

    def add(n, category, dept, status):
        nonlocal eid, cur
        for _ in range(n):
            active_from_idx = slots[cur]; cur += 1
            jl = random.choices(JOB_LEVELS, weights=JL_WEIGHTS)[0]
            doj = doj_for_active_from(active_from_idx)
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
                start = AS_OF - timedelta(days=random.randint(7, 240))
            else:
                proj = {"project_id": "INV_BENCH", "name": "Internal",
                        "client": "Internal", "type": "Internal"}
                start = doj

            bench_days = (AS_OF - start).days if category == "Bench" else 0

            total_hrs = 168
            if category == "Billed":
                deliv = random.randint(140, 168); doh = 0; poh = 0
                bench = 0; sup = total_hrs - deliv; leave = 0
            elif category == "Unbilled":
                deliv = random.randint(80, 130); doh = random.randint(10, 30); poh = 0
                bench = 0; sup = max(0, total_hrs - deliv - doh); leave = 0
            elif category == "Management":
                deliv = 0; doh = random.randint(60, 120); poh = random.randint(40, 80)
                bench = 0; sup = max(0, total_hrs - doh - poh); leave = 0
            elif category == "Bench":
                deliv = 0; doh = 0; poh = 0
                bench = random.randint(120, 168); sup = total_hrs - bench; leave = 0
            elif category == "Trainee":
                deliv = 0; doh = 0; poh = total_hrs; bench = 0; sup = 0; leave = 0
            elif category == "Long Leave":
                deliv = 0; doh = 0; poh = 0; bench = 0; sup = 0; leave = total_hrs
            else:
                deliv = 0; doh = 0; poh = 0; bench = 0; sup = total_hrs; leave = 0

            billable_util_pct = round(deliv / total_hrs, 3) if total_hrs else 0
            drc = round(ppc / 22, 2)

            emps.append({
                "emp_id":      f"E{eid}",
                "first_name":  random.choice(FIRST_NAMES),
                "last_name":   random.choice(LAST_NAMES),
                "doj":         doj.isoformat(),
                "doh":         (doj + timedelta(days=random.randint(7, 45))).isoformat(),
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
                "drc":         drc,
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
                "active_from_idx": active_from_idx,
                "hours_apr25": {
                    "delivery": deliv, "doh": doh, "poh": poh,
                    "bench": bench, "support": sup, "leave": leave,
                    "total": total_hrs,
                },
                "billable_util_pct": billable_util_pct,
                "remarks": ("Bench >90 days" if bench_days > 90 else
                            "Bench 60-90 days" if bench_days > 60 else
                            "Bench 30-60 days" if bench_days > 30 else ""),
            })
            eid += 1

    add(TARGET["Billed"],     "Billed",     "Delivery",   "Active")
    add(TARGET["Unbilled"],   "Unbilled",   "Delivery",   "Active")
    add(TARGET["Management"], "Management", "Management", "Active")
    add(TARGET["Bench"],      "Bench",      "Bench",      "Active")
    add(TARGET["Trainee"],    "Trainee",    "Trainee",    "Active")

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


def gen_allocation_matrix(funnel):
    stages = ["All Employees", "(-) Support/Sales", "Delivery Employees",
              "(-) Bench", "Account Allocated", "(-) DH/PH/NBL/Buffer",
              "Productive", "(-) Unbilled", "Billed in Accounts"]
    total = funnel[0]["count"]
    s_s   = total - funnel[1]["count"]
    delivery = funnel[1]["count"]
    bench = delivery - funnel[2]["count"]
    allocated = funnel[2]["count"]
    mgmt = allocated - funnel[3]["count"]
    productive = funnel[3]["count"]
    unbilled = productive - funnel[4]["count"]
    billed = funnel[4]["count"]
    counts = [total, s_s, delivery, bench, allocated, mgmt, productive, unbilled, billed]
    pcts = [c / total for c in counts]
    plan = [1.0, 0.10, 0.90, 0.06, 0.84, 0.05, 0.79, 0.04, 0.75]
    gap = [a - p for a, p in zip(pcts, plan)]
    return {
        "stages": stages,
        "rows": [
            {"label": "As on date (#)", "values": counts, "fmt": "int"},
            {"label": "As on date (%)", "values": pcts,   "fmt": "pct"},
            {"label": "W-o-W Change",   "values": [random.uniform(-0.01, 0.01) for _ in stages], "fmt": "pp"},
            {"label": "M-o-M Change",   "values": [random.uniform(-0.02, 0.02) for _ in stages], "fmt": "pp"},
            {"label": "Plan",           "values": plan,   "fmt": "pct"},
            {"label": "Plan vs Actual", "values": gap,    "fmt": "pp"},
        ],
    }


def gen_cost_hc_matrix(emps):
    stages = ["All Employees", "(-) Support/Sales", "Delivery Employees",
              "(-) Bench", "Account Allocated", "(-) DH/PH/NBL/Buffer",
              "Productive", "(-) Unbilled", "Billed in Accounts"]
    def hc(cats):  return sum(1 for e in emps if e["category"] in cats)
    def cost(cats):return sum(e["ppc"] for e in emps if e["category"] in cats)
    def rev(cats): return sum(e["bill_rate"] for e in emps if e["category"] in cats)
    cats_total      = set(e["category"] for e in emps)
    cats_delivery   = cats_total - {"Sales & Support", "Long Leave"}
    cats_allocated  = cats_delivery - {"Bench", "Trainee"}
    cats_productive = cats_allocated - {"Management"}
    counts = [hc(cats_total), hc({"Sales & Support"}), hc(cats_delivery),
              hc({"Bench"}) + hc({"Trainee"}), hc(cats_allocated),
              hc({"Management"}), hc(cats_productive), hc({"Unbilled"}), hc({"Billed"})]
    qtd_cost = [cost(cats_total) * 3, cost({"Sales & Support"}) * 3, cost(cats_delivery) * 3,
                (cost({"Bench"}) + cost({"Trainee"})) * 3, cost(cats_allocated) * 3,
                cost({"Management"}) * 3, cost(cats_productive) * 3,
                cost({"Unbilled"}) * 3, cost({"Billed"}) * 3]
    qtd_rev = [rev(cats_total) * 3, 0, rev(cats_delivery) * 3, 0,
               rev(cats_allocated) * 3, 0, rev(cats_productive) * 3, 0, rev({"Billed"}) * 3]
    hc_util = [c / counts[0] for c in counts]
    cost_util = [(r / c) if c else 0 for r, c in zip(qtd_rev, qtd_cost)]
    return {
        "stages": stages,
        "rows": [
            {"label": "Headcount (#)",       "values": counts,    "fmt": "int"},
            {"label": "HC Utilization (%)",  "values": hc_util,   "fmt": "pct"},
            {"label": "QTD Cost ($)",        "values": qtd_cost,  "fmt": "money"},
            {"label": "QTD Revenue ($)",     "values": qtd_rev,   "fmt": "money"},
            {"label": "Cost Utilization (%)","values": cost_util, "fmt": "pct"},
        ],
    }


def gen_cost_pl(emps):
    by_dept_salary = {}
    for e in emps:
        by_dept_salary[e["department"]] = by_dept_salary.get(e["department"], 0) + e["ppc"]
    monthly_revenue = sum(e["bill_rate"] for e in emps if e["category"] == "Billed")
    lines = []
    def add(group, sub, sal_amt=0, nonsal_amt=0):
        lines.append({"group": group, "sub": sub,
                      "salary": round(sal_amt, 0),
                      "non_salary": round(nonsal_amt, 0)})

    add("Cost of Delivery", "Delivery",   by_dept_salary.get("Delivery", 0))
    add("Cost of Delivery", "Bench",      by_dept_salary.get("Bench", 0))
    add("Cost of Delivery", "Trainee",    by_dept_salary.get("Trainee", 0))
    add("Cost of Delivery", "Management", by_dept_salary.get("Management", 0))
    add("Sales & Marketing", "Sales",     by_dept_salary.get("Sales", 0),
        by_dept_salary.get("Sales", 0) * 0.40)
    add("Sales & Marketing", "Marketing", by_dept_salary.get("Marketing", 0),
        by_dept_salary.get("Marketing", 0) * 0.60)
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


def gen_cost_trend(current_revenue):
    series = []
    for m in MONTHLY_TREND:
        scale = m["hc"] / MONTHLY_TREND[-1]["hc"]
        revenue = current_revenue * scale * random.uniform(0.94, 1.06)
        total_cost = revenue / m["cost_util"]
        series.append({
            "period": m["period"],
            "revenue": round(revenue, 0),
            "delivery": round(total_cost * 0.62, 0),
            "sm":       round(total_cost * 0.08, 0),
            "ga":       round(total_cost * 0.22, 0),
            "rd":       round(total_cost * 0.03, 0),
            "travel":   round(total_cost * 0.05, 0),
            "total_cost": round(total_cost, 0),
            "ebitda":   round(revenue - total_cost, 0),
            "ebitda_pct": round((revenue - total_cost) / revenue, 4),
        })
    return series


def gen_dept_heatmap():
    depts = ["Delivery", "Sales", "Marketing", "HR", "Finance", "IT", "Leadership", "R&D"]
    base_pct = {"Delivery": 0.55, "Sales": 0.08, "Marketing": 0.04,
                "HR": 0.04, "Finance": 0.04, "IT": 0.05,
                "Leadership": 0.03, "R&D": 0.04}
    return [{"dept": d,
             "values": [round(base_pct[d] * random.uniform(0.85, 1.15), 4) for _ in MONTHLY_TREND]}
            for d in depts]


# v3 modules

def gen_attrition(emps):
    periods = [m["period"] for m in MONTHLY_TREND]
    depts = sorted({e["department"] for e in emps})
    joiners = []
    for i, p in enumerate(periods):
        row = {"period": p, "by_dept": {}}
        for d in depts:
            row["by_dept"][d] = sum(1 for e in emps if e["active_from_idx"] == i and e["department"] == d)
        row["total"] = sum(row["by_dept"].values())
        joiners.append(row)
    leavers = []
    running_hc = MONTHLY_TREND[0]["hc"]
    for i, m in enumerate(MONTHLY_TREND):
        rate = random.uniform(0.008, 0.022)
        n = max(0, int(round(running_hc * rate)))
        row = {"period": m["period"], "by_dept": {}}
        dept_w = {d: sum(1 for e in emps if e["department"] == d) for d in depts}
        total_w = sum(dept_w.values()) or 1
        remaining = n
        for d in depts:
            share = round(n * dept_w[d] / total_w)
            row["by_dept"][d] = share
            remaining -= share
        if remaining and depts:
            big = max(depts, key=lambda d: dept_w[d])
            row["by_dept"][big] = max(0, row["by_dept"][big] + remaining)
        row["total"] = sum(row["by_dept"].values())
        leavers.append(row)
        running_hc += joiners[i]["total"] - row["total"]
    total_leavers = sum(r["total"] for r in leavers)
    avg_hc = sum(m["hc"] for m in MONTHLY_TREND) / len(MONTHLY_TREND)
    return {
        "periods": periods,
        "joiners": joiners,
        "leavers": leavers,
        "annualized_rate": round(total_leavers / avg_hc, 4) if avg_hc else 0,
        "ytd_joiners": sum(r["total"] for r in joiners),
        "ytd_leavers": total_leavers,
        "net_change": MONTHLY_TREND[-1]["hc"] - MONTHLY_TREND[0]["hc"],
    }


def gen_tenure_buckets(emps):
    buckets = [("<1y", 0, 1), ("1-3y", 1, 3), ("3-5y", 3, 5), ("5-10y", 5, 10), ("10y+", 10, 99)]
    out = []
    for label, lo, hi in buckets:
        n = 0
        for e in emps:
            yrs = (AS_OF - date.fromisoformat(e["doj"])).days / 365.25
            if lo <= yrs < hi: n += 1
        out.append({"label": label, "value": n})
    return out


def gen_bench_aging(emps):
    buckets = [("0-30d", 0, 30), ("30-60d", 30, 60), ("60-90d", 60, 90),
               ("90-180d", 90, 180), ("180d+", 180, 9999)]
    bench = [e for e in emps if e["category"] == "Bench"]
    out = []
    for label, lo, hi in buckets:
        bucket = [e for e in bench if lo <= e["days_in_bench"] < hi]
        out.append({
            "label": label,
            "value": len(bucket),
            "monthly_cost": round(sum(e["ppc"] for e in bucket), 0),
        })
    return out


def gen_skills_supply(emps):
    out = {}
    for e in emps:
        for sk in e["skills"]:
            o = out.setdefault(sk, {"total": 0, "billed": 0, "unbilled": 0,
                                    "bench": 0, "trainee": 0,
                                    "monthly_cost_bench": 0})
            o["total"] += 1
            if e["category"] == "Billed":   o["billed"]   += 1
            elif e["category"] == "Unbilled":o["unbilled"]+= 1
            elif e["category"] == "Bench":  o["bench"]    += 1
            elif e["category"] == "Trainee":o["trainee"]  += 1
            if e["category"] == "Bench":
                o["monthly_cost_bench"] += e["ppc"]
    rows = []
    for sk, o in out.items():
        rows.append({"skill": sk, **o,
                     "bench_pct": round(o["bench"] / o["total"], 3) if o["total"] else 0,
                     "monthly_cost_bench": round(o["monthly_cost_bench"], 0)})
    rows.sort(key=lambda r: r["total"], reverse=True)
    return rows


def gen_project_ledger(emps, projects):
    by_proj = {}
    for e in emps:
        pid = e["project_id"]
        bucket = by_proj.setdefault(pid, {"emps": [], "billed": 0, "unbilled": 0,
                                          "management": 0, "bench": 0, "trainee": 0})
        bucket["emps"].append(e)
        if e["category"] == "Billed": bucket["billed"] += 1
        elif e["category"] == "Unbilled": bucket["unbilled"] += 1
        elif e["category"] == "Management": bucket["management"] += 1
        elif e["category"] == "Bench": bucket["bench"] += 1
        elif e["category"] == "Trainee": bucket["trainee"] += 1
    rows = []
    for p in projects:
        b = by_proj.get(p["project_id"])
        if not b or p["project_id"].startswith("INV_"): continue
        gross_rev = sum(e["bill_rate"] for e in b["emps"] if e["category"] == "Billed")
        # realization factor — bills don't fully convert (holidays, partial allocation,
        # FP overruns, scope discounts). T&M ~0.82-0.92, FP 0.55-0.85, Pilot 0.50-0.75.
        if p["type"] == "T&M":          realization = random.uniform(0.82, 0.94)
        elif p["type"] == "Fixed Price":realization = random.uniform(0.55, 0.88)
        elif p["type"] == "Pilot":      realization = random.uniform(0.50, 0.78)
        else:                            realization = random.uniform(0.40, 0.70)
        revenue = gross_rev * realization
        # project-level overhead (licenses, infra, travel attribution)
        overhead = revenue * random.uniform(0.05, 0.15) if gross_rev else 0
        cost    = sum(e["ppc"] for e in b["emps"]) + overhead
        margin  = revenue - cost
        margin_pct = (margin / revenue) if revenue else 0
        plan_cost = revenue * 0.78 if revenue else 0
        variance = cost - plan_cost
        if margin_pct >= 0.18: rag = "G"
        elif margin_pct >= 0.08: rag = "A"
        else: rag = "R"
        rows.append({
            "project_id": p["project_id"], "name": p["name"], "client": p["client"],
            "type": p["type"], "delivery_head": p["delivery_head"],
            "headcount": len(b["emps"]),
            "billed": b["billed"], "unbilled": b["unbilled"],
            "management": b["management"], "bench": b["bench"],
            "monthly_revenue": round(revenue, 0),
            "monthly_cost": round(cost, 0),
            "monthly_margin": round(margin, 0),
            "margin_pct": round(margin_pct, 4),
            "plan_cost": round(plan_cost, 0),
            "variance": round(variance, 0),
            "rag": rag,
            "start_date": p["start_date"], "end_date": p["end_date"],
        })
    rows.sort(key=lambda r: r["monthly_revenue"], reverse=True)
    return rows


def gen_jl_pyramid(emps):
    cur = {jl: 0 for jl in JOB_LEVELS}
    for e in emps: cur[e["job_level"]] = cur.get(e["job_level"], 0) + 1
    skew = {"JL1": 1.1, "JL2": 1.05, "JL3": 1.0, "JL4": 0.95,
            "JL5": 0.9,  "JL6": 0.95, "JL7": 1.0}
    scale = 453 / 555
    prev = {jl: int(round(cur[jl] * scale * skew[jl])) for jl in JOB_LEVELS}
    return {"current":    [{"jl": jl, "count": cur[jl]}  for jl in JOB_LEVELS],
            "prior_year": [{"jl": jl, "count": prev[jl]} for jl in JOB_LEVELS]}


def gen_insights(emps, project_ledger, attrition):
    bench_emps = [e for e in emps if e["category"] == "Bench"]
    aging_90 = sum(1 for e in bench_emps if e["days_in_bench"] > 90)
    bench_now = MONTHLY_TREND[-1]["bench"]
    bench_3mo = MONTHLY_TREND[-4]["bench"]
    bench_delta_pp = round((bench_now - bench_3mo) * 100, 1)
    cost_util_now = MONTHLY_TREND[-1]["cost_util"]
    cost_util_yoy = MONTHLY_TREND[0]["cost_util"]
    bench_cost = sum(e["ppc"] for e in bench_emps)
    red_projects = [p for p in project_ledger if p["rag"] == "R"]
    direction = "up" if bench_delta_pp > 0 else "down" if bench_delta_pp < 0 else "flat"
    severity  = "danger" if bench_delta_pp > 0 else "warning"
    return [
        {"kind": severity,
         "text": f"Bench {direction} {abs(bench_delta_pp):.1f} pp QoQ "
                 f"({int(bench_3mo*100)}% → {int(bench_now*100)}%) — "
                 f"{len(bench_emps)} employees, est. ${bench_cost:,.0f}/mo burn"},
        {"kind": "warning",
         "text": f"{aging_90} employees in bench >90 days — "
                 f"RMG to flag for forced redeployment review"},
        {"kind": "info",
         "text": f"Cost utilization improved {int((cost_util_now - cost_util_yoy) * 100):+d} pp YoY "
                 f"({int(cost_util_yoy*100)}% → {int(cost_util_now*100)}%)"},
        {"kind": "danger" if red_projects else "info",
         "text": (f"{len(red_projects)} project{'s' if len(red_projects)!=1 else ''} in RED status "
                  f"(margin <10%) — combined ${sum(p['monthly_revenue'] for p in red_projects):,.0f}/mo revenue at risk"
                  if red_projects else "All projects at AMBER or GREEN margin status")},
        {"kind": "warning",
         "text": f"Annualized attrition trending at {attrition['annualized_rate']*100:.1f}% — "
                 f"{attrition['ytd_leavers']} exits LTM, net change {attrition['net_change']:+d} HC"},
    ]


def main():
    projects = gen_projects()
    emps = gen_employees(projects)
    funnel = gen_funnel(emps)
    alloc_matrix = gen_allocation_matrix(funnel)
    cost_hc_matrix = gen_cost_hc_matrix(emps)
    cost_pl = gen_cost_pl(emps)
    cost_trend = gen_cost_trend(cost_pl["totals"]["revenue"])
    dept_heatmap = gen_dept_heatmap()

    attrition = gen_attrition(emps)
    tenure = gen_tenure_buckets(emps)
    bench_aging = gen_bench_aging(emps)
    skills_supply = gen_skills_supply(emps)
    project_ledger = gen_project_ledger(emps, projects)
    jl_pyramid = gen_jl_pyramid(emps)
    insights = gen_insights(emps, project_ledger, attrition)

    def dist(key):
        out = {}
        for e in emps: out[e[key]] = out.get(e[key], 0) + 1
        return [{"label": k, "value": v} for k, v in sorted(out.items())]

    data = {
        "as_of_date":     AS_OF.isoformat(),
        "version":        "3.0",
        "kpis": {
            "headcount":       len(emps),
            "hc_util":         MONTHLY_TREND[-1]["hc_util"],
            "cost_util":       MONTHLY_TREND[-1]["cost_util"],
            "ebitda_pct":      cost_pl["totals"]["ebitda_pct"],
            "bench_pct":       MONTHLY_TREND[-1]["bench"],
            "monthly_cost":    cost_pl["totals"]["total"],
            "monthly_revenue": cost_pl["totals"]["revenue"],
            "attrition_rate":  attrition["annualized_rate"],
            "billed_count":    sum(1 for e in emps if e["category"] == "Billed"),
        },
        "deltas": {
            "headcount_pp":  round((MONTHLY_TREND[-1]["hc"] - MONTHLY_TREND[-2]["hc"]) / MONTHLY_TREND[-2]["hc"], 4),
            "hc_util_pp":    round(MONTHLY_TREND[-1]["hc_util"] - MONTHLY_TREND[-2]["hc_util"], 4),
            "cost_util_pp":  round(MONTHLY_TREND[-1]["cost_util"] - MONTHLY_TREND[-2]["cost_util"], 4),
            "bench_pp":      round(MONTHLY_TREND[-1]["bench"] - MONTHLY_TREND[-2]["bench"], 4),
        },
        "funnel":            funnel,
        "monthly_trend":     MONTHLY_TREND,
        "allocation_matrix": alloc_matrix,
        "cost_hc_matrix":    cost_hc_matrix,
        "cost_pl":           cost_pl,
        "cost_trend":        cost_trend,
        "dept_heatmap":      dept_heatmap,
        "insights":          insights,
        "attrition":         attrition,
        "tenure":            tenure,
        "bench_aging":       bench_aging,
        "skills_supply":     skills_supply,
        "project_ledger":    project_ledger,
        "jl_pyramid":        jl_pyramid,
        "distributions": {
            "department": dist("department"),
            "job_level":  dist("job_level"),
            "location":   dist("location"),
        },
        "employees": [
            {k: e[k] for k in ("emp_id", "first_name", "last_name", "doj", "doh",
                               "job_level", "location", "department",
                               "category", "status", "rating_2024", "rating_2023",
                               "skills", "days_in_bench", "ppc", "drc",
                               "bill_rate", "project_id", "project_name", "client",
                               "project_type", "dh_ph_commit", "active_from_idx",
                               "hours_apr25", "billable_util_pct", "remarks")}
            for e in emps
        ],
        "projects": projects,
    }

    with open("data.js", "w") as f:
        f.write("window.DASHBOARD_DATA = ")
        json.dump(data, f, separators=(",", ":"))
        f.write(";\n")
    print(f"v3 data: {len(emps)} emps, {len(projects)} projects, "
          f"{len(MONTHLY_TREND)} months, "
          f"{len(project_ledger)} project ledger rows, "
          f"{len(skills_supply)} skills")


if __name__ == "__main__":
    main()
