MODEL = None   # set by the app after training
import pandas as pd, numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

BSMAS = [f"BSMAS{i}" for i in range(1, 7)]
PHQ = [f"PHQ{i}" for i in range(1, 10)]
FEATURES = BSMAS + ["Gender_c", "Age_c"]

def _prepare(path):
    df = pd.read_excel(path)
    df.columns = [c.strip() for c in df.columns]
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].astype(str).str.strip()
    freq = {"Very Rarely": 1, "Rarely": 2, "Sometimes": 3, "Often": 4, "Very Often": 5}
    phq_map = {"Not at all": 0, "Several Days": 1, "Half Day": 2, "Every day": 3}
    for c in BSMAS: df[c] = df[c].map(freq)
    for c in PHQ: df[c] = df[c].map(phq_map)
    df["Gender_c"] = df["Gender"].map({"Male": 0, "Female": 1})
    df["Age_c"] = df["Age"].map({"Below 20": 0, "21 to  25": 1, "21 to 25": 1, "Above 25": 2})
    df = df.dropna(subset=BSMAS + PHQ + ["Gender_c", "Age_c"]).copy()
    y = (df[PHQ].sum(axis=1) >= 10).astype(int)          # PHQ-9 >= 10
    return df[FEATURES].reset_index(drop=True), y.reset_index(drop=True)

def train_model(path="Raw_Dataset.xlsx"):
    X, y = _prepare(path)
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
    return model.fit(X, y)

BOOT = None   # set by the app: list of models trained on resampled data (used for the likely range)

def train_bootstrap(path="Raw_Dataset.xlsx", n=150, seed=0):
    """n logistic models, each trained on a random resample of the students. Their spread gives an honest range."""
    X, y = _prepare(path)
    rng = np.random.default_rng(seed)
    models = []
    while len(models) < n:
        idx = rng.integers(0, len(X), len(X))
        if y.iloc[idx].nunique() < 2:
            continue
        m = make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000))
        models.append(m.fit(X.iloc[idx], y.iloc[idx]))
    return models

def prob_range(row, prob):
    """Likely range (%) for the risk signal, rounded outward to the nearest 5."""
    if not BOOT:
        return max(0, int(prob * 100) - 10), min(100, int(prob * 100) + 10)
    ps = [m.predict_proba(row)[0, 1] for m in BOOT]
    lo, hi = np.percentile(ps, [10, 90])
    lo, hi = min(lo, prob), max(hi, prob)
    return int(max(0, np.floor(lo * 20) * 5)), int(min(100, np.ceil(hi * 20) * 5))

BSMAS_Q = [  # standard BSMAS wording (Andreassen) - 1 = Very rarely ... 5 = Very often
    "Spent a lot of time thinking about social media or planned use of social media?",
    "Felt an urge to use social media more and more?",
    "Used social media to forget about personal problems?",
    "Tried to cut down on social media use without success?",
    "Become restless or troubled if prohibited from using social media?",
    "Used social media so much that it has had a negative impact on your studies/job?",
]
FOMO_Q = [  # from the FoMO reference questionnaire - 1 = Never true ... 5 = True all the time
    "When I have a good time it is important for me to share the details online.",
    "I am afraid I will miss out on something if I don't stay connected to my online networks.",
    "I feel worried and uncomfortable when I can't access my social media accounts.",
    "I find it difficult to relax or sleep after spending time on social networking sites.",
    "I feel my brain 'burnout' with the constant connectivity of social media.",
]

def bsmas_level(t):   # illustrative bands, not a clinical cut-off
    return "Low" if t <= 12 else ("Moderate" if t <= 18 else ("High" if t <= 24 else "Very high"))

def fomo_level(t):    # illustrative bands (range 5-25), not a validated cut-off
    return "Low" if t <= 10 else ("Moderate" if t <= 17 else "High")

def risk_tier(p):
    return "Higher" if p >= 0.6 else ("Moderate" if p >= 0.3 else "Lower")

