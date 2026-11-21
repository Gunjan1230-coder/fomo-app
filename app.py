import datetime as dt
import plotly.graph_objects as go
import streamlit as st
import core

st.set_page_config(page_title="Always Online, Never Okay", page_icon="📱", layout="wide", initial_sidebar_state="expanded")

# ------------------------------------------------------------------ data / model (cached)
@st.cache_resource
def load_model():
    return core.train_model("Raw_Dataset.xlsx")

@st.cache_data
def load_reference():
    return core.reference_totals("Raw_Dataset.xlsx")

core.MODEL = load_model()
REF = load_reference()

# ------------------------------------------------------------------ style
st.markdown("""
<style>
.hero{padding:2.2rem 2rem;border-radius:22px;background:linear-gradient(135deg,#4f46e5 0%,#7c3aed 45%,#ec4899 100%);color:#fff;margin-bottom:1.2rem}
.hero h1{margin:0;font-size:2.4rem;line-height:1.15;color:#fff}
.hero p{margin:.5rem 0 0;font-size:1.05rem;opacity:.92;color:#fff}
.chips span{display:inline-block;background:rgba(255,255,255,.18);border-radius:999px;padding:.2rem .8rem;margin:.8rem .4rem 0 0;font-size:.85rem;color:#fff}
.steps{display:flex;gap:.5rem;margin:.2rem 0 1rem}
.step{flex:1;text-align:center;padding:.55rem .3rem;border-radius:12px;font-size:.9rem;border:1px solid rgba(128,128,128,.35);opacity:.65}
.step.on{background:linear-gradient(90deg,#6366f1,#8b5cf6);color:#fff;border-color:transparent;opacity:1;font-weight:600}
.step.done{border-color:#22c55e;opacity:1}
.card{border-radius:16px;padding:1rem 1.2rem;border:1px solid rgba(128,128,128,.3);margin-bottom:.8rem;background:rgba(128,128,128,.06)}
.card h4{margin:0 0 .3rem}
.badge{display:inline-block;border-radius:999px;padding:.1rem .7rem;font-size:.75rem;font-weight:600;margin-right:.4rem;color:#fff}
.b-high{background:#ef4444}.b-mid{background:#f59e0b}.b-low{background:#22c55e}.b-info{background:#6366f1}
.qtext{font-size:1.02rem;font-weight:600;margin:.9rem 0 .1rem}
.support{border-left:5px solid #ef4444;padding:.8rem 1rem;border-radius:10px;background:rgba(239,68,68,.09);margin:.6rem 0}
.good{border-left:5px solid #22c55e;padding:.8rem 1rem;border-radius:10px;background:rgba(34,197,94,.09);margin:.6rem 0}
.small{font-size:.85rem;opacity:.8}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ state
STEPS = ["About you", "Your habits", "FoMO check", "Results"]
FREQ = {1: "Very rarely", 2: "Rarely", 3: "Sometimes", 4: "Often", 5: "Very often"}
TRUE = {1: "Never true", 2: "Rarely true", 3: "Sometimes true", 4: "Fairly often true", 5: "Always true"}
BS_LABELS = ["Preoccupation", "Urge for more", "Escape mood", "Failed cutting down", "Restless without it", "Harms studies"]
FO_LABELS = ["Need to share", "Fear of missing out", "Anxious offline", "Can't relax / sleep", "Digital burnout"]
HELP_LINES = "Add your country's helpline / campus counselling contact here."   # <-- EDIT ME

if "step" not in st.session_state:
    st.session_state.step = 0
if "A" not in st.session_state:
    st.session_state.A = {"gender": "Male", "age": "21 to 25", "bs": [3] * 6, "fo": [3] * 5}
A = st.session_state.A

def go_to(n):
    st.session_state.step = n

def restart():
    st.session_state.step = 0
    st.session_state.A = {"gender": "Male", "age": "21 to 25", "bs": [3] * 6, "fo": [3] * 5}
    for k in list(st.session_state.keys()):
        if k.startswith("chk_"):
            del st.session_state[k]

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.header("About this tool")
    st.write("A short, private check-in on **social media habits** and **FoMO** (fear of missing out), "
             "with a personalised plan of healthy habits. Takes about 3 minutes.")
    st.markdown("**How it works**")
    st.markdown("1. You answer 13 quick questions\n2. A model trained on a survey of **380 university students** estimates how your habits compare\n3. You get a tailored action plan")
    st.caption("Nothing you enter is saved or sent anywhere. It lives only in this browser session.")
    with st.expander("Need support now?"):
        st.write("If you feel overwhelmed, low or unsafe, please talk to someone you trust, a counsellor or a doctor. "
                 "In an emergency contact your local emergency number.")
        st.write(HELP_LINES)
    st.caption("Screening aid for awareness only. Not a medical diagnosis.")

# ------------------------------------------------------------------ hero + stepper
st.markdown("""
<div class="hero"><h1>📱 Always Online, Never Okay</h1>
<p>Unmasking the mental toll of FoMO and digital addiction, and what you can do about it.</p>
<div class="chips"><span>🔒 Private</span><span>⏱ 3 minutes</span><span>🎯 Personalised plan</span></div></div>
""", unsafe_allow_html=True)

step = st.session_state.step
html = '<div class="steps">'
for i, name in enumerate(STEPS):
    cls = "on" if i == step else ("done" if i < step else "")
    mark = "✓ " if i < step else f"{i + 1}. "
    html += f'<div class="step {cls}">{mark}{name}</div>'
st.markdown(html + "</div>", unsafe_allow_html=True)
st.progress(step / (len(STEPS) - 1))

# ------------------------------------------------------------------ helpers
def question_block(options, labels, answers, prefix, texts):
    for i, q in enumerate(texts):
        st.markdown(f'<div class="qtext">{i + 1}. {q}</div>', unsafe_allow_html=True)
        answers[i] = st.radio(q, options, index=answers[i] - 1, format_func=lambda x: labels[x],
                              horizontal=True, key=f"{prefix}{i}", label_visibility="collapsed")

def gauge(value, lo, hi, title, bands, suffix=""):
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, number={"suffix": suffix},
        title={"text": title, "font": {"size": 15}},
        gauge={"axis": {"range": [lo, hi]}, "bar": {"color": "#4f46e5", "thickness": 0.28},
               "steps": [{"range": [a, b], "color": c} for a, b, c in bands]}))
    fig.update_layout(height=230, margin=dict(l=25, r=25, t=60, b=10), paper_bgcolor="rgba(0,0,0,0)")
    return fig

G, Y, R = "rgba(34,197,94,.35)", "rgba(245,158,11,.35)", "rgba(239,68,68,.35)"

# ------------------------------------------------------------------ steps
if step == 0:
    st.subheader("Let's start with a little about you")
    c1, c2 = st.columns(2)
    A["gender"] = c1.selectbox("Gender", ["Male", "Female"], index=["Male", "Female"].index(A["gender"]))
    A["age"] = c2.selectbox("Age group", ["Below 20", "21 to 25", "Above 25"],
                            index=["Below 20", "21 to 25", "Above 25"].index(A["age"]))
    st.info("Be honest, not perfect. There are no right or wrong answers, and nothing is stored.")
    st.button("Next ➜", type="primary", on_click=go_to, args=(1,))

elif step == 1:
    st.subheader("Your social media habits")
    st.caption("Thinking about the **last year**, how often have you…")
    question_block([1, 2, 3, 4, 5], FREQ, A["bs"], "b", core.BSMAS_Q)
    st.write("")
    b1, b2, _ = st.columns([1, 1, 4])
    b1.button("⬅ Back", on_click=go_to, args=(0,))
    b2.button("Next ➜", type="primary", on_click=go_to, args=(2,))

elif step == 2:
    st.subheader("FoMO check")
    st.caption("How true is each statement for you?")
    question_block([1, 2, 3, 4, 5], TRUE, A["fo"], "f", core.FOMO_Q)
    st.write("")
    b1, b2, _ = st.columns([1, 1, 4])
    b1.button("⬅ Back", on_click=go_to, args=(1,))
    b2.button("See my results ✨", type="primary", on_click=go_to, args=(3,))

else:
    r = core.analyse(A["bs"], A["fo"], A["gender"], A["age"])
    pct = round(sum(1 for t in REF if t < r["bsmas_total"]) / len(REF) * 100)
    badge = {"Low": "b-low", "Moderate": "b-mid", "High": "b-high", "Very high": "b-high", "Lower": "b-low", "Higher": "b-high"}

    st.subheader("Your results")
    t1, t2, t3, t4 = st.tabs(["📊 Overview", "🧭 Your profile", "✅ Action plan", "📄 Report"])

    # ---- Overview
    with t1:
        g1, g2, g3 = st.columns(3)
        g1.plotly_chart(gauge(r["bsmas_total"], 6, 30, "Social media dependence",
                              [(6, 12, G), (12, 18, Y), (18, 24, "rgba(249,115,22,.35)"), (24, 30, R)]), use_container_width=True)
        g2.plotly_chart(gauge(r["fomo_total"], 5, 25, "FoMO",
                              [(5, 10, G), (10, 17, Y), (17, 25, R)]), use_container_width=True)
        g3.plotly_chart(gauge(round(r["prob"] * 100), 0, 100, "Wellbeing risk signal",
                              [(0, 30, G), (30, 60, Y), (60, 100, R)], suffix="%"), use_container_width=True)
        st.markdown(
            f'<span class="badge {badge[r["bsmas_level"]]}">Dependence: {r["bsmas_level"]}</span>'
            f'<span class="badge {badge[r["fomo_level"]]}">FoMO: {r["fomo_level"]}</span>'
            f'<span class="badge {badge[r["tier"]]}">Risk signal: {r["tier"]}</span>', unsafe_allow_html=True)
        st.caption("The risk signal is the estimated likelihood that students with answers like yours reported higher depressive "
                   "symptoms (PHQ-9 of 10 or more) in the survey. It reflects a statistical pattern, not a diagnosis, and not cause and effect.")
        if r["tier"] == "Higher":
            st.markdown('<div class="support"><b>Your answers resemble students who reported more low mood.</b> '
                        'That does not mean something is wrong with you, but it is a good moment to talk to someone you trust, '
                        'a counsellor or a doctor. You do not have to handle this alone.</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="good"><b>Your pattern looks fairly balanced.</b> Keep protecting your sleep, movement and offline time.</div>',
                        unsafe_allow_html=True)

        st.markdown("##### How you compare with surveyed students")
        fig = go.Figure(go.Histogram(x=REF, nbinsx=25, marker_color="#8b5cf6", opacity=.8))
        fig.add_vline(x=r["bsmas_total"], line_width=3, line_color="#ef4444",
                      annotation_text="You", annotation_position="top")
        fig.update_layout(height=280, margin=dict(l=20, r=20, t=30, b=30), paper_bgcolor="rgba(0,0,0,0)",
                          xaxis_title="Social media dependence score (6-30)", yaxis_title="Students", bargap=.05)
        st.plotly_chart(fig, use_container_width=True)
        st.write(f"Your dependence score is higher than about **{pct}%** of the 380 surveyed Bangladeshi university students.")

    # ---- Profile
    with t2:
        st.markdown("##### Where your habits stand out")
        labels = BS_LABELS + FO_LABELS
        vals = [(v - 1) / 4 * 100 for v in A["bs"] + A["fo"]]
        fig = go.Figure(go.Scatterpolar(r=vals + vals[:1], theta=labels + labels[:1], fill="toself",
                                        line_color="#6366f1", fillcolor="rgba(99,102,241,.3)"))
        fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100], showticklabels=False)), height=460,
                          margin=dict(l=60, r=60, t=30, b=30), paper_bgcolor="rgba(0,0,0,0)", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
        top = sorted(zip(labels, A["bs"] + A["fo"]), key=lambda x: -x[1])[:3]
        st.write("**Strongest patterns:** " + ", ".join(f"{n} ({v}/5)" for n, v in top))

    # ---- Action plan
    with t3:
        st.markdown("##### Your personalised plan")
        for i, (title, advice) in enumerate(r["recommendations"]):
            tag = '<span class="badge b-high">Start here</span>' if i < 2 else '<span class="badge b-info">Next</span>'
            st.markdown(f'<div class="card">{tag}<h4>{title}</h4>{advice}</div>', unsafe_allow_html=True)

        st.markdown("##### 🏁 Your 7-day challenge")
        st.caption("Pick up to 3 habits and tick them off each day.")
        habits = [t for t, _ in r["recommendations"] if t not in ("Talk to someone",)][:3]
        today = dt.date.today()
        days = [(today + dt.timedelta(days=i)).strftime("%a") for i in range(7)]
        done = total = 0
        head = st.columns([3] + [1] * 7)
        for c, d in zip(head[1:], days):
            c.markdown(f"**{d}**")
        for h_i, h in enumerate(habits):
            row = st.columns([3] + [1] * 7)
            row[0].write(h)
            for d_i in range(7):
                ok = row[d_i + 1].checkbox(f"{h} {days[d_i]}", key=f"chk_{h_i}_{d_i}", label_visibility="collapsed")
                done += int(ok); total += 1
        if total:
            st.progress(done / total)
            st.caption(f"{done} of {total} ticks completed")
            if done == total:
                st.balloons()

    # ---- Report
    with t4:
        lines = ["ALWAYS ONLINE, NEVER OKAY - MY CHECK-IN", f"Date: {dt.date.today()}", "",
                 f"Social media dependence: {r['bsmas_total']}/30 ({r['bsmas_level']}), higher than ~{pct}% of surveyed students",
                 f"FoMO: {r['fomo_total']}/25 ({r['fomo_level']})",
                 f"Wellbeing risk signal: {r['tier']} (~{round(r['prob'] * 100)}%)", "", "MY PLAN"]
        lines += [f"{i + 1}. {t}: {a}" for i, (t, a) in enumerate(r["recommendations"])]
        lines += ["", "This is a screening aid for awareness only, not a medical diagnosis. If you often feel low or overwhelmed, "
                      "talk to a trusted person, a counsellor or a doctor."]
        report = "\n".join(lines)
        st.text_area("Your summary", report, height=360)
        st.download_button("⬇ Download summary", report, file_name="my_checkin_summary.txt", type="primary")

    st.divider()
    c1, c2, _ = st.columns([1, 1, 4])
    c1.button("⬅ Edit answers", on_click=go_to, args=(2,))
    c2.button("🔄 Start over", on_click=restart)
    st.markdown('<p class="small">Trained on a cross-sectional survey of 380 university students in Bangladesh '
                '(Mosharrafa, Akther &amp; Siddique, 2024). Results show associations, not causes. Not medical advice.</p>',
                unsafe_allow_html=True)
