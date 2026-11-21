import datetime as dt
import random
from collections import Counter
from html import escape

import plotly.graph_objects as go
import streamlit as st
import core

st.set_page_config(page_title="FoMOMeter", page_icon="📡", layout="wide", initial_sidebar_state="expanded")

# ------------------------------------------------------------------ data / model (cached)
@st.cache_resource
def load_model():
    return core.train_model("Raw_Dataset.xlsx")

@st.cache_resource
def load_boot():
    return core.train_bootstrap("Raw_Dataset.xlsx")

@st.cache_data
def load_reference():
    return core.reference_totals("Raw_Dataset.xlsx")

core.MODEL = load_model()
core.BOOT = load_boot()
REF = load_reference()

# ------------------------------------------------------------------ style
st.markdown("""
<style>
@keyframes flow{0%{background-position:0% 50%}50%{background-position:100% 50%}100%{background-position:0% 50%}}
@keyframes floaty{0%,100%{transform:translateY(0) rotate(-4deg)}50%{transform:translateY(-10px) rotate(6deg)}}
@keyframes pop{0%{transform:scale(.88);opacity:0}100%{transform:scale(1);opacity:1}}
@keyframes wiggle{0%,100%{transform:rotate(0)}25%{transform:rotate(-12deg)}75%{transform:rotate(12deg)}}
@keyframes bounce{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}

.stApp{background-image:radial-gradient(circle at 8% 0%,rgba(124,58,237,.20),transparent 38%),
radial-gradient(circle at 95% 8%,rgba(236,72,153,.17),transparent 36%),
radial-gradient(circle at 50% 100%,rgba(6,182,212,.14),transparent 40%);background-attachment:fixed}
.block-container{padding-top:2rem;max-width:1200px}

/* compact hero */
.hero{position:relative;overflow:hidden;padding:1.1rem 1.6rem 1.2rem;border-radius:24px;color:#fff;margin-bottom:1rem;
background:linear-gradient(120deg,#6366f1,#8b5cf6,#ec4899,#f97316,#8b5cf6);background-size:300% 300%;animation:flow 12s ease infinite;
box-shadow:0 14px 36px rgba(124,58,237,.35)}
.hero .brand{display:inline-block;font-size:.95rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;background:rgba(255,255,255,.22);
border-radius:999px;padding:.2rem .9rem;margin-bottom:.45rem}
.hero h1{margin:0;font-size:clamp(1.15rem,2.7vw,1.85rem);line-height:1.2;color:#fff;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:0}
.hero p{margin:.3rem 0 0;font-size:.95rem;color:#fff;opacity:.95}
.hero .float{position:absolute;font-size:1.9rem;animation:floaty 5s ease-in-out infinite;opacity:.9}

.steps{display:flex;gap:.6rem;margin:.2rem 0 .8rem;flex-wrap:wrap}
.step{flex:1;min-width:110px;text-align:center;padding:.65rem .4rem;border-radius:16px;font-size:.95rem;border:2px dashed rgba(128,128,128,.35);opacity:.7;transition:all .2s}
.step.on{background:linear-gradient(90deg,#6366f1,#ec4899);color:#fff;border:2px solid transparent;opacity:1;font-weight:700;transform:scale(1.04);box-shadow:0 8px 20px rgba(236,72,153,.35)}
.step.done{border:2px solid #22c55e;background:rgba(34,197,94,.12);opacity:1}

.bubble{display:flex;gap:.9rem;align-items:center;padding:1rem 1.2rem;border-radius:20px;margin:.4rem 0 1.1rem;
background:linear-gradient(135deg,rgba(99,102,241,.16),rgba(236,72,153,.14));border:1.5px solid rgba(139,92,246,.35);animation:pop .4s ease}
.bubble .face{font-size:2.8rem;animation:wiggle 2.5s ease-in-out infinite;display:inline-block}
.bubble b{font-size:1.05rem}

.qcard{display:flex;gap:.8rem;align-items:center;margin:1.4rem 0 .5rem;padding:.9rem 1.1rem;border-radius:18px;
background:rgba(128,128,128,.08);border-left:7px solid #8b5cf6;animation:pop .35s ease}
.qcard .qe{font-size:2rem}
.qcard .qt{font-size:1.12rem;font-weight:700}
.qcard .qn{font-size:.75rem;font-weight:700;color:#8b5cf6;text-transform:uppercase;letter-spacing:.08em}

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
.xp{height:20px;border-radius:999px;background:rgba(128,128,128,.22);overflow:hidden;margin:.4rem 0}
.xp>div{height:100%;border-radius:999px;background:linear-gradient(90deg,#22c55e,#facc15,#f43f5e);transition:width .4s}

/* challenge */
.dayhead{text-align:center;font-weight:800;padding:.35rem 0;border-radius:12px;margin-bottom:.3rem;background:rgba(139,92,246,.18)}
.dayhead.full{background:linear-gradient(90deg,#22c55e,#84cc16);color:#fff}
.dayhead small{display:block;font-weight:500;opacity:.8}
.ach{display:inline-block;padding:.45rem .95rem;border-radius:999px;margin:.25rem .4rem .25rem 0;font-weight:700}
.ach.on{background:linear-gradient(90deg,#f59e0b,#ec4899);color:#fff;box-shadow:0 6px 14px rgba(236,72,153,.35);animation:pop .4s ease}
.ach.off{background:rgba(128,128,128,.15);opacity:.6}
.streak{font-size:1.1rem;font-weight:800}

/* answer options: coloured cards, one per line */
div[data-testid="stRadio"] div[role="radiogroup"]{gap:.6rem}
div[data-testid="stRadio"] label[data-baseweb="radio"]{--c:#6366f1;width:100%;box-sizing:border-box;margin:0;padding:.75rem 1.2rem;border-radius:18px;cursor:pointer;
background:color-mix(in srgb,var(--c) 14%,transparent);border:2px solid color-mix(in srgb,var(--c) 60%,transparent);transition:all .15s}
div[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(1){--c:#6366f1}
div[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(2){--c:#ec4899}
div[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(3){--c:#f59e0b}
div[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(4){--c:#10b981}
div[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(5){--c:#06b6d4}
div[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(6){--c:#8b5cf6}
div[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(7){--c:#f43f5e}
div[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(8){--c:#84cc16}
div[data-testid="stRadio"] label[data-baseweb="radio"]>div:first-child{display:none}
div[data-testid="stRadio"] label[data-baseweb="radio"] p{font-size:1.2rem;font-weight:600}
div[data-testid="stRadio"] label[data-baseweb="radio"]:hover{transform:translateX(6px);box-shadow:0 6px 16px color-mix(in srgb,var(--c) 45%,transparent)}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked){background:linear-gradient(90deg,var(--c),color-mix(in srgb,var(--c) 50%,#ec4899));border-color:transparent;
box-shadow:0 8px 20px color-mix(in srgb,var(--c) 50%,transparent)}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) *{color:#fff!important;font-weight:800}
/* big sticker rows (mood / favourite app) stay in a wrapping row */
.st-key-w_mood div[role="radiogroup"],.st-key-w_app div[role="radiogroup"]{flex-direction:row!important;flex-wrap:wrap}
.st-key-w_mood label[data-baseweb="radio"],.st-key-w_app label[data-baseweb="radio"]{width:auto!important}
.st-key-w_mood label[data-baseweb="radio"] p,.st-key-w_app label[data-baseweb="radio"] p{font-size:1.45rem}
/* big sticker dropdown */
.st-key-w_avatar div[data-baseweb="select"]>div{min-height:68px;font-size:2rem;border-radius:18px;border:2px solid rgba(139,92,246,.55)}
ul[role="listbox"] li{font-size:2rem!important;padding:.55rem 1.1rem!important}

/* welcome + about cards */
.welcome{text-align:center;padding:1.6rem 1.4rem;border-radius:26px;margin:.2rem 0 1.1rem;
background:linear-gradient(135deg,rgba(99,102,241,.20),rgba(236,72,153,.18),rgba(251,146,60,.16));border:2px dashed rgba(139,92,246,.45);animation:pop .45s ease}
.welcome h2{margin:.3rem 0 .2rem;font-size:2rem;font-weight:800}
.welcome p{margin:0;opacity:.9;font-size:1.05rem}
.stickers{font-size:2.5rem;letter-spacing:.5rem}
.stickers span{display:inline-block;animation:floaty 4s ease-in-out infinite}
.stickers span:nth-child(2){animation-delay:.5s}.stickers span:nth-child(3){animation-delay:1s}
.stickers span:nth-child(4){animation-delay:1.5s}.stickers span:nth-child(5){animation-delay:2s}
.sec{display:flex;align-items:center;gap:.8rem;margin:.1rem 0 .7rem}
.sec .se{font-size:2.2rem;display:inline-block;animation:wiggle 3s ease-in-out infinite}
.sec .st{font-size:1.35rem;font-weight:800}
.sec .ss{font-size:.95rem;opacity:.75}
.preview{text-align:center;font-size:5.5rem;animation:bounce 1.6s ease-in-out infinite;margin:.2rem 0}
div[data-testid="stVerticalBlockBorderWrapper"]{border-radius:22px!important;background:rgba(128,128,128,.06);border-color:rgba(139,92,246,.35)!important}
div[data-testid="stTextInput"] input{font-size:1.3rem;border-radius:16px;padding:.75rem 1rem;border:2px solid rgba(139,92,246,.5)}

/* buttons */
.stButton>button,.stDownloadButton>button{border-radius:999px;padding:.55rem 1.4rem;font-weight:700;transition:all .15s;border:1.5px solid rgba(139,92,246,.5)}
.stButton>button:hover:not(:disabled),.stDownloadButton>button:hover{transform:translateY(-3px) scale(1.04);box-shadow:0 8px 20px rgba(139,92,246,.4)}
.stButton>button[kind="primary"],.stDownloadButton>button[kind="primary"]{background:linear-gradient(90deg,#6366f1,#ec4899);color:#fff;border:none}
.stButton>button:disabled{opacity:.45}

/* results flashcards (expanders) */
[data-testid="stMain"] div[data-testid="stExpander"],section.main div[data-testid="stExpander"]{border-radius:24px;border:2px solid rgba(139,92,246,.5);
background:linear-gradient(135deg,rgba(99,102,241,.10),rgba(236,72,153,.08));margin-bottom:1.1rem;overflow:hidden;transition:transform .18s,box-shadow .18s}
[data-testid="stMain"] div[data-testid="stExpander"]:hover{transform:translateY(-3px);box-shadow:0 14px 30px rgba(139,92,246,.3)}
[data-testid="stMain"] div[data-testid="stExpander"] summary{padding:1.1rem 1.4rem}
[data-testid="stMain"] div[data-testid="stExpander"] summary p{font-size:1.4rem;font-weight:800}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------------ constants
STEPS = ["🙋 About you", "📱 Habits", "😵 FoMO", "🎉 Results"]      # shown from step 1 onwards (0 = welcome)
FREQ = {1: "😴 Very rarely", 2: "🙂 Rarely", 3: "😐 Sometimes", 4: "😬 Often", 5: "🤯 Very often"}
TRUE = {1: "🙅 Never true", 2: "🤏 Rarely true", 3: "🤷 Sometimes true", 4: "👍 Fairly often true", 5: "💯 Always true"}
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

AVATARS = ["🦊 Fox", "🐼 Panda", "🦄 Unicorn", "🐯 Tiger", "🐸 Frog", "🐙 Octopus", "🤖 Robot", "👽 Alien", "🐱 Cat", "🐧 Penguin"]
MOODS = {"😄 Amazing": "You're glowing today! Let's keep it going. ✨", "🙂 Good": "Good vibes only. Love that! 🌈",
         "😐 Meh": "Meh days happen. We'll go gently. 🫶", "😴 Tired": "Sleepy squad! A good plan will help. 🛌",
         "😟 Stressed": "Deep breath, you're in a safe, friendly space. 💜"}
APPS = {"📸 Instagram": "Reels, stories, the endless scroll! 😅", "▶️ YouTube": "One more video… said everyone. 🍿",
        "💬 WhatsApp": "The group chats never sleep! 💭", "🎵 Shorts / TikTok": "15 seconds turns into 2 hours. ⏳",
        "👻 Snapchat": "Those streaks are serious business! 🔥", "🐦 X / Twitter": "Hot takes at all hours. 🌶️",
        "🎮 Games": "Respect, gamer! 🕹️", "✨ Other": "Mystery app unlocked! 🕵️"}
GENDERS = {"Male": "👦 Male", "Female": "👧 Female", "Other": "🌈 Other / prefer not to say"}
AGES = {"Below 20": "🌱 Below 20", "21 to 25": "🎓 21 to 25", "Above 25": "🌟 Above 25"}
YEARS = {"1st year": "🌱", "2nd year": "📘", "3rd year": "📗", "4th year": "🎓", "Graduate": "🧑‍🎓", "Postgraduate": "🔬", "Other": "✨"}
THEMES = {"🌈 Sunset": ("#f97316", "#ec4899", "#8b5cf6"), "🌊 Ocean": ("#06b6d4", "#3b82f6", "#6366f1"),
          "🍬 Candy": ("#f472b6", "#c084fc", "#60a5fa"), "🌿 Mint": ("#10b981", "#06b6d4", "#84cc16")}
PRAISE = ["Yes! Habit unlocked 🔓", "Boom, that's the spirit 💥", "Look at you go! 🚀", "Tiny win, big future ⭐",
          "Your future self says thanks 🙌", "On fire! 🔥", "Another one! 🎯"]

def new_answers():
    return {"name": "", "avatar": None, "mood": None, "app": None, "year": None, "gender": None, "age": None,
            "bs": [None] * 6, "fo": [None] * 5}

if "step" not in st.session_state:
    st.session_state.step = 0
if "A" not in st.session_state:
    st.session_state.A = new_answers()
if "celebrated" not in st.session_state:
    st.session_state.celebrated = False
A = st.session_state.A

TOASTS = {0: ("Back to the start!", "🏠"), 1: ("Yay, nice to meet you!", "🤝"), 2: ("Great start! Now the fun part", "🚀"),
          3: ("Almost there, just 5 more!", "🔥"), 4: ("Ta-da! Your results are ready", "🎉")}
WIDGET_PREFIXES = ("chk_", "w_", "b", "f")

def go_to(n):
    st.session_state.step = n
    if n == 4:
        st.session_state.celebrated = False
    msg, icon = TOASTS[n]
    st.toast(msg, icon=icon)

def restart():
    st.session_state.step = 0
    st.session_state.A = new_answers()
    st.session_state.celebrated = False
    st.session_state.cw = False
    for k in list(st.session_state.keys()):
        if isinstance(k, str) and (k.startswith("chk_") or k.startswith("w_") or (k[:1] in "bf" and k[1:].isdigit())):
            del st.session_state[k]
    st.toast("Fresh start! New you, new scroll 🌱", icon="🔄")

def tick(key):
    if st.session_state.get(key):
        st.toast(random.choice(PRAISE), icon="⭐")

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
    '<div class="hero"><span class="float" style="right:5%;top:14%">📱</span>'
    '<span class="float" style="right:13%;bottom:8%;animation-delay:1s">💬</span>'
    '<div class="brand">📡 FoMOMeter</div>'
    '<h1>Always Online, Never Okay?</h1>'
    '<p>Unmask the toll of FoMO and digital addiction, then level up your habits 🎮</p></div>',
    unsafe_allow_html=True)

step = st.session_state.step
if step >= 1:                                   # no stepper on the welcome page
    html = '<div class="steps">'
    for i, name in enumerate(STEPS):
        cur = step - 1
        cls = "on" if i == cur else ("done" if i < cur else "")
        mark = "✅ " if i < cur else ""
        html += f'<div class="step {cls}">{mark}{name}</div>'
    st.markdown(html + "</div>", unsafe_allow_html=True)
    st.progress((step - 1) / (len(STEPS) - 1))

# ------------------------------------------------------------------ helpers
def rgba(h, a):
    h = h.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"

TXT = "#9ca3af"                      # neutral text colour that reads on light and dark themes
GRID = "rgba(128,128,128,.18)"
GREEN, LIME, YELLOW, ORANGE, RED = "#22c55e", "#84cc16", "#facc15", "#fb923c", "#f43f5e"

def bubble(face, text):
    st.markdown(f'<div class="bubble"><span class="face">{face}</span><div>{text}</div></div>', unsafe_allow_html=True)

def section(emoji, title, sub):
    st.markdown(f'<div class="sec"><span class="se">{emoji}</span><div><div class="st">{title}</div><div class="ss">{sub}</div></div></div>',
                unsafe_allow_html=True)

def pick(store, field, key, options, labels=None, horizontal=False):
    """Radio with NO pre-selected answer. Value is kept in `store[field]` and restored when you come back."""
    k = f"w_{key}"
    if k not in st.session_state and store[field] is not None:
        st.session_state[k] = store[field]
    fmt = (lambda x: labels[x]) if labels else (lambda x: x)
    store[field] = st.radio(key, options, index=None, key=k, format_func=fmt, horizontal=horizontal,
                            label_visibility="collapsed")

def question_block(options, labels, answers, prefix, texts, emojis):
    for i, q in enumerate(texts):
        st.markdown(f'<div class="qcard"><span class="qe">{emojis[i]}</span><div><div class="qn">Question {i + 1} of {len(texts)}</div>'
                    f'<div class="qt">{q}</div></div></div>', unsafe_allow_html=True)
        k = f"{prefix}{i}"
        if k not in st.session_state and answers[i] is not None:
            st.session_state[k] = answers[i]
        answers[i] = st.radio(q, options, index=None, format_func=lambda x: labels[x], key=k, label_visibility="collapsed")
    n = sum(a is not None for a in answers)
    if n < len(answers):
        st.caption(f"👆 Answered {n} of {len(answers)}. Answer them all to continue!")
    else:
        st.caption("✅ All answered. You're good to go!")

def gauge(value, lo, hi, title, bands, suffix=""):
    """Gauge with a number. The needle bar takes the colour of the zone you are in."""
    bar = next((c for a, b, c in bands if a <= value <= b), bands[-1][2])
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=value, number={"suffix": suffix, "font": {"size": 46, "color": bar}},
        title={"text": title, "font": {"size": 16, "color": TXT}},
        gauge={"axis": {"range": [lo, hi], "tickcolor": TXT, "tickfont": {"color": TXT}},
               "bar": {"color": bar, "thickness": 0.42}, "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
               "steps": [{"range": [a, b], "color": rgba(c, .32)} for a, b, c in bands]}))
    fig.update_layout(height=250, margin=dict(l=30, r=30, t=70, b=10), paper_bgcolor="rgba(0,0,0,0)", font=dict(color=TXT))
    return fig

def range_gauge(lo, hi, title, bands):
    """Gauge that shows a likely RANGE (e.g. 55-70%) instead of a single number."""
    mid = (lo + hi) / 2
    bar = next((c for a, b, c in bands if a <= mid <= b), bands[-1][2])
    fig = go.Figure(go.Indicator(
        mode="gauge", value=mid, title={"text": title, "font": {"size": 16, "color": TXT}},
        gauge={"axis": {"range": [0, 100], "tickcolor": TXT, "tickfont": {"color": TXT}},
               "bar": {"color": bar, "thickness": 0.42}, "bgcolor": "rgba(0,0,0,0)", "borderwidth": 0,
               "steps": [{"range": [a, b], "color": rgba(c, .32)} for a, b, c in bands]}))
    fig.add_annotation(x=.5, y=.12, xref="paper", yref="paper", showarrow=False, text=f"<b>{lo}–{hi}%</b>",
                       font=dict(size=34, color=bar))
    fig.update_layout(height=250, margin=dict(l=30, r=30, t=70, b=10), paper_bgcolor="rgba(0,0,0,0)", font=dict(color=TXT))
    return fig

def round_bars(fig, radius="50%"):
    try:                                  # rounded bars need a recent plotly; older versions just keep square bars
        fig.update_traces(marker_cornerradius=radius)
    except Exception:
        pass

def card_html(theme, nm, avatar, who, r, rng, plan, year, show_name, show_scores, show_plan):
    c1, c2, c3 = THEMES[theme]
    chip = "display:inline-block;background:rgba(255,255,255,.22);border-radius:999px;padding:6px 14px;margin:4px 6px 4px 0;font-weight:700;font-size:15px"
    h = [f'<div style="max-width:600px;margin:auto;padding:30px;border-radius:30px;color:#fff;font-family:Segoe UI,Arial,sans-serif;'
         f'background:linear-gradient(135deg,{c1},{c2},{c3});box-shadow:0 18px 44px rgba(0,0,0,.35)">',
         '<div style="font-size:13px;letter-spacing:.16em;font-weight:800;opacity:.9">📡 FOMOMETER · MY CHECK-IN</div>',
         f'<div style="font-size:64px;margin:10px 0 0">{avatar}</div>']
    if show_name:
        h.append(f'<div style="font-size:30px;font-weight:800">{escape(nm)}</div><div style="opacity:.9">{escape(year or "")}</div>')
    h.append(f'<div style="font-size:22px;font-weight:800;margin:10px 0 2px">{who[0]} {who[1]}</div>')
    if show_scores:
        h.append('<div style="margin:12px 0">'
                 f'<span style="{chip}">📱 Dependence {r["bsmas_total"]}/30 · {r["bsmas_level"]}</span>'
                 f'<span style="{chip}">😵 FoMO {r["fomo_total"]}/25 · {r["fomo_level"]}</span>'
                 f'<span style="{chip}">💭 Risk signal {rng[0]}–{rng[1]}%</span></div>')
    if show_plan:
        h.append('<div style="margin-top:14px;font-weight:800;font-size:16px">🎯 My top habits</div>')
        for t, _ in plan[:3]:
            h.append(f'<div style="margin:6px 0;font-size:16px">{TIP_EMOJI.get(t, "✨")} {escape(t)}</div>')
    h.append(f'<div style="margin-top:18px;font-size:12px;opacity:.85">{dt.date.today()}</div></div>')
    return "".join(h)

def avatar_of(a):
    return a["avatar"].split()[0] if a["avatar"] else "🙂"

# ------------------------------------------------------------------ steps
if step == 0:
    st.markdown('<div class="welcome"><div class="stickers"><span>🎉</span><span>📱</span><span>✨</span><span>🦄</span><span>🎈</span></div>'
                '<h2>Welcome, awesome human! 👋</h2><p>Let\'s start with the most important thing of all: <b>you</b>.</p></div>',
                unsafe_allow_html=True)
    with st.container(border=True):
        section("✍️", "What should I call you?", "A name, a nickname, a superhero alias… anything goes!")
        if "w_name" not in st.session_state:
            st.session_state["w_name"] = A["name"]
        A["name"] = st.text_input("Your name", key="w_name", placeholder="Type your name here… 😎", max_chars=20,
                                  label_visibility="collapsed")
        nm = A["name"].strip()
        if nm:
            bubble(avatar_of(A), f"Nice to meet you, <b>{escape(nm)}</b>! 🎉 That's a great name.")
        else:
            bubble("🤖", "Psst… I get shy without a name! <small>(Type one and press Enter ↵, or skip and I'll call you Friend.)</small>")
    with st.container(border=True):
        section("🎭", "Pick your sticker!", "Tap the box and choose the buddy who will cheer you on")
        if "w_avatar" not in st.session_state and A["avatar"]:
            st.session_state["w_avatar"] = A["avatar"]
        A["avatar"] = st.selectbox("Sticker", AVATARS, index=None, key="w_avatar", placeholder="👇 Tap to choose your sticker",
                                   label_visibility="collapsed")
        if A["avatar"]:
            st.markdown(f'<div class="preview">{avatar_of(A)}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="center"><b>Meet your buddy: {A["avatar"].split(" ", 1)[1]}!</b></div>', unsafe_allow_html=True)
    with st.container(border=True):
        section("🌤️", "How are you feeling today?", "Just for fun, no wrong answers")
        pick(A, "mood", "mood", list(MOODS), horizontal=True)
        if A["mood"]:
            st.markdown(f"**{MOODS[A['mood']]}**")
    with st.container(border=True):
        section("📲", "Which app eats most of your time?", "Be honest, we won't tell!")
        pick(A, "app", "app", list(APPS), horizontal=True)
        if A["app"]:
            st.markdown(f"**{APPS[A['app']]}**")
    st.write("")
    st.button("Start the adventure! 🚀", type="primary", on_click=go_to, args=(1,))

elif step == 1:
    st.subheader("👋 Hey there! Let's get to know you")
    bubble("🤖", "<b>Hi, I'm your check-in buddy!</b><br>Answer honestly (not perfectly!). There are no right or wrong answers, "
                 "and nothing you type leaves this page.")
    with st.container(border=True):
        section("🧑", "Gender", "Pick the one that fits")
        pick(A, "gender", "gender", list(GENDERS), GENDERS)
    with st.container(border=True):
        section("🎂", "Age group", "Which bracket are you in?")
        pick(A, "age", "age", list(AGES), AGES)
    with st.container(border=True):
        section("🏫", "Year of study", "Where are you on your campus journey?")
        pick(A, "year", "year", list(YEARS), {k: f"{v} {k}" for k, v in YEARS.items()})
    ready = all(A[k] for k in ("gender", "age", "year"))
    if not ready:
        st.caption("👆 Pick one option in each box to continue!")
    st.write("")
    b1, b2, _ = st.columns([1, 1.3, 4])
    b1.button("⬅ Back", on_click=go_to, args=(0,))
    b2.button("Let's go! 🚀", type="primary", on_click=go_to, args=(2,), disabled=not ready)

elif step == 2:
    st.subheader("📱 Your social media life")
    bubble("🕵️", "Think about the <b>last year</b>. How often have you…")
    question_block([1, 2, 3, 4, 5], FREQ, A["bs"], "b", core.BSMAS_Q, BS_EMOJI)
    ready = all(a is not None for a in A["bs"])
    b1, b2, _ = st.columns([1, 1.3, 4])
    b1.button("⬅ Back", on_click=go_to, args=(1,))
    b2.button("Next: FoMO 😵 ➜", type="primary", on_click=go_to, args=(3,), disabled=not ready)

elif step == 3:
    st.subheader("😵 The FoMO check")
    bubble("👀", "Last round! <b>How true is each statement for you?</b>")
    question_block([1, 2, 3, 4, 5], TRUE, A["fo"], "f", core.FOMO_Q, FO_EMOJI)
    ready = all(a is not None for a in A["fo"])
    b1, b2, _ = st.columns([1, 1.5, 4])
    b1.button("⬅ Back", on_click=go_to, args=(2,))
    b2.button("Reveal my results ✨", type="primary", on_click=go_to, args=(4,), disabled=not ready)

else:
    r = core.analyse(A["bs"], A["fo"], A["gender"], A["age"])
    nm = A["name"].strip() or "Friend"
    av = avatar_of(A)
    me = r["bsmas_total"]
    lo_p, hi_p = r["prob_range"]
    below = sum(1 for t in REF if t < me)
    same = sum(1 for t in REF if t == me)
    pct_lo, pct_hi = round(below / len(REF) * 100), round((below + same) / len(REF) * 100)
    pct_txt = f"{pct_lo}–{pct_hi}%" if pct_lo != pct_hi else f"{pct_lo}%"
    pct_mid = (pct_lo + pct_hi) / 2
    badge = {"Low": "b-low", "Moderate": "b-mid", "High": "b-high", "Very high": "b-high", "Lower": "b-low", "Higher": "b-high"}
    bs_e, bs_m = BS_META[r["bsmas_level"]]
    fo_e, fo_m = FO_META[r["fomo_level"]]
    rk_e, rk_m = RISK_META[r["tier"]]

    score = ["Low", "Moderate", "High", "Very high"].index(r["bsmas_level"]) + ["Low", "Moderate", "High"].index(r["fomo_level"])
    if score <= 1:
        who = ("🧘", "The Zen Scroller", "You use social media on your terms. Seriously impressive. Keep it up!")
    elif score <= 3:
        who = ("😎", "The Casual Cruiser", "A healthy mix with a few sticky spots. Tiny tweaks will make a big difference.")
    elif score <= 5:
        who = ("🦸", "The Hyper-Connected Hero", "Your phone has real pull on you. Good news: the plan below is made for exactly this.")
    else:
        who = ("🐉", "The Scroll Dragon", "The feed is winning right now, but dragons can be tamed. Let's start small!")

    if not st.session_state.celebrated:
        st.session_state.celebrated = True
        if r["tier"] == "Lower" and r["bsmas_level"] in ("Low", "Moderate"):
            st.balloons()
        else:
            st.toast("Thanks for being honest, that takes guts 💪", icon="💜")

    st.subheader(f"{av} {escape(nm)}, your results are in! 🎉")
    st.markdown(f'<div class="result-hero"><div class="big">{who[0]}</div><div><h2>{escape(nm)}, you are: {who[1]}</h2><p>{who[2]}</p></div></div>',
                unsafe_allow_html=True)
    st.caption("👇 Tap a card to open or close it")

    # ================= flashcard 1: overview
    with st.expander("📊 Overview · your scores", expanded=True):
        g1, g2, g3 = st.columns(3)
        g1.plotly_chart(gauge(me, 6, 30, "📱 Social media dependence",
                              [(6, 12, GREEN), (12, 18, YELLOW), (18, 24, ORANGE), (24, 30, RED)]), use_container_width=True)
        g1.markdown(f'<div class="center"><span class="badge {badge[r["bsmas_level"]]}">{bs_e} {bs_m}</span></div>', unsafe_allow_html=True)
        g2.plotly_chart(gauge(r["fomo_total"], 5, 25, "😵 FoMO",
                              [(5, 10, GREEN), (10, 17, YELLOW), (17, 25, RED)]), use_container_width=True)
        g2.markdown(f'<div class="center"><span class="badge {badge[r["fomo_level"]]}">{fo_e} {fo_m}</span></div>', unsafe_allow_html=True)
        g3.plotly_chart(range_gauge(lo_p, hi_p, "💭 Wellbeing risk signal (likely range)",
                                    [(0, 30, GREEN), (30, 60, YELLOW), (60, 100, RED)]), use_container_width=True)
        g3.markdown(f'<div class="center"><span class="badge {badge[r["tier"]]}">{rk_e} {rk_m}</span></div>', unsafe_allow_html=True)
        st.caption("💡 The risk signal shows how much your answers look like students who reported low mood, as a likely range. "
                   "Green zone = great, red zone = worth some care.")

        if r["tier"] == "Higher":
            st.markdown('<div class="support">💜 <b>Your answers look like students who reported feeling low more often.</b> '
                        'You are definitely not alone, and it is a great moment to chat with a friend, a counsellor or a doctor. '
                        'Reaching out is a sign of strength! 🫂</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="good">🎉 <b>Your pattern looks nicely balanced!</b> Keep protecting your sleep 😴, movement 🏃 and offline time 🌳.</div>',
                        unsafe_allow_html=True)

        st.markdown("##### 🧑‍🤝‍🧑 Where do you land among the surveyed students?")
        xs = list(range(6, 31))
        cnt = Counter(REF)
        ys = [cnt.get(x, 0) for x in xs]
        cols = ["#ec4899" if x == me else ("#8b5cf6" if x < me else "#38bdf8") for x in xs]
        fig = go.Figure(go.Bar(x=xs, y=ys, marker=dict(color=cols, line=dict(width=0)),
                               hovertemplate="<b>%{y} students</b> scored %{x}<extra></extra>"))
        round_bars(fig, "30%")
        for x0, x1, c, lab in [(5.5, 12.5, GREEN, "🌿 Chill"), (12.5, 18.5, YELLOW, "🎢 Sticky"),
                               (18.5, 24.5, ORANGE, "🔥 Hooked"), (24.5, 30.5, RED, "🚨 Overload")]:
            fig.add_vrect(x0=x0, x1=x1, fillcolor=c, opacity=.10, layer="below", line_width=0,
                          annotation_text=lab, annotation_position="top", annotation_font=dict(size=13, color=TXT))
        fig.add_annotation(x=me, y=ys[me - 6], text="📍 You!", showarrow=True, arrowhead=2, arrowwidth=2,
                           arrowcolor="#ec4899", ay=-45, font=dict(size=16, color="#ec4899"))
        fig.update_layout(height=340, margin=dict(l=10, r=10, t=40, b=40), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", bargap=.12, showlegend=False, font=dict(color=TXT),
                          xaxis=dict(title="Social media dependence score (6 = low, 30 = high)", dtick=2, gridcolor=GRID),
                          yaxis=dict(title="Number of students", gridcolor=GRID), hoverlabel=dict(font_size=14))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('<span class="badge" style="background:#8b5cf6">Students who scored lower</span>'
                    '<span class="badge" style="background:#ec4899">You</span>'
                    '<span class="badge" style="background:#38bdf8">Students who scored higher</span>', unsafe_allow_html=True)
        note = ("That's on the high side, so let's sort a plan out together! 💪" if pct_mid >= 66 else
                "Right in the middle of the pack. 🙂" if pct_mid >= 33 else "Lower than most! Nice self-control. 🌟")
        st.write(f"🏅 Roughly **{pct_txt}** of the surveyed students scored at or below you. {note}")

    # ================= flashcard 2: profile
    with st.expander("🧭 Your profile · what stands out"):
        st.caption("Longer, redder bars = stronger pattern. Short green bars = you're doing great here.")
        labels = [f"{e} {l}" for e, l in zip(BS_EMOJI + FO_EMOJI, BS_LABELS + FO_LABELS)]
        vals = A["bs"] + A["fo"]
        words = {1: "Never / very rarely", 2: "Rarely", 3: "Sometimes", 4: "Often", 5: "Always / very often"}
        short = {1: "Never", 2: "Rarely", 3: "Sometimes", 4: "Often", 5: "Always"}
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        shade = {1: GREEN, 2: LIME, 3: YELLOW, 4: ORANGE, 5: RED}
        fig = go.Figure(go.Bar(
            y=[labels[i] for i in order], x=[vals[i] for i in order], orientation="h",
            marker=dict(color=[shade[vals[i]] for i in order], line=dict(width=0)),
            text=[short[vals[i]] for i in order], textposition="outside", textfont=dict(size=14, color=TXT),
            customdata=[words[vals[i]] for i in order],
            hovertemplate="<b>%{y}</b><br>You said: %{customdata}<extra></extra>"))
        round_bars(fig, "50%")
        fig.update_layout(height=540, margin=dict(l=10, r=70, t=10, b=40), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", showlegend=False, font=dict(color=TXT, size=14), bargap=.38,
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

    # ================= flashcard 3: action plan + challenge
    with st.expander("✅ Action plan · your 7-day challenge"):
        st.markdown("##### 🎯 Your personalised plan")
        for i, (title, advice) in enumerate(r["recommendations"]):
            tag = '<span class="badge b-high">🔥 Start here</span>' if i < 2 else '<span class="badge b-info">⏭ Next up</span>'
            st.markdown(f'<div class="card {"start" if i < 2 else "next"}"><span class="em">{TIP_EMOJI.get(title, "✨")}</span>{tag}<h4>{title}</h4>{advice}</div>',
                        unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("## 🏁 Your 7-day challenge")
        st.caption("Pick a day, tick your habits and watch your streak grow! 🎮")
        habits = [t for t, _ in r["recommendations"] if t not in ("Talk to someone",)][:3]
        em = [TIP_EMOJI.get(h, "✨") for h in habits]
        st.markdown("**Your habits:** " + " &nbsp;·&nbsp; ".join(f"{e} {h}" for e, h in zip(em, habits)))
        today = dt.date.today()
        dates = [today + dt.timedelta(days=i) for i in range(7)]
        S = st.session_state

        cols = st.columns(7)
        for d_i, c in enumerate(cols):
            with c, st.container(border=True):
                full = all(S.get(f"chk_{h_i}_{d_i}") for h_i in range(len(habits)))
                lab = "Today" if d_i == 0 else dates[d_i].strftime("%a")
                st.markdown(f'<div class="dayhead {"full" if full else ""}">{"⭐ " if full else ""}{lab}<small>{dates[d_i].strftime("%d %b")}</small></div>',
                            unsafe_allow_html=True)
                for h_i, h in enumerate(habits):
                    k = f"chk_{h_i}_{d_i}"
                    st.checkbox(f"{em[h_i]} {h.split()[0]}", key=k, on_change=tick, args=(k,), help=h)

        done = sum(1 for h_i in range(len(habits)) for d_i in range(7) if S.get(f"chk_{h_i}_{d_i}"))
        total = len(habits) * 7
        streak = 0
        for d_i in range(7):
            if all(S.get(f"chk_{h_i}_{d_i}") for h_i in range(len(habits))):
                streak += 1
            else:
                break
        if total:
            p = done / total
            lvl = ("🚀 Ready, set, go!" if done == 0 else "🌱 Nice start!" if p < .34 else "🔥 You're rolling!" if p < .67
                   else "🏆 Almost a legend!" if p < 1 else "👑 LEGEND UNLOCKED!")
            q1, q2 = st.columns([1, 2])
            with q1:
                d = go.Figure(go.Pie(values=[done, max(total - done, 0.0001)], hole=.72, sort=False, direction="clockwise",
                                     marker=dict(colors=["#8b5cf6", "rgba(128,128,128,.22)"]), textinfo="none", hoverinfo="skip"))
                d.add_annotation(text=f"<b>{round(p * 100)}%</b>", showarrow=False, font=dict(size=34, color="#8b5cf6"))
                d.update_layout(height=210, margin=dict(l=0, r=0, t=0, b=0), paper_bgcolor="rgba(0,0,0,0)", showlegend=False)
                st.plotly_chart(d, use_container_width=True)
            with q2:
                st.markdown(f"### {lvl}")
                st.markdown(f'<div class="xp"><div style="width:{round(p * 100)}%"></div></div>', unsafe_allow_html=True)
                st.markdown(f'<span class="streak">🔥 Streak: {streak} day{"s" if streak != 1 else ""}</span> &nbsp;·&nbsp; '
                            f'⭐ **{done}** of **{total}** ticks', unsafe_allow_html=True)
                ach = [("🌱 First step", done >= 1), ("⚡ Spark", done >= 5), ("🚀 Halfway hero", p >= .5),
                       ("🔥 3-day streak", streak >= 3), ("👑 Legend", done == total)]
                st.markdown("".join(f'<span class="ach {"on" if ok else "off"}">{"" if ok else "🔒 "}{n}</span>' for n, ok in ach), unsafe_allow_html=True)
            if done == total and not S.get("cw"):
                S["cw"] = True
                st.balloons()
            elif done < total:
                S["cw"] = False

    # ================= flashcard 4: share card
    with st.expander("📄 Share card · make it yours"):
        st.markdown("##### 🎨 Design your card")
        theme = st.radio("Card style", list(THEMES), horizontal=True, key="w_theme", label_visibility="collapsed")
        o1, o2, o3 = st.columns(3)
        s_name = o1.checkbox("👤 Show my name", value=True, key="w_sname")
        s_scores = o2.checkbox("📊 Show my scores", value=True, key="w_sscores")
        s_plan = o3.checkbox("🎯 Show my top habits", value=True, key="w_splan")
        card = card_html(theme, nm, av, who, r, (lo_p, hi_p), r["recommendations"], A["year"], s_name, s_scores, s_plan)
        st.markdown(card, unsafe_allow_html=True)

        lines = ["📡 FOMOMETER - MY CHECK-IN", f"📅 {dt.date.today()}"]
        if s_name:
            lines.append(f"👤 {nm} · {A['year']}")
        lines.append(f"{who[0]} I am: {who[1]}")
        if s_scores:
            lines += ["", f"{bs_e} Social media dependence: {me}/30 ({r['bsmas_level']}), roughly {pct_txt} of surveyed students scored at or below me",
                      f"{fo_e} FoMO: {r['fomo_total']}/25 ({r['fomo_level']})",
                      f"{rk_e} Wellbeing risk signal: {r['tier']} (likely range {lo_p}-{hi_p}%)"]
        if s_plan:
            lines += ["", "🎯 MY PLAN"] + [f"{i + 1}. {TIP_EMOJI.get(t, '✨')} {t}: {a}" for i, (t, a) in enumerate(r["recommendations"])]
        report = "\n".join(lines)

        st.markdown("##### 📋 Copy the text version")
        st.code(report, language=None)
        d1, d2, _ = st.columns([1.4, 1.4, 3])
        d1.download_button("⬇ Download card (.html)", f"<!doctype html><meta charset='utf-8'><title>My FoMOMeter card</title>"
                           f"<body style='margin:0;padding:32px;background:#0f0f14'>{card}</body>",
                           file_name="my_fomometer_card.html", mime="text/html", type="primary")
        d2.download_button("⬇ Download text (.txt)", report, file_name="my_checkin_summary.txt")

    st.divider()
    c1, c2, _ = st.columns([1.2, 1.2, 4])
    c1.button("⬅ Edit answers", on_click=go_to, args=(3,))
    c2.button("🔄 Start over", on_click=restart)
