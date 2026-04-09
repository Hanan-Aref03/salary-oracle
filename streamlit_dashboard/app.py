"""
SALARY ORACLE - STREAMLIT DASHBOARD
An impressive user-friendly interface for viewing salary predictions and LLM analyses.
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

# Page config
st.set_page_config(
    page_title="Salary Oracle 🔮",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load environment variables
load_dotenv()

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding-top: 0rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .header-section {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 30px;
        border-radius: 10px;
        color: white;
        margin-bottom: 20px;
    }
    .analysis-box {
        background: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #667eea;
    }
    </style>
    """, unsafe_allow_html=True)


@st.cache_resource
def get_supabase_client():
    """Get Supabase client with caching"""
    try:
        from supabase import create_client
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        
        if not url or not key or "your-project" in url:
            return None
            
        return create_client(url, key)
    except Exception as e:
        st.error(f"Failed to connect to Supabase: {e}")
        return None


def fetch_predictions(limit=100):
    """Fetch predictions from Supabase"""
    client = get_supabase_client()
    if not client:
        return pd.DataFrame()
    
    try:
        response = client.table("predictions").select("*").limit(limit).order(
            "created_at", desc=True
        ).execute()
        
        if response.data:
            df = pd.DataFrame(response.data)
            df['created_at'] = pd.to_datetime(df['created_at'])
            return df
        return pd.DataFrame()
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()


def create_salary_gauge(salary: float, avg_salary: float):
    """Create a gauge chart for salary comparison"""
    fig = go.Figure(data=[go.Indicator(
        mode="gauge+number+delta",
        value=salary,
        title={"text": "Predicted Salary"},
        delta={"reference": avg_salary},
        domain={"x": [0, 1], "y": [0, 1]},
        gauge={
            "axis": {"range": [0, salary * 1.5]},
            "bar": {"color": "darkblue"},
            "steps": [
                {"range": [0, avg_salary * 0.7], "color": "lightgray"},
                {"range": [avg_salary * 0.7, avg_salary], "color": "gray"},
                {"range": [avg_salary, salary * 1.5], "color": "lightgreen"}
            ],
            "threshold": {
                "line": {"color": "red", "width": 4},
                "thickness": 0.75,
                "value": avg_salary
            }
        }
    )])
    
    fig.update_layout(height=300, font=dict(size=12))
    return fig


def create_salary_distribution(df: pd.DataFrame):
    """Create salary distribution visualization"""
    if df.empty:
        return None
    
    fig = px.histogram(
        df, 
        x="predicted_salary",
        nbins=30,
        title="Salary Distribution",
        labels={"predicted_salary": "Salary (USD)"},
        color_discrete_sequence=["#667eea"]
    )
    
    fig.update_layout(
        showlegend=False,
        height=400,
        hovermode="x unified"
    )
    return fig


def create_job_title_stats(df: pd.DataFrame):
    """Create job title salary statistics"""
    if df.empty:
        return None
    
    job_stats = df.groupby("job_title")["predicted_salary"].agg([
        "count", "mean", "min", "max"
    ]).reset_index()
    
    job_stats = job_stats.sort_values("mean", ascending=False)
    
    fig = px.bar(
        job_stats,
        x="job_title",
        y="mean",
        title="Average Salary by Job Title",
        labels={"job_title": "Job Title", "mean": "Average Salary (USD)"},
        color="mean",
        color_continuous_scale="Viridis"
    )
    
    fig.update_layout(height=400, showlegend=False)
    return fig


def create_experience_stats(df: pd.DataFrame):
    """Create experience level salary statistics"""
    if df.empty:
        return None
    
    exp_order = {"EN": "Entry", "MI": "Mid-Level", "SE": "Senior", "EX": "Executive"}
    df["exp_label"] = df["experience_level"].map(exp_order)
    
    exp_stats = df.groupby("exp_label")["predicted_salary"].agg([
        "count", "mean"
    ]).reset_index().sort_values("mean")
    
    fig = px.box(
        df,
        x="exp_label",
        y="predicted_salary",
        title="Salary Distribution by Experience Level",
        labels={"exp_label": "Experience Level", "predicted_salary": "Salary (USD)"},
        color="exp_label",
        category_orders={"exp_label": ["Entry", "Mid-Level", "Senior", "Executive"]}
    )
    
    fig.update_layout(height=400, showlegend=False)
    return fig


def create_timeline_chart(df: pd.DataFrame):
    """Create salary prediction timeline"""
    if df.empty:
        return None
    
    # Group by day and get average
    df["date"] = df["created_at"].dt.date
    timeline = df.groupby("date")["predicted_salary"].agg(["mean", "count"]).reset_index()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=timeline["date"],
        y=timeline["mean"],
        mode="lines+markers",
        name="Avg Salary",
        line=dict(color="#667eea", width=3),
        marker=dict(size=8),
        hovertemplate="<b>%{x}</b><br>Avg: $%{y:,.0f}<extra></extra>"
    ))
    
    fig.update_layout(
        title="Salary Trends Over Time",
        xaxis_title="Date",
        yaxis_title="Average Salary (USD)",
        height=400,
        hovermode="x unified"
    )
    
    return fig


