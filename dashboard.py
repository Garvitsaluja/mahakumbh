import streamlit as st
import pandas as pd
import plotly.express as px
import geopandas


st.set_page_config(
    page_title="Ujjain Kumbh Outbreak Detection",
    page_icon="🚨",
    layout="wide"
)

st.title("🚨 Ujjain Simhastha Epidemic Early Warning System")


@st.cache_data
def load_data():
    ts_data = pd.read_csv('analysis_timeseries_data.csv')
    ts_data['timestamp'] = pd.to_datetime(ts_data['timestamp'])
    
    hotspot_df = pd.read_csv('analysis_hotspot_data.csv')
    hotspot_df['case_count'] = hotspot_df['case_count'].fillna(0)
    
    gdf = geopandas.GeoDataFrame(
        hotspot_df, geometry=geopandas.points_from_xy(hotspot_df.longitude, hotspot_df.latitude)
    )
    return ts_data, gdf

ts_data, gdf = load_data()
analysis_date = pd.to_datetime(gdf['timestamp'].iloc[0])


st.sidebar.header("Dashboard Controls")
st.sidebar.info(
    "Use the filter below to inspect the time-series data for any camp. "
    "The map shows a snapshot of the day an outbreak was detected."
)
selected_camp = st.sidebar.selectbox(
    "Select a Camp to Inspect",
    options=sorted(ts_data['camp_id'].unique())
)



st.header(f"Daily Report for: {analysis_date.strftime('%d %B %Y')}")
col1, col2, col3 = st.columns(3)
total_cases_today = int(gdf['case_count'].sum())
hotspot_camps = int(gdf['hotspot'].sum())
highest_risk_camp = gdf.loc[gdf['case_count'].idxmax()]

col1.metric("Total GI Cases on this Day", f"{total_cases_today}")
col2.metric("Camps Identified as Hotspots", f"{hotspot_camps} 🔴")
col3.metric("Highest Risk Camp", f"{highest_risk_camp['camp_id']}")


st.subheader("Spatial Hotspot Analysis")
st.markdown("This map shows camps with a statistically significant cluster of high GI cases.")

fig_map = px.scatter_mapbox(
    gdf, lat="latitude", lon="longitude", color="hotspot", size="case_count",
    size_max=20, hover_name="camp_id",
    hover_data={"case_count": True, "hotspot": True, "latitude": False, "longitude": False},
    color_discrete_map={True: '#FF0000', False: '#0072B2'}, # Red for Hotspot, Blue for normal
    zoom=12.5, center={"lat": 23.18, "lon": 75.775},
    mapbox_style="carto-positron"
)
fig_map.update_layout(margin={"r":0,"t":0,"l":0,"b":0}, legend_title_text='Is Hotspot?')
st.plotly_chart(fig_map, use_container_width=True)


st.subheader(f"Anomaly Detection for GI Syndrome in: {selected_camp}")
st.markdown("This chart shows the daily case count against the calculated anomaly threshold. A red 'x' marks a day where cases were abnormally high.")

camp_data = ts_data[ts_data['camp_id'] == selected_camp]

fig_ts = px.line(camp_data, x='timestamp', y=['case_count', 'threshold'],
                 title=f"GI Case Counts for {selected_camp}",
                 labels={'value': 'Number of Cases', 'timestamp': 'Date'},
                 template='plotly_white')


anomalies = camp_data[camp_data['anomaly']]
if not anomalies.empty:
    fig_ts.add_trace(px.scatter(anomalies, x='timestamp', y='case_count', 
                                color_discrete_sequence=['red']).data[0])
    fig_ts.update_traces(marker=dict(size=10, symbol='x'),
                         selector=dict(mode='markers'))

st.plotly_chart(fig_ts, use_container_width=True)