from recommendation import get_recommendations, generate_itinerary, load_places
from cost_prediction import load_cost_data, prepare_features, train_cost_model, predict_trip_cost
import os
import streamlit as st
import plotly.express as px

# PDF imports
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet
import io

# ---------------- PDF FUNCTION ----------------
def generate_pdf(destination, days, total_cost, itinerary):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer)
    elements = []

    styles = getSampleStyleSheet()

    elements.append(Paragraph(f"Smart Trip Plan - {destination}", styles["Heading1"]))
    elements.append(Spacer(1, 0.3 * inch))

    elements.append(Paragraph(f"Destination: {destination}", styles["Normal"]))
    elements.append(Paragraph(f"Days: {days}", styles["Normal"]))
    elements.append(Paragraph(f"Estimated Cost: ₹{total_cost}", styles["Normal"]))
    elements.append(Spacer(1, 0.3 * inch))

    for day, schedule in itinerary.items():
        elements.append(Paragraph(day, styles["Heading2"]))
        elements.append(Spacer(1, 0.2 * inch))

        for item in schedule:
            time = item["time"]
            place = item["place"]

            if "Lunch" in place:
                text = f"{time} - Lunch Break"
            else:
                text = f"{time} - {place}"

            elements.append(Paragraph(text, styles["Normal"]))

        elements.append(Spacer(1, 0.3 * inch))

    doc.build(elements)
    buffer.seek(0)
    return buffer


# ---------------- IMAGE MAP ----------------
IMAGE_MAP = {
    "Gateway of India": "images/gateway.jpg",
    "Marine Drive": "images/marine.jpg",
    "Juhu Beach": "images/juhu.jpg",
    "Elephanta Caves": "images/elephanta.jpg",
    "Haji Ali Dargah": "images/haji_ali.jpg",
    "Siddhivinayak Temple": "images/siddhivinayak.jpg",
    "Colaba Causeway": "images/colaba.jpg",
    "Sanjay Gandhi National Park": "images/sgnp.jpg",
    "Bandra Fort": "images/bandra_fort.jpg",
    "Chowpatty Beach": "images/chowpatty.jpg",
    "Film City": "images/film_city.jpg",
    "Shaniwar Wada": "images/shaniwar.jpg",
    "Aga Khan Palace": "images/aga_khan.jpg",
    "Sinhagad Fort": "images/sinhagad.jpg",
    "Khadakwasla Dam": "images/khadakwasla.jpg",
    "Okayama Garden": "images/okayama.jpg",
    "FC Road": "images/fc_road.jpg",
    "Pashan Lake": "images/pashan.jpg"
}

st.set_page_config(page_title="AI Smart Trip Planner", layout="wide")

