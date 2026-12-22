import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from snapshot import load_snapshot
from filters import YEARS, MONTHS, STATES, scope_key

st.set_page_config(page_title="E-Commerce Intelligence | Aditya Kumar",page_icon="📊",layout="wide")
st.markdown("""
<style>
.block-container {max-width:1380px;padding-top:2rem;padding-bottom:3rem;}
[data-testid="stMetric"] {border:1px solid #546d874d;border-radius:12px;padding:16px;}
[data-testid="stMetricValue"] {font-size:clamp(19px,2vw,32px);}
[data-testid="stSidebar"] {border-right:1px solid #546d8733;}
</style>
""",unsafe_allow_html=True)
COLORS=["#0d9488","#0284c7","#7c3aed","#d97706","#e11d48"]
PAGES=["Executive overview","Sales analytics","Customer analytics","Operational performance","Business insights","About project"]

@st.cache_data
def read_data():
    return load_snapshot()

def money(n):
    return f"R$ {n:,.2f}"

def number(n):
    return f"{int(n):,}"

def rate(n):
    return f"{n:.2f}%" if n is not None else "N/A"

def decimal(n,suffix=""):
    return f"{n:.2f}{suffix}" if n is not None else "N/A"

def metric_row(items):
    for col,(label,val) in zip(st.columns(len(items)),items):
        col.metric(label,val)

def df(rows, columns):
    result = pd.DataFrame(rows, columns=columns)
    # Even empty scopes must support numeric sums and nlargest.
    for c in set(columns) - {"category", "state", "status", "segment", "period"}:
        result[c] = pd.to_numeric(result[c])
    return result

def chart(fig):
    fig.update_layout(height=365,margin=dict(l=12,r=12,t=45,b=12),colorway=COLORS,
                      hoverlabel=dict(namelength=-1))
    st.plotly_chart(fig,width="stretch")

def bars(data,x,y,title):
    if data.empty:
        st.info("No observations for this chart.")
        return
    fig=px.bar(data,x=x,y=y,orientation="h",title=title,color_discrete_sequence=[COLORS[0]])
    fig.update_yaxes(autorange="reversed")
    chart(fig)

def table(data, name):
    st.dataframe(data,hide_index=True,width="stretch")
    st.download_button("Download aggregate CSV",data.to_csv(index=False).encode("utf-8"),
                       file_name=name,mime="text/csv",key=name)

def show_trend(data, daily=False):
    if data.empty:
        st.info("No delivered revenue in this period.")
        return
    fig=px.line(data,x="period",y="revenue",markers=True,title=("Daily" if daily else "Monthly") + " delivered merchandise revenue",
                labels={"period":"Purchase day" if daily else "Purchase month","revenue":"Revenue (BRL)"})
    fig.update_xaxes(type="category",tickangle=-35,nticks=12)
    fig.update_yaxes(rangemode="tozero")
    chart(fig)

try:
    snapshot=read_data()
except (OSError,ValueError,KeyError,TypeError):
    st.error("The approved aggregate snapshot is missing or invalid. Ask the project owner to refresh it.")
    st.stop()

st.sidebar.title("E-Commerce Intelligence")
st.sidebar.caption("Aditya Kumar · Data analytics portfolio")
page=st.sidebar.radio("Dashboard",PAGES)
year=st.sidebar.selectbox("Purchase year", YEARS,
                         format_func=lambda y: "All years" if y=="All" else y)
month=st.sidebar.selectbox("Purchase month", MONTHS,
                          format_func=lambda m: "All months" if m=="All" else m)
state=st.sidebar.selectbox("Customer state", STATES,
                          format_func=lambda x: "All states" if x=="All" else x)
daily=year!="All" and month!="All"
st.sidebar.divider()
st.sidebar.caption("Historical snapshot · Brazil · 2016–2018\n\nPublic demo • no database credentials required")
st.sidebar.markdown("[Original project on GitHub](https://github.com/adityakumaraws25-gif/Ecommerce-Business-Intelligence)")

s=snapshot["scopes"][scope_key(year,month,state)]
k=s["kpi"]
categories=df(s["categories"],["category","revenue","items_sold","orders"])
states=df(s["top_states"],["state","revenue"])
trend=df(s["trend"],["period","revenue"])
c=s["customer_metrics"]
op=s["operations"]
st.title(page)
st.caption("Brazilian online marketplace · " + " · ".join([
    "All years" if year=="All" else year,
    "All months" if month=="All" else month,
    "All states" if state=="All" else state, "Currency: BRL"]))
if page!="About project" and not k["total_orders"]:
    st.info("No orders match this combination. Try changing the filters.")
    st.stop()
if year=="2018":
    st.caption("2018 is a partial historical year, not a full-year comparison.")

if page=="Executive overview":
    metric_row([("Delivered merchandise revenue",money(k["total_revenue"])),
                ("Total orders",number(k["total_orders"])),("Unique customers",number(k["unique_customers"]))])
    metric_row([("Delivered orders",number(k["delivered_orders"])),
                ("Average delivered order value",money(k["average_order_value"]) if k["delivered_orders"] else "N/A"),
                ("Delivery completion",rate(k["delivery_completion_rate"]))])
    show_trend(trend, daily)
    a,b=st.columns(2)
    with a: bars(categories.head(10),"revenue","category","Top categories · BRL")
    with b: bars(states,"revenue","state","Top customer states · BRL")
    st.caption("Revenue excludes freight and counts delivered merchandise only. Order and unique customer counts include all matching statuses.")

