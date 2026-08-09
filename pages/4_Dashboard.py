import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 TalentIQ Dashboard")

score = st.session_state.get("score", 0)
matched = st.session_state.get("matched", [])
missing = st.session_state.get("missing", [])
candidate = st.session_state.get("candidate", {})

total = len(matched) + len(missing)

col1, col2, col3, col4 = st.columns(4)

col1.metric("ATS Score", f"{score}%")
col2.metric("Matched Skills", len(matched))
col3.metric("Missing Skills", len(missing))
col4.metric("Total Skills", total)

st.divider()

st.subheader("👤 Candidate Information")

c1, c2 = st.columns(2)

with c1:
    st.success(f"Name : {candidate.get('Name','')}")

    st.success(f"Email : {candidate.get('Email','')}")

with c2:
    st.success(f"Phone : {candidate.get('Phone','')}")

    st.success(f"Skills : {len(candidate.get('Skills',[]))}")

left, right = st.columns(2)

with left:

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={"suffix":"%"},
        gauge={
            "axis":{"range":[0,100]},
            "bar":{"color":"green"},
            "steps":[
                {"range":[0,50],"color":"red"},
                {"range":[50,80],"color":"orange"},
                {"range":[80,100],"color":"lightgreen"}
            ]
        }
    ))

    st.subheader("ATS Score")

    st.plotly_chart(fig, use_container_width=True)

with right:

    fig = px.pie(
        values=[len(matched), len(missing)],
        names=["Matched","Missing"],
        hole=0.5,
        title="Skill Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

st.divider()

left, right = st.columns(2)

with left:

    st.subheader("✅ Matched Skills")

    if matched:
        for skill in matched:
            st.success(skill)
    else:
        st.info("No matched skills")

with right:

    st.subheader("❌ Missing Skills")

    if missing:
        for skill in missing:
            st.error(skill)
    else:
        st.success("No missing skills")


st.divider()

st.subheader("💡 HR Recommendation")

if score >= 80:
    st.success("Excellent Candidate. Strongly Recommended for Interview.")

elif score >= 60:
    st.warning("Good Candidate. Recommended after Technical Evaluation.")

else:
    st.error("Candidate needs to improve skills before shortlisting.")