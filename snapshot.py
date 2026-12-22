"""Load and verify the aggregate-only snapshot. No database imports."""
import json
import math
from pathlib import Path
from filters import YEARS, MONTHS, STATES, combinations, scope_key

DATA = Path(__file__).with_name("public_dashboard_data.json")
TOP = {"schema_version", "source", "source_url", "data_license", "license_url",
       "exported_at_utc", "scopes"}
SCOPE = {"kpi", "trend", "categories", "top_states", "customer_metrics", "segments",
         "cohort", "operations"}
KPI = {"total_revenue","total_orders","unique_customers","delivered_orders",
       "average_order_value","delivery_completion_rate"}

def exact(obj, keys):
    if not isinstance(obj, dict) or set(obj) != keys:
        raise ValueError("Unexpected snapshot fields.")

def numeric(obj, keys, nullable=False):
    for key in keys:
        val = obj[key]
        if nullable and val is None:
            continue
        if isinstance(val, bool) or not isinstance(val, (float, int)) or not math.isfinite(val):
            raise ValueError("Unexpected numeric value.")

def rows(items, label_keys, num_keys):
    if not isinstance(items, list):
        raise ValueError("Expected aggregate records.")
    for row in items:
        exact(row, label_keys | num_keys)
        numeric(row, num_keys)
        if not all(isinstance(row[k], str) for k in label_keys):
            raise ValueError("Unexpected label type.")

def load_snapshot(path=DATA, *, check_baseline=True):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    exact(data, TOP)
    if data["schema_version"] != 2:
        raise ValueError("Unsupported snapshot version.")
    if data["data_license"] != "CC BY-NC-SA 4.0":
        raise ValueError("Unexpected data license.")
    exact(data["scopes"], {scope_key(*c) for c in combinations()})
    for key, scope in data["scopes"].items():
        exact(scope, SCOPE)
        exact(scope["kpi"], KPI)
        numeric(scope["kpi"], KPI)
        rows(scope["trend"], {"period"},{"revenue"})
        rows(scope["categories"], {"category"},{"revenue","items_sold","orders"})
        rows(scope["top_states"],{"state"},{"revenue"})
        cm={"delivered_customers","repeat_customers","repeat_rate"}
        exact(scope["customer_metrics"],cm)
        numeric(scope["customer_metrics"],cm)
        rows(scope["segments"],{"segment"},{"customers","revenue","avg_recency_days"})
        cohort=scope["cohort"]
        exact(cohort,{"month","age","rates"})
        if not all(isinstance(x,str) for x in cohort["month"]):
            raise ValueError("Invalid cohort months.")
        if not all(isinstance(x,int) and 0<=x<=12 for x in cohort["age"]):
            raise ValueError("Invalid cohort ages.")
        if len(cohort["month"])!=len(cohort["rates"]):
            raise ValueError("Invalid cohort shape.")
        for row in cohort["rates"]:
            if len(row)!=len(cohort["age"]) or any(
                v is not None and (not isinstance(v,(int,float)) or not 0<=v<=100) for v in row):
                raise ValueError("Invalid retention rates.")
        op=scope["operations"]
        om={"valid_deliveries","average_delivery_days","on_time_rate","average_review_score"}
        exact(op,om|{"reviews","statuses","delivery_by_state"})
        numeric(op,om,nullable=True)
        rows(op["reviews"],set(),{"score","review_count"})
        rows(op["statuses"],{"status"},{"orders"})
        rows(op["delivery_by_state"],{"state"},{"delivered_orders","avg_days","on_time_rate"})
        for table in ("trend","categories"):
            if abs(sum(r["revenue"] for r in scope[table])-scope["kpi"]["total_revenue"])>0.03:
                raise ValueError("Revenue reconciliation failed.")
        k=scope["kpi"]
        c=scope["customer_metrics"]
        if not 0 <= k["delivered_orders"] <= k["total_orders"] or not 0 <= k["unique_customers"] <= k["total_orders"]:
            raise ValueError(f"Order counts inconsistent: {key}")
        if not 0 <= c["repeat_customers"] <= c["delivered_customers"] <= k["unique_customers"]:
            raise ValueError(f"Customer counts inconsistent: {key}")
        if c["delivered_customers"] != sum(x["customers"] for x in scope["segments"]):
            raise ValueError(f"Segment counts inconsistent: {key}")
        if abs(sum(x["revenue"] for x in scope["segments"])-k["total_revenue"])>.03:
            raise ValueError(f"Segment revenue mismatch: {key}")
        if sum(x["orders"] for x in op["statuses"]) != k["total_orders"]:
            raise ValueError(f"Status totals inconsistent: {key}")
        if sum(x["delivered_orders"] for x in op["delivery_by_state"]) != op["valid_deliveries"]:
            raise ValueError(f"Delivery counts inconsistent: {key}")
        for actual,numerator,denominator,factor in (
            (k["average_order_value"],k["total_revenue"],k["delivered_orders"],1),
            (k["delivery_completion_rate"],k["delivered_orders"],k["total_orders"],100),
            (c["repeat_rate"],c["repeat_customers"],c["delivered_customers"],100),
        ):
            expected=numerator/denominator*factor if denominator else 0
            if abs(actual-expected)>.011:
                raise ValueError(f"Ratio mismatch: {key}")
    # Additive metrics must reconcile along each independent filter dimension.
    for dimension, choices in enumerate((YEARS, MONTHS, STATES)):
        for combo in combinations():
            if combo[dimension] != "All":
                continue
            parent=data["scopes"][scope_key(*combo)]["kpi"]
            children=[]
            for choice in choices[1:]:
                selected=list(combo)
                selected[dimension]=choice
                children.append(data["scopes"][scope_key(*selected)]["kpi"])
            for metric,tol in (("total_orders",0),("delivered_orders",0),("total_revenue",.05)):
                if abs(parent[metric]-sum(c[metric] for c in children))>tol:
                    raise ValueError(f"Filter reconciliation failed: {combo} {metric}")
    if check_baseline:
        for year, orders, revenue in (("All",99441,13221498.11),
                ("2016",329,40470.98),("2017",45101,5962902.01),("2018",54011,7218125.12)):
            k=data["scopes"][scope_key(year,"All","All")]["kpi"]
            if k["total_orders"]!=orders or abs(k["total_revenue"]-revenue)>.02:
                raise ValueError(f"Expected original dataset baseline: {year}")
        k=data["scopes"][scope_key("All","All","All")]["kpi"]
        if k["unique_customers"]!=96096 or k["delivered_orders"]!=96478:
            raise ValueError("Expected original full-dataset customer and delivery counts.")
    return data

if __name__=="__main__":
    info=load_snapshot()
    for year in YEARS:
        scope=info["scopes"][scope_key(year,"All","All")]
        print(f"PASS {year}: {scope['kpi']['total_orders']:,} orders")
    print(f"Validated {len(info['scopes']):,} filter combinations.")
    print("PUBLIC DATA VALIDATION PASSED (expected aggregate schema and revenue reconciliation).")
