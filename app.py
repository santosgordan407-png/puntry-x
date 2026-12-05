
import streamlit as st
from model import predict_match

st.set_page_config(
    page_title="PUNTRY X",
    page_icon="⚽",
    layout="wide"
)

st.title("⚽ PUNTRY X")
st.subheader("AI FOOTBALL PREDICTION ENGINE")
st.write("ENTER TEAM STATISTICS TO GENERATE MATCH PREDICTIONS.")

def team_inputs(team, key):
    st.markdown(f"### {team}")
    return {
        "last5_scored": st.number_input(
            "Goals scored per match - last 5",
            min_value=0.0, value=1.5, key=f"{key}a"
        ),
        "last10_scored": st.number_input(
            "Goals scored per match - last 10",
            min_value=0.0, value=1.4, key=f"{key}b"
        ),
        "season_scored": st.number_input(
            "Season goals scored per match",
            min_value=0.0, value=1.5, key=f"{key}c"
        ),
        "last5_conceded": st.number_input(
            "Goals conceded per match - last 5",
            min_value=0.0, value=1.0, key=f"{key}d"
        ),
        "last10_conceded": st.number_input(
            "Goals conceded per match - last 10",
            min_value=0.0, value=1.1, key=f"{key}e"
        ),
        "season_conceded": st.number_input(
            "Season goals conceded per match",
            min_value=0.0, value=1.2, key=f"{key}f"
        ),
    }

home_name = st.text_input("HOME TEAM", "Home Team")
away_name = st.text_input("AWAY TEAM", "Away Team")

col1, col2 = st.columns(2)

with col1:
    home_stats = team_inputs("HOME TEAM", "home")

with col2:
    away_stats = team_inputs("AWAY TEAM", "away")

st.markdown("### LEAGUE AVERAGES")

col3, col4 = st.columns(2)

with col3:
    league_home = st.number_input(
        "Average home goals",
        min_value=0.1, value=1.45
    )

with col4:
    league_away = st.number_input(
        "Average away goals",
        min_value=0.1, value=1.15
    )

if st.button("PREDICT MATCH", type="primary"):
    try:
        result = predict_match(
            home_stats,
            away_stats,
            league_home,
            league_away
        )

        st.success(f"{home_name} VS {away_name}")

        st.metric(
            "EXPECTED SCORE GOALS",
            f'{result["expected_home_goals"]} - '
            f'{result["expected_away_goals"]}'
        )

        st.markdown("### GOAL MARKET PROBABILITIES")

        for market, probability in result["markets"].items():
            st.write(
                f"**{market.upper()}** — "
                f"{probability:.1%}"
            )

        st.markdown("### MARKETS AT OR ABOVE 80%")

        if result["qualifying_markets"]:
            for market, probability in result["qualifying_markets"].items():
                st.write(f"✅ {market.upper()} — {probability:.1%}")
        else:
            st.warning("NO MARKET REACHED THE 80% THRESHOLD.")

        st.markdown("### TOP 5 EXACT SCORELINES")

        for item in result["top_scorelines"]:
            st.write(
                f'{item["score"]} — '
                f'{item["probability"]:.2%}'
            )

    except Exception as error:
        st.error(f"Prediction error: {error}")