elif page=="Sales analytics":
    metric_row([("Revenue",money(k["total_revenue"])),("Items sold",number(categories.items_sold.sum())),
                ("Categories sold",number(len(categories)))])
    show_trend(trend, daily)
    a,b=st.columns(2)
    with a: bars(categories.head(10),"revenue","category","Category revenue · BRL")
    with b: bars(categories.nlargest(10,"items_sold"),"items_sold","category","Category units sold")
    st.subheader("Category breakdown")
    table(categories,"category_sales.csv")
    st.caption("Orders can include several categories, so category order counts are not additive.")

elif page=="Customer analytics":
    metric_row([("Delivered customers",number(c["delivered_customers"])),
                ("Repeat customers",number(c["repeat_customers"])),("Repeat rate",rate(c["repeat_rate"]) if c["delivered_customers"] else "N/A")])
    seg=df(s["segments"],["segment","customers","revenue","avg_recency_days"])
    a,b=st.columns(2)
    with a: bars(seg,"customers","segment","Customer segmentation")
    with b: bars(seg.sort_values("revenue",ascending=False),"revenue","segment","Segment revenue · BRL")
    if not seg.empty: table(seg,"customer_segments.csv")
    st.caption("RFM-style rules: active = purchase within 90 days of latest selected purchase; repeat = at least two delivered orders; high value = top-quartile spend. The selected purchase scope is not lifetime history.")
    st.subheader("Monthly cohort retention")
    cohort=s["cohort"]
    if cohort["month"]:
        ages=[f"M{x}" for x in cohort["age"]]
        fig=go.Figure(go.Heatmap(z=cohort["rates"],x=ages,y=cohort["month"],zmin=0,zmax=100,
                                colorscale="Teal",hoverongaps=False,colorbar={"title":"Return %"}))
        fig.update_layout(title="Cohorts by first delivered purchase",yaxis={"autorange":"reversed"})
        chart(fig)
        ret=pd.DataFrame(cohort["rates"],columns=ages)
        ret.insert(0,"cohort_month",cohort["month"])
        table(ret,"cohort_retention.csv")
    else: st.info("No observed cohorts in this selection.")
    st.caption("Year and month select first delivered purchase cohorts within the selected customer state (or all states); follow-up uses the available history in that same geography. Future or potentially incomplete final-month follow-up is blank.")

elif page=="Operational performance":
    metric_row([("Average delivery time",decimal(op["average_delivery_days"]," days")),
                ("On-time delivery",rate(op["on_time_rate"])),
                ("Average review score",decimal(op["average_review_score"],"/5"))])
    a,b=st.columns(2)
    with a:
        status=df(op["statuses"],["status","orders"])
        if not status.empty: chart(px.bar(status,x="status",y="orders",title="Order status"))
    with b:
        reviews=df(op["reviews"],["score","review_count"])
        if not reviews.empty: chart(px.bar(reviews,x="score",y="review_count",title="Review score distribution").update_xaxes(dtick=1))
    delivery=df(op["delivery_by_state"],["state","delivered_orders","avg_days","on_time_rate"])
    if not delivery.empty:
        chart(px.bar(delivery.head(10),x="state",y="avg_days",title="Average delivery days in highest-volume states"))
        table(delivery,"delivery_by_state.csv")
    st.caption("Delivery metrics use calendar days and valid delivery dates; review score is weighted by review records.")

elif page=="Business insights":
    st.subheader("Observed results and proposed actions")
    if not categories.empty and k["total_revenue"]:
        top=categories.iloc[0]
        st.markdown(f"**Category concentration:** {top.category} accounts for {top.revenue/k['total_revenue']:.1%} of delivered merchandise revenue.")
        st.write("Investigate margin, stock availability and demand before increasing investment.")
    if state=="All" and not states.empty and k["total_revenue"]:
        top=states.iloc[0]
        st.markdown(f"**Geographic concentration:** {top.state} accounts for {top.revenue/k['total_revenue']:.1%} of delivered revenue.")
        st.write("Evaluate regional delivery capacity, acquisition costs and customer demand.")
    if c["delivered_customers"]:
        st.markdown(f"**Repeat purchases:** {c['repeat_rate']:.2f}% of delivered customers placed at least two delivered orders in the selected period.")
        st.write("Test post-purchase retention campaigns with a consistent follow-up window.")
    else:
        st.info("No delivered customers for repeat-purchase analysis.")
    st.markdown(f"**Fulfillment:** {k['delivery_completion_rate']:.2f}% of matching orders reached delivered status.")
    st.write("Monitor cancellations and delivery delays separately.")
    st.caption("These are proposed business actions, not proven causal effects or future forecasts.")

else:
    st.subheader("Business problem")
    st.write("Transform fragmented marketplace transactions into useful insights for sales, customer retention and fulfillment.")
    st.subheader("Project architecture")
    st.markdown("Original CSV datasets → Python cleaning and validation → MySQL SQL analytics → Power BI, Excel and Streamlit → exported public dashboard aggregates.")
    st.subheader("Tools and scope")
    st.write("Python, MySQL, SQL, pandas, Power BI, Excel, Streamlit, Plotly and GitHub. The public version reads an exported JSON snapshot, not a live database.")
    st.write("Year, month and customer state combinations use independently calculated aggregates. Distinct customers and repeat counts are not added across slices. About project is documentation and does not represent filtered metrics.")
    st.markdown("[Project repository and documentation](https://github.com/adityakumaraws25-gif/Ecommerce-Business-Intelligence)")
    st.markdown("**Data source:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This noncommercial educational portfolio displays computed aggregates, not the original records. Narrow selections can represent small groups in the public historical dataset.")
    st.caption(f"Snapshot exported at (UTC): {snapshot['exported_at_utc']}")

st.divider()
st.caption("Aditya Kumar · Historical Olist analytics · Noncommercial educational portfolio")