TIPS = {
 "salience": ("Schedule your scrolling", "Check apps at 2-3 set times a day, turn off non-essential notifications, and keep the phone out of sight while studying."),
 "tolerance": ("Cap your screen time", "Set daily app limits (Screen Time / Digital Wellbeing) and reduce by 10-15 minutes every week instead of quitting at once."),
 "mood": ("Find other ways to cope", "When you reach for the phone to escape a bad mood, try a 10-minute walk, music, journaling or calling a friend first."),
 "relapse": ("Make cutting down easier", "Log out of apps, move them off the home screen, use phone-free zones (bedroom, meals) and ask a friend to do a challenge with you."),
 "withdrawal": ("Practise short offline blocks", "Start with 15-30 phone-free minutes and lengthen slowly. The restless feeling usually fades within minutes."),
 "conflict": ("Protect study time", "Use focus blocks (e.g. 25 min study / 5 min break) with the phone in another room or on Do Not Disturb."),
 "fomo_miss": ("Reduce the 'I might miss something' pull", "Mute or unfollow accounts that make you feel behind, keep one close-friends chat for what matters, remember you only see others' highlights."),
 "fomo_sleep": ("Protect your sleep", "Stop scrolling 45-60 minutes before bed and charge the phone outside the bedroom."),
 "fomo_burnout": ("Recover from digital burnout", "Take a daily no-feed break and a longer screen-light period each week (hobby, outdoors, art, music)."),
 "fomo_share": ("Experience first, share later", "Enjoy the moment without posting; share afterwards or with a few people only."),
}

def recommend(bs, fo, bs_total, fo_total, tier):
    r = []
    keys = ["salience", "tolerance", "mood", "relapse", "withdrawal", "conflict"]
    for k, v in zip(keys, bs):
        if v >= 4: r.append((1 if v == 5 else 2, *TIPS[k]))
    if fo[1] >= 4 or fo[2] >= 4: r.append((2, *TIPS["fomo_miss"]))
    if fo[3] >= 4: r.append((1, *TIPS["fomo_sleep"]))
    if fo[4] >= 4: r.append((2, *TIPS["fomo_burnout"]))
    if fo[0] >= 4: r.append((3, *TIPS["fomo_share"]))
    if bs_total >= 13 or fo_total >= 11:
        r.append((2, "Move your body", "Aim for physical activity most days (brisk walk, sport, cycling, dance); WHO suggests ~60 min/day of moderate-to-vigorous activity for ages 5-17 and 150+ min/week for adults. Doing it with friends also replaces online connection with real connection."))
        r.append((3, "Plan real-life social time", "Schedule one face-to-face activity a week (club, team, study group, volunteering)."))
    if tier == "Higher":
        r.append((1, "Talk to someone", "Your answers resemble students who reported more depressive symptoms. Please consider talking to a trusted person, a university counsellor or a doctor, especially if low mood or worry is frequent."))
    if not r:
        r.append((3, "Keep your good habits", "Your pattern looks balanced. Keep regular sleep, activity and offline time."))
    return [(t, a) for _, t, a in sorted(r, key=lambda x: x[0])][:6]   # show the 6 most relevant tips

def analyse(bsmas, fomo, gender, age_band):
    """bsmas: six answers 1-5 | fomo: five answers 1-5 | gender 'Male'/'Female' | age_band 'Below 20'/'21 to 25'/'Above 25'"""
    g = {"Male": 0, "Female": 1}.get(gender, 0.5); a = {"Below 20": 0, "21 to 25": 1, "Above 25": 2}[age_band]
    row = pd.DataFrame([list(bsmas) + [g, a]], columns=FEATURES)
    prob = float(MODEL.predict_proba(row)[0, 1])
    bt, ft, tier = sum(bsmas), sum(fomo), risk_tier(prob)
    return dict(bsmas_total=bt, bsmas_level=bsmas_level(bt), fomo_total=ft, fomo_level=fomo_level(ft),
                prob=prob, prob_range=prob_range(row, prob), tier=tier, recommendations=recommend(bsmas, fomo, bt, ft, tier))

def show(res):
    print(f"Social-media dependence (BSMAS 6-30): {res['bsmas_total']} - {res['bsmas_level']}")
    print(f"FoMO (5-25): {res['fomo_total']} - {res['fomo_level']}")
    print(f"Estimated risk of depressive symptoms: {res['tier']} (p={res['prob']:.2f})\n")
    for t, a in res["recommendations"]: print("*", t, "\n  ", a, "\n")
    print("Note: screening aid, not a diagnosis. If you often feel low, anxious or overwhelmed, talk to a trusted person, counsellor or doctor. "
          "If you are in crisis, contact your local emergency number or helpline.")

def reference_totals(path="Raw_Dataset.xlsx"):
    """BSMAS totals (6-30) of the surveyed students, used to show where a user sits compared with them."""
    df = pd.read_excel(path)
    df.columns = [c.strip() for c in df.columns]
    freq = {"Very Rarely": 1, "Rarely": 2, "Sometimes": 3, "Often": 4, "Very Often": 5}
    for c in BSMAS:
        df[c] = df[c].astype(str).str.strip().map(freq)
    return df[BSMAS].dropna().sum(axis=1).astype(int).tolist()
