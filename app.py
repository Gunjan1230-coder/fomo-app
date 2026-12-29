import base64
import copy
import datetime as dt
import json
import random
import zlib
from collections import Counter
from html import escape
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st
import core
import visuals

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

@st.cache_data
def avatar_cache():
    """base64 PNGs of every avatar (None = the grey 'nobody yet' silhouette)."""
    return {i: visuals.avatar_b64(i, 168) for i in list(range(len(visuals.AVATAR_SPECS))) + [None]}

@st.cache_data
def card_png(*args):
    return visuals.make_card_png(*args)

DB_PATH = Path(__file__).with_name("user_progress.json")   # saved 7-day challenges, keyed by name

def _db():
    try:
        return json.loads(DB_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}

def find_saved(name):
    return _db().get(name.strip().lower())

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

/* answer options: big coloured cards, one per line (colours are added per button) */
[class*="st-key-opt_"]{width:100%}
[class*="st-key-opt_"] button{width:100%;min-height:3.7rem;padding:.6rem 1.4rem;border-radius:20px!important;justify-content:flex-start!important;
text-align:left;transition:transform .15s,box-shadow .15s}
[class*="st-key-opt_"] button>div{justify-content:flex-start!important;width:100%}
[class*="st-key-opt_"] button p{font-size:1.4rem!important;font-weight:700!important;text-align:left}
[class*="st-key-opt_"] button:hover{transform:translateX(8px) scale(1.01)}
[class*="st-key-opt_mood"] button p,[class*="st-key-opt_app"] button p{font-size:1.55rem!important}
/* round avatar picker */
[class*="st-key-av_"] button{width:84px!important;height:84px!important;min-height:0!important;padding:0!important;border-radius:50%!important;
background-size:cover!important;background-position:center!important;border:4px solid transparent!important;color:transparent!important;transition:transform .15s}
[class*="st-key-av_"] button p{display:none}
[class*="st-key-av_"] button:hover{transform:scale(1.14)}
.avbig{width:150px;height:150px;border-radius:50%;box-shadow:0 10px 26px rgba(99,102,241,.45);animation:bounce 1.8s ease-in-out infinite;border:5px solid #fff}
.bubble img{width:62px;height:62px;border-radius:50%;animation:wiggle 2.5s ease-in-out infinite}
.resume{padding:1.1rem 1.3rem;border-radius:22px;margin:.6rem 0 1rem;background:linear-gradient(135deg,rgba(34,197,94,.20),rgba(6,182,212,.18));
border:2px solid rgba(34,197,94,.55);animation:pop .4s ease}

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

MOODS = {"😄 Amazing": "You're glowing today! Let's keep it going. ✨", "🙂 Good": "Good vibes only. Love that! 🌈",
         "😞 Bad": "Sorry it's a rough one. We'll go gently. 🫶", "😴 Tired": "Sleepy squad! A good plan will help. 🛌",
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
            "bs": [None] * 6, "fo": [None] * 5, "theme": "🌈 Sunset", "start": None, "ticks": {}}

if "step" not in st.session_state:
    st.session_state.step = 0
if "A" not in st.session_state:
    st.session_state.A = new_answers()
if "celebrated" not in st.session_state:
    st.session_state.celebrated = False
if "nav" not in st.session_state:
    st.session_state.nav = 0                    # goes up on every page change, so we know when to scroll to the top
A = st.session_state.A

TOASTS = {0: ("Back to the start!", "🏠"), 1: ("Yay, nice to meet you!", "🤝"), 2: ("Great start! Now the fun part", "🚀"),
          3: ("Almost there, just 5 more!", "🔥"), 4: ("Ta-da! Your results are ready", "🎉")}

def save_progress():
    """Save this person's answers + 7-day challenge under their name so they can resume later."""
    a = st.session_state.A
    key = a["name"].strip().lower()
    if not key:
        return
    try:
        db = _db()
        db[key] = copy.deepcopy(a)
        tmp = DB_PATH.with_suffix(".tmp")
        tmp.write_text(json.dumps(db, ensure_ascii=False), encoding="utf-8")
        tmp.replace(DB_PATH)
    except Exception:
        pass                                   # read-only hosting: the app still works, it just can't remember you

def go_to(n):
    st.session_state.step = n
    st.session_state.nav += 1
    a = st.session_state.A
    if n == 4:
        st.session_state.celebrated = False
        if not a["start"]:
            a["start"] = dt.date.today().isoformat()
        save_progress()
    msg, icon = TOASTS[n]
    st.toast(msg, icon=icon)

def clear_widgets():
    for k in list(st.session_state.keys()):
        if isinstance(k, str) and (k.startswith("chk_") or k.startswith("w_")):
            del st.session_state[k]

def restart():
    st.session_state.step = 0
    st.session_state.nav += 1
    st.session_state.A = new_answers()
    st.session_state.celebrated = False
    st.session_state.cw = False
    clear_widgets()
    st.toast("Fresh start! New you, new scroll 🌱", icon="🔄")

def resume(rec):
    a = st.session_state.A
    a.clear()
    a.update(new_answers())
    a.update(copy.deepcopy(rec))
    clear_widgets()
    st.session_state.cw = False
    go_to(4)

def new_challenge():
    a = st.session_state.A
    a["start"] = dt.date.today().isoformat()
    a["ticks"] = {}
    clear_widgets()
    st.session_state.cw = False
    save_progress()
    st.session_state.toast = ("New 7-day challenge started! 🚀", "🏁")

def tick(wkey, tkey):
    on = bool(st.session_state.get(wkey))
    st.session_state.A["ticks"][tkey] = on
    save_progress()
    if on:
        st.session_state.toast = (random.choice(PRAISE), "⭐")

def setv(store, field, value):
    store[field] = value

def set_avatar(i):
    st.session_state.A["avatar"] = i
    st.toast("Looking good! 😎", icon="🎭")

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

PALETTE = ["#6366f1", "#ec4899", "#f59e0b", "#10b981", "#06b6d4", "#8b5cf6", "#f43f5e", "#84cc16"]

def avatar_src(idx):
    return "data:image/png;base64," + avatar_cache()[idx]

def avatar_img(idx, size=None):
    st_ = f' style="width:{size}px;height:{size}px;border-radius:50%;vertical-align:middle"' if size else ""
    return f'<img src="{avatar_src(idx)}"{st_}>'

def bubble(face, text):
    st.markdown(f'<div class="bubble"><span class="face">{face}</span><div>{text}</div></div>', unsafe_allow_html=True)

def section(emoji, title, sub):
    st.markdown(f'<div class="sec"><span class="se">{emoji}</span><div><div class="st">{title}</div><div class="ss">{sub}</div></div></div>',
                unsafe_allow_html=True)

def choice(group, values, labels, store, field):
    """One big coloured card-button per option, one per line. Nothing is pre-selected unless store[field] already has a value."""
    cur = store[field]
    css = []
    for i, v in enumerate(values):
        c, c2 = PALETTE[i % len(PALETTE)], PALETTE[(i + 1) % len(PALETTE)]
        base = f".st-key-opt_{group}_{i} button"
        if cur == v:
            css.append(f"{base}{{background:linear-gradient(90deg,{c},{c2})!important;border:2px solid transparent!important;"
                       f"box-shadow:0 10px 24px {rgba(c, .5)}!important}}{base} p{{color:#fff!important}}")
        else:
            css.append(f"{base}{{background:{rgba(c, .15)}!important;border:2px solid {rgba(c, .7)}!important}}"
                       f"{base}:hover{{box-shadow:0 8px 20px {rgba(c, .45)}!important}}")
    st.markdown("<style>" + "".join(css) + "</style>", unsafe_allow_html=True)
    for i, v in enumerate(values):
        st.button(("✅  " if cur == v else "") + labels[v], key=f"opt_{group}_{i}", on_click=setv, args=(store, field, v))

def question_block(options, labels, answers, prefix, texts, emojis):
    for i, q in enumerate(texts):
        st.markdown(f'<div class="qcard"><span class="qe">{emojis[i]}</span><div><div class="qn">Question {i + 1} of {len(texts)}</div>'
                    f'<div class="qt">{q}</div></div></div>', unsafe_allow_html=True)
        choice(f"{prefix}{i}", options, labels, answers, i)
    n = sum(a is not None for a in answers)
    if n < len(answers):
        st.caption(f"👆 Answered {n} of {len(answers)}. Answer them all to continue!")
    else:
        st.caption("✅ All answered. You're good to go!")

def avatar_picker():
    left, right = st.columns([1, 2.4])
    with left:
        st.markdown(f'<img class="avbig" src="{avatar_src(A["avatar"])}">', unsafe_allow_html=True)
    with right:
        label = "👇 Tap to change your sticker" if A["avatar"] is not None else "👇 Tap to choose your sticker"
        box = st.popover(label) if hasattr(st, "popover") else st.expander(label)
        with box:
            st.markdown("**Pick the face you like best**")
            cache = avatar_cache()
            css = []
            for i in range(len(visuals.AVATAR_SPECS)):
                ring = "border-color:#6366f1!important;box-shadow:0 0 0 4px rgba(99,102,241,.4)!important;" if A["avatar"] == i else ""
                css.append(f".st-key-av_{i} button{{background-image:url('data:image/png;base64,{cache[i]}')!important;{ring}}}")
            st.markdown("<style>" + "".join(css) + "</style>", unsafe_allow_html=True)
            for row in range(3):
                for j, col in enumerate(st.columns(6)):
                    i = row * 6 + j
                    with col:
                        st.button(str(i + 1), key=f"av_{i}", on_click=set_avatar, args=(i,))
        if A["avatar"] is not None:
            st.markdown("**Looking good! 😎**")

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

# Newer Streamlit features are used when available; older versions still run without them.
fragment = getattr(st, "fragment", None) or getattr(st, "experimental_fragment", None) or (lambda f: f)

def card(label, key, **kw):
    try:
        return st.expander(label, key=key, **kw)      # newer Streamlit remembers that the card is open
    except TypeError:
        return st.expander(label, **kw)

@fragment
def challenge(r):
    """The 7-day challenge. As a fragment, a tick reruns only this block, so the card around it stays open."""
    A = st.session_state.A
    if "toast" in st.session_state:
        msg, icon = st.session_state.pop("toast")
        st.toast(msg, icon=icon)
    st.markdown("---")
    st.markdown("## 🏁 Your 7-day challenge")
    S = st.session_state
    if not A["start"]:
        A["start"] = dt.date.today().isoformat()
    start = dt.date.fromisoformat(A["start"])
    today = dt.date.today()
    passed = (today - start).days                  # 0 on the first day
    if A["name"].strip():
        st.caption("💾 Your progress is saved under your name. Come back any time and type the same name on the welcome page to resume!")
    else:
        st.caption("💡 Add your name on the welcome page and I'll save your progress so you can come back to it.")
    habits = [t for t, _ in r["recommendations"] if t not in ("Talk to someone",)][:3]
    em = [TIP_EMOJI.get(h, "✨") for h in habits]
    st.markdown("**Your habits:** " + " &nbsp;·&nbsp; ".join(f"{e} {h}" for e, h in zip(em, habits)))
    st.caption("Tick today's habits. Each new day unlocks on its own, so check in daily! 🔓")

    tk = lambda h, d: bool(A["ticks"].get(f"{h}|{d}"))
    cols = st.columns(7)
    for d_i, c in enumerate(cols):
        with c, st.container(border=True):
            date = start + dt.timedelta(days=d_i)
            locked = d_i > passed
            full = bool(habits) and all(tk(h, d_i) for h in habits)
            lab = "Today" if d_i == passed else date.strftime("%a")
            sub = "🔒 soon" if locked else date.strftime("%d %b")
            st.markdown(f'<div class="dayhead {"full" if full else ""}">{"⭐ " if full else ""}{lab}<small>{sub}</small></div>',
                        unsafe_allow_html=True)
            for h_i, h in enumerate(habits):
                wkey = f"chk_{zlib.crc32(h.encode())}_{d_i}"
                if wkey not in S:
                    S[wkey] = tk(h, d_i)
                st.checkbox(f"{em[h_i]} {h.split()[0]}", key=wkey, disabled=locked, on_change=tick, args=(wkey, f"{h}|{d_i}"), help=h)

    done = sum(1 for h in habits for d_i in range(7) if tk(h, d_i))
    total = len(habits) * 7
    streak = 0
    for d_i in range(7):
        if habits and all(tk(h, d_i) for h in habits):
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
    if passed > 6:
        st.success("🎓 Your 7 days are over. Amazing effort! Ready for another round?")
        st.button("🔁 Start a new 7-day challenge", type="primary", on_click=new_challenge)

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
            bubble(avatar_img(A["avatar"]), f"Nice to meet you, <b>{escape(nm)}</b>! 🎉 That's a great name.")
            saved = find_saved(nm)
            if saved and saved.get("start"):
                done_n = sum(1 for v in saved.get("ticks", {}).values() if v)
                st.markdown(f'<div class="resume">🎉 <b>Welcome back, {escape(saved["name"])}!</b> I found your saved 7-day challenge '
                            f'(started {saved["start"]}), with ⭐ <b>{done_n}</b> ticks so far.</div>', unsafe_allow_html=True)
                st.button("▶ Resume my challenge", type="primary", on_click=resume, args=(saved,))
                st.caption("…or just carry on below to start fresh.")
        else:
            bubble(avatar_img(None), "Psst… I get shy without a name! <small>(Type one and press Enter ↵, or skip and I'll call you Friend.)</small>")
    with st.container(border=True):
        section("🎭", "Pick your sticker!", "Tap the button and choose the face that feels like you")
        avatar_picker()
    with st.container(border=True):
        section("🌤️", "How are you feeling today?", "Just for fun, no wrong answers")
        choice("mood", list(MOODS), {k: k for k in MOODS}, A, "mood")
        if A["mood"]:
            st.markdown(f"**{MOODS[A['mood']]}**")
    with st.container(border=True):
        section("📲", "Which app eats most of your time?", "Be honest, we won't tell!")
        choice("app", list(APPS), {k: k for k in APPS}, A, "app")
        if A["app"]:
            st.markdown(f"**{APPS[A['app']]}**")
    st.write("")
    st.button("Start the adventure! 🚀", type="primary", on_click=go_to, args=(1,))

elif step == 1:
    st.subheader("👋 Hey there! Let's get to know you")
    bubble(avatar_img(A["avatar"]), "<b>Hi, I'm your check-in buddy!</b><br>Answer honestly (not perfectly!). There are no right or wrong answers. "
                                   "Your answers stay private. Only your 7-day challenge is saved under your name so you can come back to it.")
    with st.container(border=True):
        section("🧑", "Gender", "Pick the one that fits")
        choice("gender", list(GENDERS), GENDERS, A, "gender")
    with st.container(border=True):
        section("🎂", "Age group", "Which bracket are you in?")
        choice("age", list(AGES), AGES, A, "age")
    with st.container(border=True):
        section("🏫", "Year of study", "Where are you on your campus journey?")
        choice("year", list(YEARS), {k: f"{v} {k}" for k, v in YEARS.items()}, A, "year")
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

    fx = st.empty()
    if not st.session_state.celebrated:
        st.session_state.celebrated = True
        if r["tier"] == "Lower" and r["bsmas_level"] in ("Low", "Moderate"):
            fx.balloons()
        else:
            st.toast("Thanks for being honest, that takes guts 💪", icon="💜")

    st.markdown(f'### {avatar_img(A["avatar"], 52)} {escape(nm)}, your results are in! 🎉', unsafe_allow_html=True)
    st.markdown(f'<div class="result-hero"><div class="big">{who[0]}</div><div><h2>{escape(nm)}, you are: {who[1]}</h2><p>{who[2]}</p></div></div>',
                unsafe_allow_html=True)
    st.caption("👇 Tap a card to open or close it")

    # ================= flashcard 1: overview
    with card("📊 Overview · your scores", expanded=True, key="card_overview"):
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
    with card("🧭 Your profile · what stands out", key="card_profile"):
        st.caption("Longer, redder bars = stronger pattern. Short green bars = you're doing great here.")
        labels = [f"{e} {l}" for e, l in zip(BS_EMOJI + FO_EMOJI, BS_LABELS + FO_LABELS)]
        vals = A["bs"] + A["fo"]
        words = {1: "Never / very rarely", 2: "Rarely", 3: "Sometimes", 4: "Often", 5: "Always / very often"}
        short = {1: "Never", 2: "Rarely", 3: "Sometimes", 4: "Often", 5: "Always"}
        order = sorted(range(len(vals)), key=lambda i: vals[i])        # lowest at the bottom, highest at the top
        shade = {1: GREEN, 2: LIME, 3: YELLOW, 4: ORANGE, 5: RED}
        W = 30                                                          # bar thickness in px; round caps = circles of the same size
        fig = go.Figure()
        for i in order:
            col = shade[vals[i]]
            fig.add_trace(go.Scatter(
                x=[0, vals[i]], y=[labels[i]] * 2, mode="lines+markers+text", cliponaxis=False, showlegend=False,
                line=dict(color=col, width=W), marker=dict(color=col, size=W),
                text=["", f"   {short[vals[i]]}"], textposition="middle right", textfont=dict(size=15, color=TXT),
                hovertemplate=f"<b>{labels[i]}</b><br>You said: {words[vals[i]]}<extra></extra>"))
        fig.update_layout(height=560, margin=dict(l=10, r=80, t=10, b=40), paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", font=dict(color=TXT, size=14),
                          xaxis=dict(range=[-.25, 6.3], tickvals=[1, 2, 3, 4, 5], ticktext=["Never", "Rarely", "Sometimes", "Often", "Always"],
                                     gridcolor=GRID, zeroline=False),
                          yaxis=dict(automargin=True, categoryorder="array", categoryarray=[labels[i] for i in order], showgrid=False))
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
    with card("✅ Action plan · your 7-day challenge", key="card_plan"):
        st.markdown("##### 🎯 Your personalised plan")
        for i, (title, advice) in enumerate(r["recommendations"]):
            tag = '<span class="badge b-high">🔥 Start here</span>' if i < 2 else '<span class="badge b-info">⏭ Next up</span>'
            st.markdown(f'<div class="card {"start" if i < 2 else "next"}"><span class="em">{TIP_EMOJI.get(title, "✨")}</span>{tag}<h4>{title}</h4>{advice}</div>',
                        unsafe_allow_html=True)

        challenge(r)

    # ================= flashcard 4: share card
    with card("📄 Share card · customize your own", key="card_share"):
        st.markdown("##### 🎨 Pick a style")
        choice("theme", list(THEMES), {k: k for k in THEMES}, A, "theme")
        o1, o2, o3 = st.columns(3)
        s_name = o1.checkbox("👤 Show my name", value=True, key="w_sname")
        s_scores = o2.checkbox("📊 Show my scores", value=True, key="w_sscores")
        s_plan = o3.checkbox("🎯 Show my top habits", value=True, key="w_splan")
        chips = (f"Dependence {me}/30 · {r['bsmas_level']}", f"FoMO {r['fomo_total']}/25 · {r['fomo_level']}",
                 f"Risk signal {lo_p}–{hi_p}%") if s_scores else None
        top_habits = tuple(t for t, _ in r["recommendations"][:3]) if s_plan else None
        png = card_png(THEMES[A["theme"] or "🌈 Sunset"], nm if s_name else None, A["avatar"], A["year"] if s_name else None,
                       who[1], chips, top_habits, str(dt.date.today()))
        st.image(png, width=520)
        st.download_button("⬇ Download my card (PNG)", png, file_name="my_fomometer_card.png", mime="image/png", type="primary")

    st.divider()
    c1, c2, _ = st.columns([1.2, 1.2, 4])
    c1.button("⬅ Edit answers", on_click=go_to, args=(3,))
    c2.button("🔄 Start over", on_click=restart)

# ------------------------------------------------------------------ open every new page at the top
# Kept at the very end so the page is already drawn. The number changes on each page change, which re-runs the script.
if st.session_state.nav:
    scroll_js = f"""<script>
    (() => {{
      const nav = {st.session_state.nav};
      const up = () => {{
        document.querySelectorAll('[data-testid="stMain"], [data-testid="stAppViewContainer"], section.main')
          .forEach(el => el.scrollTo(0, 0));
        window.scrollTo(0, 0);
      }};
      up(); setTimeout(up, 100); setTimeout(up, 400);
    }})();
    </script>"""
    try:
        st.html(scroll_js, unsafe_allow_javascript=True)
    except TypeError:                                  # older Streamlit
        import streamlit.components.v1 as components
        components.html(scroll_js.replace("document.", "window.parent.document.").replace("window.scrollTo", "window.parent.scrollTo"), height=0)
