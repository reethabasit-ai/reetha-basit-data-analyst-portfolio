"""Streamlit portfolio for Reetha Basit, Data Analyst."""

import plotly.express as px
import pandas as pd
import streamlit as st

from data_generator import (
    get_churn_data,
    get_inventory_data,
    get_sales_data,
)


st.set_page_config(
    page_title="Reetha Basit | Data Analyst",
    page_icon="📊",
    layout="wide",
)

NAVY = "#0B1220"
PANEL = "#111C2E"
TEAL = "#2DD4BF"
MUTED = "#9AA9BD"

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {NAVY};
        color: #F4F7FB;
    }}
    [data-testid="stSidebar"] {{
        background: #080E19;
        border-right: 1px solid #1D2B40;
    }}
    [data-testid="stSidebar"] * {{
        color: #E8EEF6;
    }}
    h1, h2, h3 {{
        color: #F4F7FB;
    }}
    p, label, .stCaption {{
        color: {MUTED};
    }}
    [data-testid="stMetric"] {{
        background: {PANEL};
        border: 1px solid #1D2B40;
        border-radius: 12px;
        padding: 16px 18px;
    }}
    [data-testid="stMetricLabel"] {{
        color: {MUTED};
    }}
    [data-testid="stMetricValue"] {{
        color: {TEAL};
    }}
    .portfolio-card {{
        background: {PANEL};
        border: 1px solid #1D2B40;
        border-radius: 14px;
        padding: 20px;
        margin: 8px 0 16px 0;
    }}
    .accent {{
        color: {TEAL};
    }}
    div[data-baseweb="tab-list"] button[aria-selected="true"] {{
        color: {TEAL};
        border-bottom-color: {TEAL};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_datasets():
    return get_sales_data(), get_churn_data(), get_inventory_data()


sales_df, churn_df, inventory_df = load_datasets()


def style_chart(fig):
    """Apply a consistent dark theme to Plotly charts."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#E8EEF6",
        margin=dict(l=12, r=12, t=48, b=12),
        legend_title_text="",
    )
    return fig


with st.sidebar:
    st.markdown("## Reetha Basit")
    st.caption("Data Analyst · Portfolio")
    page = st.radio(
        "Navigation",
        ["About Me", "Skills", "Projects", "Contact"],
        label_visibility="collapsed",
    )
    st.markdown("---")
    st.caption("Turning data into clear, actionable insights.")


if page == "About Me":
    st.title("Hi, I'm Reetha Basit 👋")
    st.subheader("Data Analyst")
    st.markdown(
        """
        I explore data, build clear visualizations, and translate analysis into
        useful insights. This portfolio demonstrates practical dashboards for
        sales performance, customer churn, and inventory management.
        """
    )

    total_revenue = sales_df["Revenue"].sum()
    churn_rate = (churn_df["Churn"] == "Yes").mean() * 100
    reorder_items = (inventory_df["Stock Status"] == "Reorder").sum()

    st.markdown("### Portfolio at a glance")
    col1, col2, col3 = st.columns(3)
    col1.metric("Sample sales revenue", f"${total_revenue:,.0f}")
    col2.metric("Customer churn rate", f"{churn_rate:.1f}%")
    col3.metric("Items to reorder", f"{reorder_items:,}")

    st.markdown(
        """
        <div class="portfolio-card">
          <strong class="accent">What you'll find here</strong><br><br>
          Interactive dashboards built with Python, Streamlit, and Plotly.
          Use the Projects section to explore each dataset and its key metrics.
        </div>
        """,
        unsafe_allow_html=True,
    )


elif page == "Skills":
    st.title("Skills")
    st.write("Tools and methods used to turn raw data into practical insights.")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### Data analysis")
        st.markdown(
            "- Python\n"
            "- pandas and NumPy\n"
            "- Data cleaning and preparation\n"
            "- Exploratory data analysis"
        )
    with col2:
        st.markdown("### Visualization & reporting")
        st.markdown(
            "- Streamlit dashboards\n"
            "- Plotly Express\n"
            "- KPI design and reporting\n"
            "- Communicating data-driven findings"
        )


elif page == "Projects":
    st.title("Featured Projects")
    st.caption(
        "Explore the dashboards below. Charts are interactive: hover, zoom, "
        "and use the available filters."
    )

    sales_tab, churn_tab, inventory_tab = st.tabs(
        ["Sales Performance", "Customer Churn", "Inventory Management"]
    )

    with sales_tab:
        st.subheader("Sales Performance")
        st.write(
            "Explore revenue, profit, product mix, and regional performance."
        )

        regions = st.multiselect(
            "Filter regions",
            options=sorted(sales_df["Region"].unique()),
            default=sorted(sales_df["Region"].unique()),
            key="sales_regions",
        )
        sales_filtered = sales_df[sales_df["Region"].isin(regions)]

        revenue = sales_filtered["Revenue"].sum()
        profit = sales_filtered["Profit"].sum()
        units = sales_filtered["Units Sold"].sum()
        k1, k2, k3 = st.columns(3)
        k1.metric("Revenue", f"${revenue:,.0f}")
        k2.metric("Profit", f"${profit:,.0f}")
        k3.metric("Units sold", f"{units:,}")

        if sales_filtered.empty:
            st.info("Select at least one region to view the charts.")
        else:
            sales_filtered = sales_filtered.copy()
            sales_filtered["Month"] = (
                sales_filtered["Date"].dt.to_period("M").astype(str)
            )
            monthly = (
                sales_filtered.groupby("Month", as_index=False)
                .agg(Revenue=("Revenue", "sum"), Profit=("Profit", "sum"))
                .sort_values("Month")
            )
            by_category = (
                sales_filtered.groupby("Category", as_index=False)
                .agg(Revenue=("Revenue", "sum"))
                .sort_values("Revenue", ascending=False)
            )

            chart1, chart2 = st.columns(2)
            with chart1:
                st.plotly_chart(
                    style_chart(
                        px.line(
                            monthly,
                            x="Month",
                            y="Revenue",
                            markers=True,
                            title="Monthly revenue",
                        )
                    ).update_traces(line_color=TEAL),
                    use_container_width=True,
                )
            with chart2:
                st.plotly_chart(
                    style_chart(
                        px.bar(
                            by_category,
                            x="Category",
                            y="Revenue",
                            color="Category",
                            title="Revenue by category",
                        )
                    ),
                    use_container_width=True,
                )

            st.plotly_chart(
                style_chart(
                    px.scatter(
                        sales_filtered,
                        x="Units Sold",
                        y="Revenue",
                        color="Region",
                        size="Profit",
                        hover_data=["Product", "Date"],
                        title="Transaction revenue and units sold",
                    )
                ),
                use_container_width=True,
            )

    with churn_tab:
        st.subheader("Customer Churn")
        st.write(
            "Compare churn across contract types and explore customer charges."
        )

        churn_rate = (churn_df["Churn"] == "Yes").mean() * 100
        churned_customers = (churn_df["Churn"] == "Yes").sum()
        average_tenure = churn_df["Tenure Months"].mean()
        k1, k2, k3 = st.columns(3)
        k1.metric("Churn rate", f"{churn_rate:.1f}%")
        k2.metric("Customers churned", f"{churned_customers:,}")
        k3.metric("Average tenure", f"{average_tenure:.1f} months")

        churn_by_contract = (
            churn_df.groupby("Contract", as_index=False)
            .agg(
                Churn_Rate=(
                    "Churn",
                    lambda values: (values == "Yes").mean() * 100,
                )
            )
            .sort_values("Churn_Rate", ascending=False)
        )

        chart1, chart2 = st.columns(2)
        with chart1:
            st.plotly_chart(
                style_chart(
                    px.bar(
                        churn_by_contract,
                        x="Contract",
                        y="Churn_Rate",
                        color="Contract",
                        title="Churn rate by contract",
                        labels={"Churn_Rate": "Churn rate (%)"},
                    )
                ),
                use_container_width=True,
            )
        with chart2:
            st.plotly_chart(
                style_chart(
                    px.pie(
                        churn_df,
                        names="Churn",
                        title="Customer churn distribution",
                        color="Churn",
                        color_discrete_map={"Yes": TEAL, "No": "#53657D"},
                    )
                ),
                use_container_width=True,
            )

        st.plotly_chart(
            style_chart(
                px.box(
                    churn_df,
                    x="Contract",
                    y="Monthly Charges",
                    color="Churn",
                    title="Monthly charges by contract and churn status",
                    color_discrete_sequence=[TEAL, "#7C8DA5"],
                )
            ),
            use_container_width=True,
        )

    with inventory_tab:
        st.subheader("Inventory Management")
        st.write(
            "Review stock health, inventory value, and products needing attention."
        )

        inventory_value = inventory_df["Inventory Value"].sum()
        reorder_count = (inventory_df["Stock Status"] == "Reorder").sum()
        low_count = (inventory_df["Stock Status"] == "Low").sum()
        k1, k2, k3 = st.columns(3)
        k1.metric("Inventory value", f"${inventory_value:,.0f}")
        k2.metric("Reorder now", f"{reorder_count:,}")
        k3.metric("Low stock", f"{low_count:,}")

        stock_by_category = (
            inventory_df.groupby("Category", as_index=False)
            .agg(Stock=("Stock Level", "sum"))
            .sort_values("Stock", ascending=False)
        )

        chart1, chart2 = st.columns(2)
        with chart1:
            st.plotly_chart(
                style_chart(
                    px.bar(
                        stock_by_category,
                        x="Category",
                        y="Stock",
                        color="Category",
                        title="Stock units by category",
                    )
                ),
                use_container_width=True,
            )
        with chart2:
            st.plotly_chart(
                style_chart(
                    px.pie(
                        inventory_df,
                        names="Stock Status",
                        title="Inventory health",
                        color="Stock Status",
                        color_discrete_map={
                            "Healthy": TEAL,
                            "Low": "#F0B35B",
                            "Reorder": "#E87979",
                        },
                    )
                ),
                use_container_width=True,
            )

        st.plotly_chart(
            style_chart(
                px.scatter(
                    inventory_df,
                    x="Stock Level",
                    y="Reorder Point",
                    color="Stock Status",
                    hover_data=["Product", "Category", "Supplier"],
                    title="Current stock versus reorder point",
                    color_discrete_map={
                        "Healthy": TEAL,
                        "Low": "#F0B35B",
                        "Reorder": "#E87979",
                    },
                )
            ),
            use_container_width=True,
        )


elif page == "Contact":
    st.title("Contact")
    st.write(
        "Interested in discussing data analysis, dashboards, or collaboration? "
        "Get in touch."
    )
    st.markdown(
        """
        <div class="portfolio-card">
          <strong class="accent">Reetha Basit</strong><br>
          Data Analyst<br><br>
          Add your preferred email address and professional profile links here.
        </div>
        """,
        unsafe_allow_html=True,
    )