# ==================== MAIN APP ====================

# Header
st.markdown("""
    <div class="header-section">
        <h1>💰 Salary Oracle Dashboard</h1>
        <p>AI-Powered Salary Predictions & Multimodal Analysis</p>
    </div>
    """, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.title("🎛️ Dashboard Controls")
    
    refresh_interval = st.slider(
        "Auto-refresh interval (seconds)",
        0, 60, 10
    )
    
    data_limit = st.selectbox(
        "Number of records to display",
        [10, 50, 100, 500]
    )
    
    st.markdown("---")
    
    st.info("""
    ### About Salary Oracle
    
    This dashboard displays:
    - 🤖 ML predictions from our trained model
    - 🔮 LLM multimodal analysis from Qwen2.5-VL
    - 📊 Market salary statistics
    - 📈 Salary trends and insights
    """)

# Fetch data
df = fetch_predictions(limit=data_limit)

if df.empty:
    st.warning("""
    📭 No predictions found in database.
    
    ### To populate the dashboard:
    1. Run the FastAPI server: `uv run uvicorn fastapi_app.main:app`
    2. Make predictions via API: `/predict` or `/predict-and-analyze`
    3. Data will be automatically stored in Supabase
    """)
else:
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    avg_salary = df["predicted_salary"].mean()
    max_salary = df["predicted_salary"].max()
    min_salary = df["predicted_salary"].min()
    total_predictions = len(df)
    
    with col1:
        st.metric(
            "📊 Avg Salary",
            f"${avg_salary:,.0f}",
            f"${avg_salary - df['predicted_salary'].iloc[-1]:+,.0f}" if len(df) > 1 else None
        )
    
    with col2:
        st.metric(
            "📈 Max Salary",
            f"${max_salary:,.0f}"
        )
    
    with col3:
        st.metric(
            "📉 Min Salary",
            f"${min_salary:,.0f}"
        )
    
    with col4:
        st.metric(
            "🎯 Total Predictions",
            total_predictions
        )
    
    st.markdown("---")
    
    # Main visualizations
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Distribution",
        "💼 By Job Title",
        "📍 By Experience",
        "📈 Timeline",
        "📋 Data"
    ])
    
    with tab1:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            # Get latest prediction for gauge
            latest = df.iloc[0] if len(df) > 0 else None
            if latest is not None:
                st.subheader("Latest Prediction")
                st.write(f"**Job Title:** {latest['job_title']}")
                st.write(f"**Experience:** {latest['experience_level']}")
                st.write(f"**Predicted Salary:** ${latest['predicted_salary']:,.2f}")
                
                # Gauge chart
                gauge_fig = create_salary_gauge(
                    latest["predicted_salary"],
                    avg_salary
                )
                st.plotly_chart(gauge_fig, use_container_width=True)
        
        with col2:
            dist_fig = create_salary_distribution(df)
            if dist_fig:
                st.plotly_chart(dist_fig, use_container_width=True)
    
    with tab2:
        job_fig = create_job_title_stats(df)
        if job_fig:
            st.plotly_chart(job_fig, use_container_width=True)
            
            # Job title breakdown
            st.subheader("Job Title Breakdown")
            job_breakdown = df.groupby("job_title").agg({
                "predicted_salary": ["count", "mean", "min", "max"]
            }).round(2)
            job_breakdown.columns = ["Count", "Avg Salary", "Min", "Max"]
            st.dataframe(job_breakdown, use_container_width=True)
    
    with tab3:
        exp_fig = create_experience_stats(df)
        if exp_fig:
            st.plotly_chart(exp_fig, use_container_width=True)
    
    with tab4:
        timeline_fig = create_timeline_chart(df)
        if timeline_fig:
            st.plotly_chart(timeline_fig, use_container_width=True)
    
    with tab5:
        st.subheader("Salary Data (Latest Records)")
        st.dataframe(
            df[[
                "job_title",
                "experience_level",
                "employment_type",
                "company_size",
                "predicted_salary",
                "created_at"
            ]].head(50),
            use_container_width=True
        )
        
        # Analysis display
        if "analysis" in df.columns:
            st.subheader("LLM Analysis Samples")
            analyses = df[df["analysis"].notna()].head(3)
            
            for idx, row in analyses.iterrows():
                with st.expander(f"💭 {row['job_title']} - ${row['predicted_salary']:,.0f}"):
                    st.markdown(f"""
                    <div class="analysis-box">
                    {row['analysis']}
                    </div>
                    """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.info(f"📅 Last updated: {df['created_at'].max().strftime('%Y-%m-%d %H:%M:%S')}")
    
    with col2:
        if st.button("🔄 Refresh Data"):
            st.cache_resource.clear()
            st.rerun()
    
    with col3:
        st.info(f"🗄️ Supabase connected")
