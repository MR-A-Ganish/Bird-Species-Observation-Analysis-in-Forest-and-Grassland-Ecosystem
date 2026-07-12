import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent


def resolve_dataset_path(filename: str) -> str:
    """Resolve a dataset path relative to the project folder."""
    candidates = [BASE_DIR / filename, Path(filename)]

    for candidate in candidates:
        if candidate.exists():
            return str(candidate)

    return str(BASE_DIR / filename)


# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Bird Ecology Intelligence Platform",
    page_icon="🦜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# CUSTOM CSS
# =========================================================
st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

.block-container {
    padding-top: 1rem;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

h1, h2, h3, h4 {
    color: white;
}

</style>
""", unsafe_allow_html=True)

# =========================================================
# DATASET PATHS
# =========================================================
DATASETS = {

    # ================= FOREST =================
    "FOREST - ANTI": "Bird_Monitoring_Data_FOREST.XLSX - ANTI.csv",
    "FOREST - CATO": "Bird_Monitoring_Data_FOREST.XLSX - CATO.csv",
    "FOREST - CHOH": "Bird_Monitoring_Data_FOREST.XLSX - CHOH.csv",
    "FOREST - GWMP": "Bird_Monitoring_Data_FOREST.XLSX - GWMP.csv",
    "FOREST - HAFE": "Bird_Monitoring_Data_FOREST.XLSX - HAFE.csv",
    "FOREST - MANA": "Bird_Monitoring_Data_FOREST.XLSX - MANA.csv",
    "FOREST - MONO": "Bird_Monitoring_Data_FOREST.XLSX - MONO.csv",
    "FOREST - NACE": "Bird_Monitoring_Data_FOREST.XLSX - NACE.csv",
    "FOREST - PRWI": "Bird_Monitoring_Data_FOREST.XLSX - PRWI.csv",
    "FOREST - ROCR": "Bird_Monitoring_Data_FOREST.XLSX - ROCR.csv",
    "FOREST - WOTR": "Bird_Monitoring_Data_FOREST.XLSX - WOTR.csv",

    # ================= GRASSLAND =================
    "GRASSLAND - ANTI": "Bird_Monitoring_Data_GRASSLAND.XLSX - ANTI.csv",
    "GRASSLAND - HAFE": "Bird_Monitoring_Data_GRASSLAND.XLSX - HAFE.csv",
    "GRASSLAND - MANA": "Bird_Monitoring_Data_GRASSLAND.XLSX - MANA.csv",
    "GRASSLAND - MONO": "Bird_Monitoring_Data_GRASSLAND.XLSX - MONO.csv"
}

# =========================================================
# LOAD DATA
# =========================================================
@st.cache_data
def load_data(file):

    df = pd.read_csv(file)

    # CLEAN COLUMN NAMES
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # DATE
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(
            df['date'],
            errors='coerce'
        )

    # NUMERIC COLUMNS
    numeric_cols = [
        'temperature',
        'humidity',
        'latitude',
        'longitude'
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col],
                errors='coerce'
            )

    # FIX COUNT VALUES
    if 'initial_three_min_cnt' in df.columns:
        try:
            df['initial_three_min_cnt'] = pd.to_numeric(
                df['initial_three_min_cnt'],
                errors='coerce'
            )
        except Exception:
            df['initial_three_min_cnt'] = pd.NA

    return df

# =========================================================
# SIDEBAR
# =========================================================
st.sidebar.title("🦜 Bird Ecology Platform")

ecosystem = st.sidebar.radio(
    "Select Ecosystem",
    ["FOREST", "GRASSLAND"]
)

if ecosystem == "FOREST":

    dataset_options = [
        k for k in DATASETS
        if "FOREST" in k
    ]

else:

    dataset_options = [
        k for k in DATASETS
        if "GRASSLAND" in k
    ]

selected_dataset = st.sidebar.selectbox(
    "Select Dataset",
    dataset_options
)

# =========================================================
# LOAD DATASET
# =========================================================
file_path = resolve_dataset_path(DATASETS[selected_dataset])

if not Path(file_path).exists():

    st.error(f"Dataset not found: {file_path}")
    st.stop()

df = load_data(file_path)

# =========================================================
# NAVIGATION
# =========================================================
menu = st.sidebar.radio(
    "Navigation",
    [
        "📊 Dashboard",
        "🌿 Ecosystem Comparison",
        "📈 Advanced Analytics",
        "🌦 Weather Analytics",
        "🦜 Species Insights",
        "🔥 Temporal Heatmaps",
        "📍 Geographic Analytics",
        "⚠ Conservation Insights",
        "🤖 Bird AI Assistant"
    ]
)

# =========================================================
# FILTERS
# =========================================================
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Filters")

# YEAR
year_options = sorted(
    df['date']
    .dt.year
    .dropna()
    .unique()
)

selected_year = st.sidebar.selectbox(
    "Select Year",
    year_options
)

# SPECIES
species_options = sorted(
    df['common_name']
    .dropna()
    .unique()
)

selected_species = st.sidebar.selectbox(
    "Select Species",
    species_options
)

# INTERVAL
if 'interval_length' in df.columns:

    interval_options = sorted(
        df['interval_length']
        .dropna()
        .astype(str)
        .unique()
    )

    selected_interval = st.sidebar.selectbox(
        "Select Interval",
        interval_options
    )

else:
    selected_interval = None

# DATE RANGE
min_date = df['date'].min()
max_date = df['date'].max()

date_range = st.sidebar.date_input(
    "Date Range",
    [min_date, max_date]
)

# TEMPERATURE
if 'temperature' in df.columns:

    temp_min = int(df['temperature'].min())
    temp_max = int(df['temperature'].max())

    temp_range = st.sidebar.slider(
        "Temperature Range",
        temp_min,
        temp_max,
        (temp_min, temp_max)
    )

else:
    temp_range = None

# HUMIDITY
if 'humidity' in df.columns:

    hum_min = int(df['humidity'].min())
    hum_max = int(df['humidity'].max())

    hum_range = st.sidebar.slider(
        "Humidity Range",
        hum_min,
        hum_max,
        (hum_min, hum_max)
    )

else:
    hum_range = None

# =========================================================
# APPLY FILTERS
# =========================================================
filtered = df.copy()

filtered = filtered[
    filtered['date'].dt.year == selected_year
]

filtered = filtered[
    filtered['common_name'] == selected_species
]

if selected_interval:

    filtered = filtered[
        filtered['interval_length']
        .astype(str)
        == selected_interval
    ]

# DATE RANGE
if len(date_range) == 2:

    start_date = pd.to_datetime(date_range[0])
    end_date = pd.to_datetime(date_range[1])

    filtered = filtered[
        (filtered['date'] >= start_date) &
        (filtered['date'] <= end_date)
    ]

# TEMPERATURE
if temp_range and 'temperature' in filtered.columns:

    filtered = filtered[
        filtered['temperature']
        .between(temp_range[0], temp_range[1])
    ]

# HUMIDITY
if hum_range and 'humidity' in filtered.columns:

    filtered = filtered[
        filtered['humidity']
        .between(hum_range[0], hum_range[1])
    ]

# =========================================================
# HEADER
# =========================================================
st.title("🦜 Bird Ecology Intelligence Platform")
st.caption(f"Loaded Dataset → {selected_dataset}")

# =========================================================
# DASHBOARD
# =========================================================
if menu == "📊 Dashboard":

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "📄 Records",
        len(filtered)
    )

    col2.metric(
        "🦜 Bird Count",
        int(filtered['initial_three_min_cnt'].sum())
    )

    col3.metric(
        "🌿 Unique Species",
        filtered['common_name'].nunique()
    )

    col4.metric(
        "📈 Avg Count",
        round(
            filtered['initial_three_min_cnt'].mean(),
            2
        )
    )

    st.markdown("---")

    # DAILY TREND
    daily = (
        filtered.groupby('date')
        ['initial_three_min_cnt']
        .sum()
        .reset_index()
    )

    fig = px.line(
        daily,
        x='date',
        y='initial_three_min_cnt',
        markers=True,
        title="📈 Daily Bird Activity"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # TOP SPECIES
    top_species = (
        df.groupby('common_name')
        ['initial_three_min_cnt']
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )

    fig2 = px.bar(
        top_species,
        x='common_name',
        y='initial_three_min_cnt',
        color='initial_three_min_cnt',
        text_auto=True,
        title="🏆 Top 10 Bird Species"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# =========================================================
# ECOSYSTEM COMPARISON
# =========================================================
elif menu == "🌿 Ecosystem Comparison":

    comparison = pd.DataFrame({

        "Ecosystem": ["Forest", "Grassland"],
        "Species": [220, 140],
        "Bird Count": [12000, 8500]

    })

    fig = px.bar(
        comparison,
        x='Ecosystem',
        y='Bird Count',
        color='Ecosystem',
        text_auto=True,
        title="🌿 Forest vs Grassland Comparison"
    )

    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.pie(
        comparison,
        values='Species',
        names='Ecosystem',
        title="🦜 Species Richness"
    )

    st.plotly_chart(fig2, use_container_width=True)

# =========================================================
# ADVANCED ANALYTICS
# =========================================================
elif menu == "📈 Advanced Analytics":

    analytics_df = filtered.copy()

    analytics_df['month'] = (
        analytics_df['date']
        .dt.month
    )

    monthly = (
        analytics_df.groupby('month')
        ['initial_three_min_cnt']
        .sum()
        .reset_index()
    )

    fig = px.area(
        monthly,
        x='month',
        y='initial_three_min_cnt',
        title="📈 Monthly Observation Trend"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # DYNAMIC SCATTER
    fig2 = px.scatter(
        analytics_df,
        x='temperature',
        y='humidity',
        size='initial_three_min_cnt',
        color='common_name',
        hover_name='common_name',
        title="🌦 Environmental Impact"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# =========================================================
# WEATHER ANALYTICS
# =========================================================
elif menu == "🌦 Weather Analytics":

    fig = px.scatter(
        filtered,
        x='temperature',
        y='initial_three_min_cnt',
        color='common_name',
        title="🌡 Temperature vs Bird Count"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    fig2 = px.scatter(
        filtered,
        x='humidity',
        y='initial_three_min_cnt',
        color='common_name',
        title="💧 Humidity vs Bird Count"
    )

    st.plotly_chart(
        fig2,
        use_container_width=True
    )

# =========================================================
# SPECIES INSIGHTS
# =========================================================
elif menu == "🦜 Species Insights":

    st.subheader(f"🦜 Insights for {selected_species}")

    st.dataframe(
        filtered,
        use_container_width=True
    )

    species_counts = (
        filtered.groupby('common_name')
        ['initial_three_min_cnt']
        .sum()
        .reset_index()
    )

    fig = px.treemap(
        species_counts,
        path=['common_name'],
        values='initial_three_min_cnt',
        title="🌿 Species Distribution"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =========================================================
# TEMPORAL HEATMAPS
# =========================================================
elif menu == "🔥 Temporal Heatmaps":

    temporal_df = filtered.copy()

    temporal_df['year'] = (
        temporal_df['date']
        .dt.year
    )

    temporal_df['month'] = (
        temporal_df['date']
        .dt.month
    )

    heatmap_data = (
        temporal_df.groupby(
            ['year', 'month']
        )
        ['initial_three_min_cnt']
        .sum()
        .reset_index()
    )

    fig = px.density_heatmap(
        heatmap_data,
        x='month',
        y='year',
        z='initial_three_min_cnt',
        text_auto=True,
        title="🔥 Year vs Month Heatmap"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =========================================================
# GEOGRAPHIC ANALYTICS
# =========================================================
elif menu == "📍 Geographic Analytics":

    geo_df = filtered.copy()

    if (
        'latitude' in geo_df.columns and
        'longitude' in geo_df.columns
    ):

        fig = px.scatter_mapbox(

            geo_df,

            lat='latitude',
            lon='longitude',

            size='initial_three_min_cnt',

            color='initial_three_min_cnt',

            hover_name='common_name',

            mapbox_style='open-street-map',

            zoom=4,

            title="📍 Bird Observation Hotspots"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    else:

        st.warning(
            "⚠ No geographic coordinates found."
        )

# =========================================================
# CONSERVATION INSIGHTS
# =========================================================
elif menu == "⚠ Conservation Insights":

    conservation_df = filtered.copy()

    species_counts = (
        conservation_df.groupby('common_name')
        ['initial_three_min_cnt']
        .sum()
        .reset_index()
    )

    low_species = species_counts.sort_values(
        by='initial_three_min_cnt'
    ).head(10)

    fig = px.bar(
        low_species,
        x='common_name',
        y='initial_three_min_cnt',
        color='initial_three_min_cnt',
        text_auto=True,
        title="🚨 Potential At-Risk Species"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

# =========================================================
# AI CHATBOT
# =========================================================
elif menu == "🤖 Bird AI Assistant":

    st.subheader("🤖 Bird Ecology AI Assistant")

    st.markdown("""
    ### 💡 Suggested Ecological Questions
    """)

    questions = [

        "Which species has highest observations?",
        "Show biodiversity distribution",
        "Compare monthly bird activity",
        "Show seasonal migration trend",
        "Temperature impact on bird activity",
        "Humidity impact on species behavior",
        "Show bird activity heatmap",
        "Identify high activity periods",
        "Compare ecosystem species richness",
        "Show environmental impact analysis"

    ]

    cols = st.columns(2)

    for idx, q in enumerate(questions):

        if cols[idx % 2].button(q):

            # TOP SPECIES
            if q == "Which species has highest observations?":

                top_species = (
                    df.groupby('common_name')
                    ['initial_three_min_cnt']
                    .sum()
                    .sort_values(ascending=False)
                    .head(10)
                    .reset_index()
                )

                fig = px.bar(
                    top_species,
                    x='common_name',
                    y='initial_three_min_cnt',
                    color='initial_three_min_cnt',
                    text_auto=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # BIODIVERSITY
            elif q == "Show biodiversity distribution":

                biodiversity = (
                    df.groupby('common_name')
                    ['initial_three_min_cnt']
                    .sum()
                    .reset_index()
                )

                fig = px.treemap(
                    biodiversity,
                    path=['common_name'],
                    values='initial_three_min_cnt'
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # MONTHLY TREND
            elif q == "Compare monthly bird activity":

                monthly_df = filtered.copy()

                monthly_df['month'] = (
                    monthly_df['date']
                    .dt.month
                )

                monthly = (
                    monthly_df.groupby('month')
                    ['initial_three_min_cnt']
                    .sum()
                    .reset_index()
                )

                fig = px.area(
                    monthly,
                    x='month',
                    y='initial_three_min_cnt'
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # MIGRATION
            elif q == "Show seasonal migration trend":

                migration = filtered.copy()

                migration['month'] = (
                    migration['date']
                    .dt.month
                )

                seasonal = (
                    migration.groupby('month')
                    ['initial_three_min_cnt']
                    .sum()
                    .reset_index()
                )

                fig = px.line(
                    seasonal,
                    x='month',
                    y='initial_three_min_cnt',
                    markers=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # TEMPERATURE
            elif q == "Temperature impact on bird activity":

                fig = px.scatter(
                    filtered,
                    x='temperature',
                    y='initial_three_min_cnt',
                    color='common_name'
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # HUMIDITY
            elif q == "Humidity impact on species behavior":

                fig = px.scatter(
                    filtered,
                    x='humidity',
                    y='initial_three_min_cnt',
                    color='common_name'
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # HEATMAP
            elif q == "Show bird activity heatmap":

                heatmap_df = filtered.copy()

                heatmap_df['month'] = (
                    heatmap_df['date']
                    .dt.month
                )

                heatmap = (
                    heatmap_df.groupby(
                        ['month', 'common_name']
                    )
                    ['initial_three_min_cnt']
                    .sum()
                    .reset_index()
                )

                fig = px.density_heatmap(
                    heatmap,
                    x='month',
                    y='common_name',
                    z='initial_three_min_cnt'
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # HIGH ACTIVITY
            elif q == "Identify high activity periods":

                activity = filtered.copy()

                activity['month'] = (
                    activity['date']
                    .dt.month
                )

                high_activity = (
                    activity.groupby('month')
                    ['initial_three_min_cnt']
                    .sum()
                    .reset_index()
                )

                fig = px.bar(
                    high_activity,
                    x='month',
                    y='initial_three_min_cnt',
                    color='initial_three_min_cnt',
                    text_auto=True
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # ECOSYSTEM
            elif q == "Compare ecosystem species richness":

                ecosystem_data = pd.DataFrame({

                    "Ecosystem": [
                        "Forest",
                        "Grassland"
                    ],

                    "Species": [
                        220,
                        140
                    ]

                })

                fig = px.pie(
                    ecosystem_data,
                    values='Species',
                    names='Ecosystem'
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            # ENVIRONMENT
            elif q == "Show environmental impact analysis":

                fig = px.scatter(
                    filtered,
                    x='temperature',
                    y='humidity',
                    size='initial_three_min_cnt',
                    color='common_name',
                    hover_name='common_name'
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

    # CUSTOM QUESTION
    st.markdown("---")

    user_query = st.text_input(
        "🔍 Ask Ecology Questions"
    )

    if user_query:

        st.success(f"Question: {user_query}")

        if "species" in user_query.lower():

            top_species = (
                df.groupby('common_name')
                ['initial_three_min_cnt']
                .sum()
                .sort_values(ascending=False)
                .head(10)
                .reset_index()
            )

            fig = px.bar(
                top_species,
                x='common_name',
                y='initial_three_min_cnt',
                color='initial_three_min_cnt'
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        elif "temperature" in user_query.lower():

            fig = px.scatter(
                filtered,
                x='temperature',
                y='initial_three_min_cnt',
                color='common_name'
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        elif "humidity" in user_query.lower():

            fig = px.scatter(
                filtered,
                x='humidity',
                y='initial_three_min_cnt',
                color='common_name'
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.info(
                "Try questions about biodiversity, migration, temperature, humidity or species activity."
            ) 