# ---------------- STYLING ----------------
st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f172a, #1e293b);
}
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e293b, #0f172a);
}
img {
    height: 250px !important;
    object-fit: cover;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
# 🌍 Smart AI Trip Planner
### Plan smarter. Travel better. Powered by intelligent recommendations.
""")

# ---------------- LOAD DATA ----------------
df_places = load_places()
cities = sorted(df_places['city'].unique().tolist())

# ---------------- SIDEBAR ----------------
st.sidebar.header("✈️ Plan Your Trip")

destination = st.sidebar.selectbox("📍 Select Destination", cities)
days = st.sidebar.number_input("🗓️ Number of Days", 1, 15, 3)
budget = st.sidebar.number_input("💰 Budget (₹)", min_value=1000, step=500)

interests = st.sidebar.multiselect(
    "🎯 Select Interests",
    ["Beach", "History", "Nature", "Food", "Adventure"]
)

# ---------------- BUTTON ----------------
if st.sidebar.button("🚀 Generate Itinerary"):

    if not interests:
        st.warning("Please select at least one interest")
        st.stop()

    recommendations = get_recommendations(interests, destination, days)

    if recommendations.empty:
        st.warning("No places found for selected interests in this city.")
        st.stop()

    itinerary = generate_itinerary(recommendations, days)

    # -------- COST --------
    cost_df = load_cost_data()
    cost_df = prepare_features(cost_df)
    model = train_cost_model(cost_df)

    if destination in cost_df['city'].values:
        daily_cost = cost_df[cost_df['city'] == destination]['daily_cost'].values[0]
        total_cost = predict_trip_cost(model, daily_cost, days)
    else:
        total_cost = None

    # -------- TRIP OVERVIEW --------
    st.markdown("## ✈️ Trip Overview")

    col1, col2, col3 = st.columns(3)
    col1.metric("📍 Destination", destination)
    col2.metric("🗓️ Days", days)
    col3.metric("💰 Estimated Cost", f"₹{total_cost}" if total_cost else "N/A")

    st.markdown("---")

    # -------- ITINERARY --------
    st.markdown("## 🗺️ Your Travel Plan")

    for day, schedule in itinerary.items():
        st.subheader(day)

        # 🔥 RELAX DAY FIX
        if len(schedule) == 1 and "Lunch" in schedule[0]["place"]:
            st.markdown("""
            <div style="
                background: linear-gradient(145deg, #2c3e50, #1c2833);
                padding:25px;
                border-radius:16px;
                text-align:center;
                color:white;
                margin-bottom:20px;
            ">
                <h3>😌 Relax Day</h3>
                <p>Take a break, explore local food & enjoy your day</p>
            </div>
            """, unsafe_allow_html=True)
            continue

        for item in schedule:
            time = item["time"]
            place = item["place"]

            # 🍽 LUNCH CARD
            if "Lunch" in place:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(145deg, #34495e, #2c3e50);
                    padding:15px;
                    border-radius:12px;
                    margin-bottom:15px;
                    color:white;
                    text-align:center;
                ">
                    <h4>🍽 {time} – Lunch Break</h4>
                    <p>Explore local food & relax</p>
                </div>
                """, unsafe_allow_html=True)
                continue

            filtered = recommendations[
                recommendations['place_name'] == place
            ]

            if filtered.empty:
                continue

            place_data = filtered.iloc[0]
            image_path = IMAGE_MAP.get(place)

            col1, col2 = st.columns([1, 2])

            with col1:
                if image_path and os.path.exists(image_path):
                    st.image(image_path, use_container_width=True)
                else:
                    st.write("No Image")

            with col2:
                st.markdown(f"""
                <div style="
                    background: linear-gradient(145deg, #1e293b, #0f172a);
                    padding:20px;
                    border-radius:16px;
                    height:250px;
                    display:flex;
                    flex-direction:column;
                    justify-content:center;
                    color:white;
                ">
                    <h3>🕘 {time} – 📍 {place_data['place_name']}</h3>
                    <p><b>Category:</b> {place_data['category']}</p>
                    <p><b>Rating:</b> ⭐ {place_data['rating']}</p>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")

    # -------- PIE CHART --------
    if total_cost:
        city_data = cost_df[cost_df['city'] == destination].iloc[0]

        cost_breakdown = {
            "Hotel": city_data["hotel_cost"],
            "Food": city_data["food_cost"],
            "Transport": city_data["transport_cost"],
            "Attractions": city_data["attraction_cost"]
        }

        fig = px.pie(
            values=list(cost_breakdown.values()),
            names=list(cost_breakdown.keys()),
            hole=0.5
        )

        fig.update_layout(
            title="💰 Daily Cost Breakdown",
            paper_bgcolor="#0f172a",
            font=dict(color="white")
        )

        st.plotly_chart(fig, use_container_width=True)

    # -------- PDF --------
    st.markdown("## 📄 Download Your Trip Plan")

    pdf_file = generate_pdf(destination, days, total_cost, itinerary)

    st.download_button(
        label="📥 Download as PDF",
        data=pdf_file,
        file_name=f"{destination}_trip_plan.pdf",
        mime="application/pdf"
    )

    # -------- BUDGET --------
    st.markdown("## 💸 Budget Analysis")

    if total_cost:
        if budget < total_cost:
            st.warning(f"Your budget (₹{budget}) is lower than the estimated cost.")
        else:
            st.success("✅ Your budget covers the trip!")
    else:
        st.warning("Cost data not available.")