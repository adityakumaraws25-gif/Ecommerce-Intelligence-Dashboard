"""Load and verify the aggregate-only snapshot. No database imports."""
import json
import math
from pathlib import Path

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

def load_snapshot(path=DATA):
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    exact(data, TOP)
    if data["schema_version"] != 1:
        raise ValueError("Unsupported snapshot version.")
    if data["data_license"] != "CC BY-NC-SA 4.0":
        raise ValueError("Unexpected data license.")
    exact(data["scopes"], {"All","2016","2017","2018"})
    for scope in data["scopes"].values():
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
    if data["scopes"]["All"]["kpi"]["total_orders"]!=99441:
        raise ValueError("Expected original dataset order count.")
    if abs(data["scopes"]["All"]["kpi"]["total_revenue"]-13221498.11)>.02:
        raise ValueError("Expected original dataset revenue.")
    if sum(data["scopes"][y]["kpi"]["total_orders"] for y in ("2016","2017","2018"))!=99441:
        raise ValueError("Year totals do not reconcile.")
    return data

if __name__=="__main__":
    info=load_snapshot()
    for year,scope in info["scopes"].items():
        print(f"PASS {year}: {scope['kpi']['total_orders']:,} orders")
    print("PUBLIC DATA VALIDATION PASSED (expected aggregate schema and revenue reconciliation).")
