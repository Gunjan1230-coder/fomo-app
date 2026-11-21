import datetime as dt
from collections import Counter
from html import escape

import plotly.graph_objects as go
import streamlit as st
import core

st.set_page_config(page_title="Always Online, Never Okay", page_icon="📱", layout="wide",
                   initial_sidebar_state="expanded")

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
@keyframes flow{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes floaty{0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-12px) rotate(6deg)}}
@keyframes pop{0%{transform:scale(.85);opacity:0}100%{transform:scale(1);opacity:1}}
@keyframes wiggle{0%,100%{transform:rotate(0)}25%{transform:rotate(-12deg)}75%{transform:rotate(12deg)}}

.stApp{background-image:radial-gradient(circle at 8% 0%,rgba(124,58,237,.20),transparent 38%),
radial-gradient(circle at 95% 8%,rgba(236,72,153,.17),transparent 36%),
radial-gradient(circle at 50% 100%,rgba(6,182,212,.14),transparent 40%);background-attachment:fixed}
.block-container{padding-top:2rem;max-width:1200px}

.hero{position:relative;overflow:hidden;padding:2.4rem 2.2rem;border-radius:28px;color:#fff;margin-bottom:1.2rem;
background:linear-gradient(120deg,#6366f1,#8b5cf6,#ec4899,#f97316,#8b5cf6);background-size:300% 300%;animation:flow 12s ease infinite;
box-shadow:0 18px 45px rgba(124,58,237,.35)}
.hero h1{margin:0;font-size:2.6rem;line-height:1.15;color:#fff;font-weight:800}
.hero p{margin:.6rem 0 0;font-size:1.1rem;color:#fff;opacity:.95;max-width:640px}
.hero .float{position:absolute;font-size:2.4rem;animation:floaty 5s ease-in-out infinite;opacity:.9}
.chips span{display:inline-block;background:rgba(255,255,255,.22);backdrop-filter:blur(4px);border-radius:999px;padding:.3rem .9rem;margin:.9rem .4rem 0 0;font-size:.9rem;color:#fff;font-weight:600}

.steps{display:flex;gap:.6rem;margin:.2rem 0 .8rem;flex-wrap:wrap}
.step{flex:1;min-width:110px;text-align:center;padding:.65rem .4rem;border-radius:16px;font-size:.95rem;border:2px dashed rgba(128,128,128,.35);opacity:.7;transition:all .2s}
.step.on{background:linear-gradient(90deg,#6366f1,#ec4899);color:#fff;border:2px solid transparent;opacity:1;font-weight:700;transform:scale(1.04);box-shadow:0 8px 20px rgba(236,72,153,.35)}
.step.done{border:2px solid #22c55e;background:rgba(34,197,94,.12);opacity:1}

.bubble{display:flex;gap:.9rem;align-items:center;padding:1rem 1.2rem;border-radius:20px;margin:.4rem 0 1.1rem;
background:linear-gradient(135deg,rgba(99,102,241,.16),rgba(236,72,153,.14));border:1.5px solid rgba(139,92,246,.35);animation:pop .4s ease}
.bubble .face{font-size:2.4rem;animation:wiggle 2.5s ease-in-out infinite;display:inline-block}
.bubble b{font-size:1.05rem}

.qcard{display:flex;gap:.8rem;align-items:center;margin:1.1rem 0 .3rem;padding:.8rem 1rem;border-radius:16px;
background:rgba(128,128,128,.08);border-left:6px solid #8b5cf6;animation:pop .35s ease}
.qcard .qe{font-size:1.7rem}
.qcard .qt{font-size:1.02rem;font-weight:600}
.qcard .qn{font-size:.75rem;font-weight:700;color:#8b5cf6;text-transform:uppercase;letter-spacing:.08em}

.vibe{display:inline-block;margin:1rem 0 .4rem;padding:.55rem 1.1rem;border-radius:999px;font-weight:700;color:#fff;
background:linear-gradient(90deg,#06b6d4,#8b5cf6);box-shadow:0 6px 16px rgba(139,92,246,.35)}

.result-hero{display:flex;gap:1.4rem;align-items:center;padding:1.6rem 1.8rem;border-radius:26px;color:#fff;margin:.4rem 0 1.2rem;
background:linear-gradient(120deg,#7c3aed,#ec4899,#f59e0b);background-size:250% 250%;animation:flow 10s ease infinite;box-shadow:0 14px 36px rgba(236,72,153,.35)}
.result-hero .big{font-size:4.2rem;animation:floaty 4s ease-in-out infinite}
.result-hero h2{margin:0;color:#fff;font-size:1.9rem;font-weight:800}
.result-hero p{margin:.3rem 0 0;color:#fff;opacity:.95;font-size:1.05rem}

.card{border-radius:20px;padding:1rem 1.3rem;border:1.5px solid rgba(128,128,128,.25);margin-bottom:.9rem;background:rgba(128,128,128,.07);
transition:transform .18s,box-shadow .18s;animation:pop .4s ease}
.card:hover{transform:translateY(-4px);box-shadow:0 12px 26px rgba(124,58,237,.25);border-color:#8b5cf6}
.card .em{font-size:2rem;float:right;margin-left:.8rem}
.card h4{margin:.3rem 0 .3rem}
.card.start{border-left:7px solid #f43f5e}.card.next{border-left:7px solid #6366f1}

.badge{display:inline-block;border-radius:999px;padding:.2rem .85rem;font-size:.8rem;font-weight:700;margin:.2rem .4rem .2rem 0;color:#fff}
.b-high{background:#f43f5e}.b-mid{background:#f59e0b}.b-low{background:#22c55e}.b-info{background:#6366f1}
.center{text-align:center}

.support{border-left:6px solid #a855f7;padding:.9rem 1.1rem;border-radius:16px;background:rgba(168,85,247,.12);margin:.6rem 0;animation:pop .4s ease}
.good{border-left:6px solid #22c55e;padding:.9rem 1.1rem;border-radius:16px;background:rgba(34,197,94,.12);margin:.6rem 0;animation:pop .4s ease}

.medal{display:inline-block;padding:.55rem 1rem;border-radius:16px;margin:.25rem .4rem .25rem 0;font-weight:700;
background:linear-gradient(135deg,rgba(251,146,60,.22),rgba(244,63,94,.2));border:1.5px solid rgba(244,63,94,.4)}
.flag{display:inline-block;padding:.45rem .9rem;border-radius:16px;margin:.25rem .4rem .25rem 0;font-weight:600;
background:rgba(34,197,94,.14);border:1.5px solid rgba(34,197,94,.4)}
.xp{height:18px;border-radius:999px;background:rgba(128,128,128,.22);overflow:hidden;margin:.4rem 0}
.xp>div{height:100%;border-radius:999px;background:linear-gradient(90deg,#22c55e,#facc15,#f43f5e);transition:width .4s}

/* pill-style radio answers */
div[data-testid="stRadio"] div[role="radiogroup"]{gap:.45rem;flex-wrap:wrap}
div[data-testid="stRadio"] label[data-baseweb="radio"]{background:rgba(128,128,128,.10);border:1.6px solid rgba(128,128,128,.28);
border-radius:999px;padding:.4rem 1rem;margin:0;transition:all .15s;cursor:pointer}
div[data-testid="stRadio"] label[data-baseweb="radio"]>div:first-child{display:none}
div[data-testid="stRadio"] label[data-baseweb="radio"]:hover{transform:translateY(-3px) scale(1.04);border-color:#8b5cf6;box-shadow:0 6px 14px rgba(139,92,246,.3)}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked){background:linear-gradient(90deg,#6366f1,#ec4899);border-color:transparent;box-shadow:0 6px 16px rgba(236,72,153,.4)}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) *{color:#fff!important;font-weight:700}

/* buttons + tabs */
.stButton>button,.stDownloadButton>button{border-radius:999px;padding:.55rem 1.4rem;font-weight:700;transition:all .15s;border:1.5px solid rgba(139,92,246,.5)}
.stButton>button:hover,.stDownloadButton>button:hover{transform:translateY(-3px) scale(1.04);box-shadow:0 8px 20px rgba(139,92,246,.4)}
.stButton>button[kind="primary"],.stDownloadButton>button[kind="primary"]{background:linear-gradient(90deg,#6366f1,#ec4899);color:#fff;border:none}
button[data-baseweb="tab"]{font-size:1.02rem;font-weight:700;border-radius:14px 14px 0 0}

/* welcome page + about-you cards */
.welcome{position:relative;text-align:center;padding:1.8rem 1.4rem;border-radius:26px;margin:.2rem 0 1.1rem;
background:linear-gradient(135deg,rgba(99,102,241,.20),rgba(236,72,153,.18),rgba(251,146,60,.16));border:2px dashed rgba(139,92,246,.45);animation:pop .45s ease}
.welcome h2{margin:.3rem 0 .2rem;font-size:2rem;font-weight:800}
.welcome p{margin:0;opacity:.9;font-size:1.05rem}
.stickers{font-size:2.3rem;letter-spacing:.5rem}
.stickers span{display:inline-block;animation:floaty 4s ease-in-out infinite}
.stickers span:nth-child(2){animation-delay:.5s}.stickers span:nth-child(3){animation-delay:1s}
.stickers span:nth-child(4){animation-delay:1.5s}.stickers span:nth-child(5){animation-delay:2s}
.sec{display:flex;align-items:center;gap:.7rem;margin:.1rem 0 .5rem}
.sec .se{font-size:1.9rem;display:inline-block;animation:wiggle 3s ease-in-out infinite}
.sec .st{font-size:1.15rem;font-weight:800}
.sec .ss{font-size:.82rem;opacity:.7}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:22px!important;background:rgba(128,128,128,.06);border-color:rgba(139,92,246,.35)!important}
div[data-testid="stTextInput"] input{font-size:1.25rem;border-radius:16px;padding:.7rem 1rem;border:2px solid rgba(139,92,246,.5)}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ constants
STEPS = ["👋 Welcome", "🙋 About you", "📱 Habits", "😵 FoMO", "🎉 Results"]
FREQ = {1: "😴 Very rarely", 2: "🙂 Rarely", 3: "😐 Sometimes", 4: "😬 Often", 5: "🤯 Very often"}
TRUE = {1: "🙅 Never true", 2: "🤏 Rarely", 3: "🤷 Sometimes", 4: "👍 Fairly often", 5: "💯 Always true"}
BS_LABELS = ["Preoccupation", "Urge for more", "Escape mood", "Failed cutting down", "Restless without it", "Harms studies"]
FO_LABELS = ["Need to share", "Fear of missing out", "Anxious offline", "Can't relax / sleep", "Digital burnout"]
BS_EMOJI = ["🤔", "🔁", "🫥", "🚫", "😰", "📚"]
FO_EMOJI = ["📸", "👀", "📵", "🌙", "🔋"]
HELP_LINES = "Add your country's helpline / campus counselling contact here."   # <-- EDIT ME

BS_META = {"Low": ("🌿", "Chill & in control"), "Moderate": ("🎢", "Getting a bit sticky"),
           "High": ("🔥", "Pretty hooked"), "Very high": ("🚨", "Scroll overload")}
FO_META = {"Low": ("😎", "FoMO-free zone"), "Moderate": ("👀", "Mild FoMO vibes"), "High": ("😵", "FoMO is loud")}
RISK_META = {"Lower": ("🌈", "Looking bright"), "Moderate": ("⛅", "Mixed signals"), "Higher": ("💜", "Be kind to yourself")}

TIP_EMOJI = {"Schedule your scrolling": "⏰", "Cap your screen time": "⏳", "Find other ways to cope": "🎧",
             "Make cutting down easier": "🔓", "Practise short offline blocks": "🌳", "Protect study time": "📚",
             "Reduce the 'I might miss something' pull": "🧘", "Protect your sleep": "😴",
             "Recover from digital burnout": "🔋", "Experience first, share later": "📸", "Move your body": "🏃",
             "Plan real-life social time": "🍕", "Talk to someone": "💬", "Keep your good habits": "🌟"}

DAILY_TIPS = ["🌅 Try leaving your phone in another room while you get ready tomorrow.",
              "🎧 Music + a 10-minute walk beats a doom-scroll every time.",
              "🔕 Turn off one notification today. Just one!",
              "📵 Eat one meal phone-free and actually taste it.",
              "😴 Charge your phone outside the bedroom tonight.",
              "👋 Text a friend to meet up instead of just reacting to their story.",
              "🌳 Spend 15 minutes outside with no screen. Go on, you've got this!"]

AVATARS = ["🦊", "🐼", "🦄", "🐯", "🐸", "🐙", "🤖", "👽"]
MOODS = {"😄 Amazing": "You're glowing today! Let's keep it going. ✨", "🙂 Good": "Good vibes only. Love that! 🌈",
         "😐 Meh": "Meh days happen. We'll go gently. 🫶", "😴 Tired": "Sleepy squad! A good plan will help. 🛌",
         "😟 Stressed": "Deep breath, you're in a safe, friendly space. 💜"}
APPS = {"📸 Instagram": "Reels, stories, the endless scroll! 😅", "▶️ YouTube": "One more video… said everyone. 🍿",
        "💬 WhatsApp": "The group chats never sleep! 💭", "🎵 Shorts / TikTok": "15 seconds turns into 2 hours. ⏳",
        "👻 Snapchat": "Those streaks are serious business! 🔥", "🐦 X / Twitter": "Hot takes at all hours. 🌶️",
        "🎮 Games": "Respect, gamer! 🕹️", "✨ Other": "Mystery app unlocked! 🕵️"}
YEARS = {"1st year": "🌱", "2nd year": "📘", "3rd year": "📗", "4th year": "🎓", "Graduate": "🧑‍🎓", "Postgraduate": "🔬", "Other": "✨"}
DEFAULT_A = {"name": "", "avatar": "🦊", "mood": "🙂 Good", "app": "📸 Instagram", "year": "1st year",
             "gender": "Male", "age": "21 to 25", "bs": [3] * 6, "fo": [3] * 5}
if "step" not in st.session_state:
    st.session_state.step = 0
if "A" not in st.session_state:
    st.session_state.A = {**DEFAULT_A, "bs": [3] * 6, "fo": [3] * 5}
if "celebrated" not in st.session_state:
    st.session_state.celebrated = False
A = st.session_state.A

TOASTS = {0: ("Back to the start!", "🏠"), 1: ("Yay, nice to meet you!", "🤝"), 2: ("Great start! Now the fun part", "🚀"),
          3: ("Almost there, just 5 more!", "🔥"), 4: ("Ta-da! Your results are ready", "🎉")}

def go_to(n):
    st.session_state.step = n
    if n == 4:
        st.session_state.celebrated = False
    msg, icon = TOASTS[n]
    st.toast(msg, icon=icon)

def restart():
    st.session_state.step = 0
    st.session_state.A = {**DEFAULT_A, "bs": [3] * 6, "fo": [3] * 5}
    st.session_state.celebrated = False
    for k in list(st.session_state.keys()):
        if k.startswith("chk_"):
            del st.session_state[k]
    st.toast("Fresh start! New you, new scroll 🌱", icon="🔄")

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.header("🎮 Your check-in buddy")
    st.write("A quick, friendly check-in on your **social media habits** and **FoMO** (fear of missing out), "
             "with a personalised plan of healthy habits. Takes about 3 minutes ⏱")
    st.markdown("**How it works**")
    st.markdown("1. 📝 Answer 13 quick questions\n"
                "2. 🤖 A model trained on **380 university students** sees how your habits compare\n"
                "3. 🎁 Unlock your personal action plan + 7-day challenge")
    st.success(DAILY_TIPS[dt.date.today().weekday()], icon="💡")
    with st.expander("💜 Need a friend right now?"):
        st.write("If you feel overwhelmed, low or unsafe, please talk to someone you trust, a counsellor or a doctor. "
                 "In an emergency contact your local emergency number.")
        if not HELP_LINES.startswith("Add your"):
            st.write(HELP_LINES)

# ------------------------------------------------------------------ hero + stepper
st.markdown(
    '<div class="hero"><span class="float" style="right:6%;top:12%">📱</span>'
    '<span class="float" style="right:16%;bottom:10%;animation-delay:1s">💬</span>'
    '<span class="float" style="right:26%;top:18%;animation-delay:2s">✨</span>'
    '<h1>Always Online, Never Okay?</h1>'
    '<p>Unmask the toll of FoMO and digital addiction, then level up your habits. Let\'s play! 🎮</p>'
    '<div class="chips"><span>🔒 Private</span><span>⏱ 3 minutes</span><span>🎯 Personalised plan</span><span>🏆 7-day challenge</span></div></div>',
    unsafe_allow_html=True)

step = st.session_state.step
html = '<div class="steps">'
for i, name in enumerate(STEPS):
    cls = "on" if i == step else ("done" if i < step else "")
    mark = "✅ " if i < step else ""
    html += f'<div class="step {cls}">{mark}{name}</div>'
st.markdown(html + "</div>", unsafe_allow_html=True)
st.progress(step / (len(STEPS) - 1))

# ------------------------------------------------------------------ helpers
def rgba(h, a):
    h = h.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"

TXT = "#9ca3af"                      # neutral text colour that reads on light and dark themes
GRID = "rgba(128,128,128,.18)"
GREEN, LIME, YELLOW, ORANGE, RED = "#22c55e", "#84cc16", "#facc15", "#fb923c", "#f43f5e"

def bubble(face, text):
    st.markdown(f'<div class="bubble"><span class="face">{face}</span><div>{text}</div></div>', unsafe_allow_html=True)

def question_block(options, labels, answers, prefix, texts, emojis):
    for i, q in enumerate(texts):
        st.markdown(f'<div class="qcard"><span class="qe">{emojis[i]}</span><div><div class="qn">Question {i + 1} of {len(texts)}</div>'
                    f'<div class="qt">{q}</div></div></div>', unsafe_allow_html=True)
        answers[i] = st.radio(q, options, index=answers[i] - 1, format_func=lambda x: labels[x],
                              horizontal=True, key=f"{prefix}{i}", label_visibility="collapsed")

def gauge(value, lo, hi, title, bands, suffix=""):
    """bands: list of (from, to, hex colour). The needle bar takes the colour of the zone you are in."""
    bar = next((c for a, b, c in bands if a <= value <= b), bands[-1][2])
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, number={"suffix": suffix, "font": {"size": 46, "color": bar}},
        title={"text": title, "font": {"size": 16, "color": TXT}},
        gauge={"axis": {"range": [lo, hi], "tickcolor": TXT, "tickfont": {"color": TXT}},
               "bar": {"color": bar, "thickness": 0.42}, "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
               "steps": [{"range": [a, b], "color": rgba(c, .32)} for a, b, c in bands]}))
    fig.update_layout(height=250, margin=dict(l=30, r=30, t=70, b=10), paper_bgcolor="rgba(0,0,0,0)",
                      font=dict(color=TXT))
    return fig

# ------------------------------------------------------------------ steps
if step == 0:
    nm = A["name"].strip()
    st.markdown('<div class="welcome"><div class="stickers"><span>🎉</span><span>📱</span><span>✨</span><span>🦄</span><span>🎈</span></div>'
                '<h2>Welcome, awesome human! 👋</h2><p>Let\'s start with the most important thing of all: <b>you</b>.</p></div>',
                unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<div class="sec"><span class="se">✍️</span><div><div class="st">What should I call you?</div>'
                    '<div class="ss">A name, a nickname, a superhero alias… anything goes!</div></div></div>', unsafe_allow_html=True)
        A["name"] = st.text_input("Your name", value=A["name"], placeholder="Type your name here… 😎", max_chars=20,
                                  label_visibility="collapsed")
        nm = A["name"].strip()
        if nm:
            bubble(A["avatar"], f"Nice to meet you, <b>{escape(nm)}</b>! 🎉 That's a great name.")
        else:
            bubble("🤖", "Psst… I get shy without a name! <small>(Type one and press Enter ↵, or skip and I'll call you Friend.)</small>")
    with st.container(border=True):
        st.markdown('<div class="sec"><span class="se">🎭</span><div><div class="st">Pick your sticker!</div>'
                    '<div class="ss">This little buddy will cheer you on</div></div></div>', unsafe_allow_html=True)
        A["avatar"] = st.radio("Avatar", AVATARS, index=AVATARS.index(A["avatar"]), horizontal=True, label_visibility="collapsed")
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        st.markdown('<div class="sec"><span class="se">🌤️</span><div><div class="st">How are you feeling today?</div>'
                    '<div class="ss">Just for fun, no wrong answers</div></div></div>', unsafe_allow_html=True)
        moods = list(MOODS)
        A["mood"] = st.radio("Mood", moods, index=moods.index(A["mood"]), horizontal=True, label_visibility="collapsed")
        st.caption(MOODS[A["mood"]])
    with c2, st.container(border=True):
        st.markdown('<div class="sec"><span class="se">📲</span><div><div class="st">Which app eats most of your time?</div>'
                    '<div class="ss">Be honest, we won\'t tell!</div></div></div>', unsafe_allow_html=True)
        apps = list(APPS)
        A["app"] = st.radio("Favourite app", apps, index=apps.index(A["app"]), horizontal=True, label_visibility="collapsed")
        st.caption(APPS[A["app"]])
    st.write("")
    st.button("Start the adventure! 🚀", type="primary", on_click=go_to, args=(1,))

elif step == 1:
    st.subheader("👋 Hey there! Let's get to know you")
    bubble("🤖", "<b>Hi, I'm your check-in buddy!</b><br>Answer honestly (not perfectly!). There are no right or wrong answers, "
                 "and nothing you type leaves this page.")
    c1, c2 = st.columns(2)
    with c1, st.container(border=True):
        st.markdown('<div class="sec"><span class="se">🧑</span><div><div class="st">Gender</div>'
                    '<div class="ss">Pick the one that fits</div></div></div>', unsafe_allow_html=True)
        A["gender"] = st.radio("Gender", ["Male", "Female"], index=["Male", "Female"].index(A["gender"]), horizontal=True,
                               format_func=lambda x: {"Male": "👦 Male", "Female": "👧 Female"}[x], label_visibility="collapsed")
    with c2, st.container(border=True):
        st.markdown('<div class="sec"><span class="se">🎂</span><div><div class="st">Age group</div>'
                    '<div class="ss">Which bracket are you in?</div></div></div>', unsafe_allow_html=True)
        ages = ["Below 20", "21 to 25", "Above 25"]
        A["age"] = st.radio("Age group", ages, index=ages.index(A["age"]), horizontal=True,
                            format_func=lambda x: {"Below 20": "🌱 Below 20", "21 to 25": "🎓 21 to 25", "Above 25": "🌟 Above 25"}[x],
                            label_visibility="collapsed")
    with st.container(border=True):
        st.markdown('<div class="sec"><span class="se">🏫</span><div><div class="st">Year of study</div>'
                    '<div class="ss">Where are you on your campus journey?</div></div></div>', unsafe_allow_html=True)
        yrs = list(YEARS)
        A["year"] = st.radio("Year of study", yrs, index=yrs.index(A["year"]), horizontal=True,
                             format_func=lambda x: f"{YEARS[x]} {x}", label_visibility="collapsed")
    st.write("")
    b1, b2, _ = st.columns([1, 1.3, 4])
    b1.button("⬅ Back", on_click=go_to, args=(0,))
    b2.button("Let's go! 🚀", type="primary", on_click=go_to, args=(2,))

elif step == 2:
    st.subheader("📱 Your social media life")
    bubble("🕵️", "Think about the <b>last year</b>. How often have you…")
    question_block([1, 2, 3, 4, 5], FREQ, A["bs"], "b", core.BSMAS_Q, BS_EMOJI)
    t = sum(A["bs"])
    e, m = BS_META[core.bsmas_level(t)]
    st.markdown(f'<div class="vibe">{e} Your vibe so far: {t}/30 · {m}</div>', unsafe_allow_html=True)
    b1, b2, _ = st.columns([1, 1.3, 4])
    b1.button("⬅ Back", on_click=go_to, args=(1,))
    b2.button("Next: FoMO 😵 ➜", type="primary", on_click=go_to, args=(3,))

elif step == 3:
    st.subheader("😵 The FoMO check")
    bubble("👀", "Last round! <b>How true is each statement for you?</b>")
    question_block([1, 2, 3, 4, 5], TRUE, A["fo"], "f", core.FOMO_Q, FO_EMOJI)
    t = sum(A["fo"])
    e, m = FO_META[core.fomo_level(t)]
    st.markdown(f'<div class="vibe">{e} FoMO meter: {t}/25 · {m}</div>', unsafe_allow_html=True)
    b1, b2, _ = st.columns([1, 1.5, 4])
    b1.button("⬅ Back", on_click=go_to, args=(2,))
    b2.button("Reveal my results ✨", type="primary", on_click=go_to, args=(4,))

else:
    r = core.analyse(A["bs"], A["fo"], A["gender"], A["age"])
    nm = A["name"].strip() or "Friend"
    pct = round(sum(1 for t in REF if t < r["bsmas_total"]) / len(REF) * 100)
    badge = {"Low": "b-low", "Moderate": "b-mid", "High": "b-high", "Very high": "b-high", "Lower": "b-low", "Higher": "b-high"}
    bs_e, bs_m = BS_META[r["bsmas_level"]]
    fo_e, fo_m = FO_META[r["fomo_level"]]
    rk_e, rk_m = RISK_META[r["tier"]]

    # fun "personality" title
    score = ["Low", "Moderate", "High", "Very high"].index(r["bsmas_level"]) + ["Low", "Moderate", "High"].index(r["fomo_level"])
    if score <= 1:
        who = ("🧘", "The Zen Scroller", "You use social media on your terms. Seriously impressive. Keep it up!")
    elif score <= 3:
        who = ("😎", "The Casual Cruiser", "A healthy mix with a few sticky spots. Tiny tweaks will make a big difference.")
    elif score <= 5:
        who = ("🦸", "The Hyper-Connected Hero", "Your phone has real pull on you. Good news: the plan below is made for exactly this.")
    else:
        who = ("🐉", "The Scroll Dragon", "The feed is winning right now, but dragons can be tamed. Let's start small!")

    # one-time celebration
    if not st.session_state.celebrated:
        st.session_state.celebrated = True
        if r["tier"] == "Lower" and r["bsmas_level"] in ("Low", "Moderate"):
            st.balloons()
        else:
            st.toast("Thanks for being honest, that takes guts 💪", icon="💜")

    st.subheader(f"{A['avatar']} {escape(nm)}, your results are in! 🎉")
    st.markdown(f'<div class="result-hero"><div class="big">{who[0]}</div><div><h2>{escape(nm)}, you are: {who[1]}</h2><p>{who[2]}</p></div></div>',
                unsafe_allow_html=True)
    t1, t2, t3, t4 = st.tabs(["📊 Overview", "🧭 Your profile", "✅ Action plan", "📄 Share card"])

    # ---- Overview
    with t1:
        g1, g2, g3 = st.columns(3)
        g1.plotly_chart(gauge(r["bsmas_total"], 6, 30, "📱 Social media dependence",
                              [(6, 12, GREEN), (12, 18, YELLOW), (18, 24, ORANGE), (24, 30, RED)]), use_container_width=True)
        g1.markdown(f'<div class="center"><span class="badge {badge[r["bsmas_level"]]}">{bs_e} {bs_m}</span></div>', unsafe_allow_html=True)
        g2.plotly_chart(gauge(r["fomo_total"], 5, 25, "😵 FoMO",
                              [(5, 10, GREEN), (10, 17, YELLOW), (17, 25, RED)]), use_container_width=True)
        g2.markdown(f'<div class="center"><span class="badge {badge[r["fomo_level"]]}">{fo_e} {fo_m}</span></div>', unsafe_allow_html=True)
        g3.plotly_chart(gauge(round(r["prob"] * 100), 0, 100, "💭 Wellbeing risk signal",
                              [(0, 30, GREEN), (30, 60, YELLOW), (60, 100, RED)], suffix="%"), use_container_width=True)
        g3.markdown(f'<div class="center"><span class="badge {badge[r["tier"]]}">{rk_e} {rk_m}</span></div>', unsafe_allow_html=True)
        st.caption("💡 The risk signal shows how much your answers look like students who reported low mood. Green zone = great, red zone = worth some care.")

        if r["tier"] == "Higher":
            st.markdown('<div class="support">💜 <b>Your answers look like students who reported feeling low more often.</b> '
                        'You are definitely not alone, and it is a great moment to chat with a friend, a counsellor or a doctor. '
                        'Reaching out is a sign of strength! 🫂</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="good">🎉 <b>Your pattern looks nicely balanced!</b> Keep protecting your sleep 😴, movement 🏃 and offline time 🌳.</div>',
                        unsafe_allow_html=True)

        # ---- distribution chart
        st.markdown("##### 🧑‍🤝‍🧑 Where do you land among 380 students?")
        me = r["bsmas_total"]
        xs = list(range(6, 31))
        cnt = Counter(REF)
        ys = [cnt.get(x, 0) for x in xs]
        cols = ["#ec4899" if x == me else ("#8b5cf6" if x < me else "#38bdf8") for x in xs]
        fig = go.Figure(go.Bar(x=xs, y=ys, marker=dict(color=cols, line=dict(width=0)),
                               hovertemplate="<b>%{y} students</b> scored %{x}<extra></extra>"))
        for x0, x1, c, lab in [(5.5, 12.5, GREEN, "🌿 Chill"), (12.5, 18.5, YELLOW, "🎢 Sticky"),
                               (18.5, 24.5, ORANGE, "🔥 Hooked"), (24.5, 30.5, RED, "🚨 Overload")]:
            fig.add_vrect(x0=x0, x1=x1, fillcolor=c, opacity=.10, layer="below", line_width=0,
                          annotation_text=lab, annotation_position="top", annotation_font=dict(size=13, color=TXT))
        fig.add_annotation(x=me, y=ys[me - 6], text="📍 You!", showarrow=True, arrowhead=2, arrowwidth=2,
                           arrowcolor="#ec4899", ay=-45, font=dict(size=16, color="#ec4899"))
        fig.update_layout(height=340, margin=dict(l=10, r=10, t=40, b=40), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", bargap=.12, showlegend=False, font=dict(color=TXT),
                          xaxis=dict(title="Social media dependence score (6 = low, 30 = high)", dtick=2, gridcolor=GRID),
                          yaxis=dict(title="Number of students", gridcolor=GRID),
                          hoverlabel=dict(font_size=14))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('<span class="badge" style="background:#8b5cf6">Students who scored lower</span>'
                    '<span class="badge" style="background:#ec4899">You</span>'
                    '<span class="badge" style="background:#38bdf8">Students who scored higher</span>', unsafe_allow_html=True)
        if pct >= 66:
            note = "That's on the high side, so let's sort a plan out together! 💪"
        elif pct >= 33:
            note = "Right in the middle of the pack. 🙂"
        else:
            note = "Lower than most! Nice self-control. 🌟"
        st.write(f"🏅 Your dependence score is higher than about **{pct}%** of the surveyed students. {note}")

    # ---- Profile
    with t2:
        st.markdown("##### 🔍 What stands out in your habits?")
        st.caption("Longer, redder bars = stronger pattern. Short green bars = you're doing great here.")
        labels = [f"{e} {l}" for e, l in zip(BS_EMOJI + FO_EMOJI, BS_LABELS + FO_LABELS)]
        vals = A["bs"] + A["fo"]
        words = {1: "Never / very rarely", 2: "Rarely", 3: "Sometimes", 4: "Often", 5: "Always / very often"}
        short = {1: "Never", 2: "Rarely", 3: "Sometimes", 4: "Often", 5: "Always"}
        order = sorted(range(len(vals)), key=lambda i: vals[i])        # lowest at the bottom, highest at the top
        shade = {1: GREEN, 2: LIME, 3: YELLOW, 4: ORANGE, 5: RED}
        fig = go.Figure(go.Bar(
            y=[labels[i] for i in order], x=[vals[i] for i in order], orientation="h",
            marker=dict(color=[shade[vals[i]] for i in order], line=dict(width=0)),
            text=[short[vals[i]] for i in order], textposition="outside", textfont=dict(size=13, color=TXT),
            customdata=[words[vals[i]] for i in order],
            hovertemplate="<b>%{y}</b><br>You said: %{customdata}<extra></extra>"))
        fig.update_layout(height=520, margin=dict(l=10, r=60, t=10, b=40), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", showlegend=False, font=dict(color=TXT, size=14), bargap=.35,
                          xaxis=dict(range=[0, 6], tickvals=[1, 2, 3, 4, 5], ticktext=["Never", "Rarely", "Sometimes", "Often", "Always"],
                                     gridcolor=GRID, zeroline=False),
                          yaxis=dict(automargin=True))
        st.plotly_chart(fig, use_container_width=True)

        medals = ["🥇", "🥈", "🥉"]
        top = sorted(zip(labels, vals), key=lambda x: -x[1])[:3]
        st.markdown("##### 🏆 Your top 3 patterns to work on")
        st.markdown("".join(f'<span class="medal">{medals[i]} {n} · {v}/5</span>' for i, (n, v) in enumerate(top)), unsafe_allow_html=True)
        greens = [n for n, v in zip(labels, vals) if v <= 2]
        st.markdown("##### 💚 Your green flags")
        if greens:
            st.markdown("".join(f'<span class="flag">✅ {n}</span>' for n in greens), unsafe_allow_html=True)
        else:
            st.write("Nothing in the green yet, but every small change counts. Check out your plan! 🌱")

    # ---- Action plan
    with t3:
        st.markdown("##### 🎯 Your personalised plan")
        for i, (title, advice) in enumerate(r["recommendations"]):
            tag = '<span class="badge b-high">🔥 Start here</span>' if i < 2 else '<span class="badge b-info">⏭ Next up</span>'
            em = TIP_EMOJI.get(title, "✨")
            st.markdown(f'<div class="card {"start" if i < 2 else "next"}"><span class="em">{em}</span>{tag}<h4>{title}</h4>{advice}</div>',
                        unsafe_allow_html=True)

        st.markdown("##### 🏁 Your 7-day challenge")
        st.caption("Tick off a habit each day to level up! 🎮")
        habits = [t for t, _ in r["recommendations"] if t not in ("Talk to someone",)][:3]
        today = dt.date.today()
        days = [(today + dt.timedelta(days=i)).strftime("%a") for i in range(7)]
        done = total = 0
        head = st.columns([3] + [1] * 7)
        for c, d in zip(head[1:], days):
            c.markdown(f"**{d}**")
        for h_i, h in enumerate(habits):
            row = st.columns([3] + [1] * 7)
            row[0].write(f"{TIP_EMOJI.get(h, '✨')} {h}")
            for d_i in range(7):
                ok = row[d_i + 1].checkbox(f"{h} {days[d_i]}", key=f"chk_{h_i}_{d_i}", label_visibility="collapsed")
                done += int(ok); total += 1
        if total:
            p = done / total
            lvl = "🚀 Ready, set, go!" if done == 0 else ("🌱 Nice start!" if p < .34 else ("🔥 You're rolling!" if p < .67 else ("🏆 Almost a legend!" if p < 1 else "👑 LEGEND UNLOCKED!")))
            q1, q2 = st.columns([1, 2])
            with q1:
                d = go.Figure(go.Pie(values=[done, max(total - done, 0.0001)], hole=.72, sort=False, direction="clockwise",
                                     marker=dict(colors=["#8b5cf6", "rgba(128,128,128,.22)"]), textinfo="none", hoverinfo="skip"))
                d.add_annotation(text=f"<b>{round(p * 100)}%</b>", showarrow=False, font=dict(size=34, color="#8b5cf6"))
                d.update_layout(height=200, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)", showlegend=False)
                st.plotly_chart(d, use_container_width=True)
            with q2:
                st.markdown(f"### {lvl}")
                st.markdown(f'<div class="xp"><div style="width:{round(p * 100)}%"></div></div>', unsafe_allow_html=True)
                st.write(f"⭐ **{done}** of **{total}** ticks done")
            if done == total:
                st.balloons()

    # ---- Share card
    with t4:
        lines = ["📱 ALWAYS ONLINE, NEVER OKAY - MY CHECK-IN", f"📅 {dt.date.today()}", f"👤 {nm} · {A['year']}", f"{who[0]} I am: {who[1]}", "",
                 f"{bs_e} Social media dependence: {r['bsmas_total']}/30 ({r['bsmas_level']}), higher than ~{pct}% of surveyed students",
                 f"{fo_e} FoMO: {r['fomo_total']}/25 ({r['fomo_level']})",
                 f"{rk_e} Wellbeing risk signal: {r['tier']} (~{round(r['prob'] * 100)}%)", "", "🎯 MY PLAN"]
        lines += [f"{i + 1}. {TIP_EMOJI.get(t, '✨')} {t}: {a}" for i, (t, a) in enumerate(r["recommendations"])]
        report = "\n".join(lines)
        st.markdown("##### 📄 Your summary, save it or share it!")
        st.text_area("Your summary", report, height=380, label_visibility="collapsed")
        st.download_button("⬇ Download my summary", report, file_name="my_checkin_summary.txt", type="primary")

    st.divider()
    c1, c2, _ = st.columns([1.2, 1.2, 4])
    c1.button("⬅ Edit answers", on_click=go_to, args=(3,))
    c2.button("🔄 Start over", on_click=restart)
