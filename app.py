import streamlit as st
import core

st.set_page_config(page_title="Always Online, Never Okay", page_icon="📱")

@st.cache_resource
def load():
    return core.train_model("Raw_Dataset.xlsx")

core.MODEL = load()

st.title("📱 Always Online, Never Okay")
st.caption("A short check-in on social media use and FoMO, with ideas to feel better. A screening aid, not a diagnosis. Your answers are not stored.")

with st.form("q"):
    c1, c2 = st.columns(2)
    gender = c1.selectbox("Gender", ["Male", "Female"])
    age = c2.selectbox("Age group", ["Below 20", "21 to 25", "Above 25"], index=1)
    opts = {1: "1 - Very rarely", 2: "2 - Rarely", 3: "3 - Sometimes", 4: "4 - Often", 5: "5 - Very often"}
    st.markdown("**In the last year, how often have you...**")
    bs = [st.select_slider(q, options=[1, 2, 3, 4, 5], value=3, format_func=lambda x: opts[x], key=f"b{i}")
          for i, q in enumerate(core.BSMAS_Q)]
    tr = {1: "1 - Never true", 2: "2 - Rarely true", 3: "3 - Sometimes true", 4: "4 - True fairly often", 5: "5 - True all the time"}
    st.markdown("**How true is each statement for you?**")
    fo = [st.select_slider(q, options=[1, 2, 3, 4, 5], value=3, format_func=lambda x: tr[x], key=f"f{i}")
          for i, q in enumerate(core.FOMO_Q)]
    go = st.form_submit_button("Get my results")

if go:
    r = core.analyse(bs, fo, gender, age)
    a, b, c = st.columns(3)
    a.metric("Social media dependence (6-30)", r["bsmas_total"], r["bsmas_level"], delta_color="off")
    b.metric("FoMO (5-25)", r["fomo_total"], r["fomo_level"], delta_color="off")
    c.metric("Depressive-symptom risk", r["tier"])
    st.subheader("Suggestions for you")
    for title, advice in r["recommendations"]:
        with st.expander(title, expanded=True):
            st.write(advice)
    st.warning("This is a screening aid, not a diagnosis. If you often feel low, anxious or overwhelmed, talk to a trusted person, counsellor or doctor. "
               "If you are in crisis, contact your local emergency number or a crisis helpline right away.")
