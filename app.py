##Basic App Setup
import streamlit as st
import pandas as pd
import openai

st.set_page_config(page_title="AI Growth Experiment Engine", layout="wide")
st.title(" AI Growth Experiment Engine for EdTech")
st.caption("Identify funnel drop-offs and generate AI-powered growth experiments")

##Load Funnel Data
df = pd.read_csv("data/funnel_data.csv")

df["conversion_rate"] = df["users"].pct_change().fillna(1) * 100
df["drop_off"] = 100 - df["conversion_rate"]

##KPI Metrics
col1, col2, col3 = st.columns(3)

col1.metric("Visitors", df.iloc[0]["users"])
col2.metric("Paid Users", df.iloc[-1]["users"])
col3.metric(
    "Overall Conversion",
    f"{round((df.iloc[-1]['users']/df.iloc[0]['users'])*100,2)}%"
)

##Funnel Dashboard
st.subheader("Funnel Performance")
st.bar_chart(df, x="stage", y="users")

##Drop-off Detection
st.subheader(" Drop-off Analysis")
st.line_chart(df, x="stage", y="drop_off")

worst = df.loc[df["drop_off"].idxmax()]
st.warning(
    f"Highest drop-off at **{worst['stage']}** "
    f"({round(worst['drop_off'],2)}%)"
)

##AI Experiment Generator

st.subheader(" AI Growth Experiment Generator")

api_key = st.text_input("Enter OpenAI API Key", type="password")

if st.button("Generate Experiment"):
    if not api_key:
        st.error("Please enter API key")
    else:
        openai.api_key = api_key

        funnel_text = df[["stage", "users"]].to_string(index=False)

        with open("prompts/growth_experiments.txt") as f:
            prompt = f.read().format(funnel_data=funnel_text)

        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        st.success("AI Suggested Experiment")
        st.write(response.choices[0].message.content)

##A/B Test Simulator
st.subheader(" A/B Test Simulator")

current = st.number_input("Current Conversion (%)", value=10.0)
lift = st.number_input("Expected Lift (%)", value=4.0)

if st.button("Simulate Test"):
    st.metric(
        "Projected Conversion",
        f"{current + lift}%",
        f"+{lift}%"
    )

