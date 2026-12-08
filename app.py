import os
import json
import html
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
MODEL = "openai/gpt-oss-20b"
REQUIRED = ["resume_id", "name", "role", "experience_years", "resume_text"]

st.set_page_config(page_title="ResumeFlix", page_icon="🎬", layout="wide")

CSS = """
<style>
.stApp {background:radial-gradient(circle at 15% 10%,rgba(229,9,20,.35),transparent 40%),radial-gradient(circle at 85% 35%,rgba(90,70,255,.28),transparent 40%),radial-gradient(circle at 40% 90%,rgba(229,9,20,.2),transparent 45%),#141414;background-attachment:fixed;}
.stApp, .stApp p, .stApp label, .stApp h1, .stApp h2, .stApp h3 {color:#fff;}
header[data-testid="stHeader"] {background:transparent;}
.logo {color:#E50914;font-size:34px;font-weight:900;letter-spacing:3px;margin-bottom:10px;}
.hero {padding:70px 40px;border-radius:24px;margin-bottom:26px;}
.hero h1 {font-size:46px;font-weight:800;margin:0 0 10px 0;}
.hero p {font-size:18px;color:#d2d2d2;max-width:600px;}
.chips span {display:inline-block;padding:6px 14px;border-radius:30px;margin-right:10px;font-size:14px;}
.rowtitle {font-size:22px;font-weight:700;margin:26px 0 10px 0;}
.row {display:flex;gap:14px;overflow-x:auto;padding:6px 4px 14px 4px;}
.card {min-width:240px;max-width:240px;border-radius:20px;padding:16px;transition:transform .2s;}
.card:hover {transform:scale(1.07);background:rgba(255,255,255,.16);}
.avatar {width:44px;height:44px;border-radius:50%;background:#E50914;display:flex;align-items:center;justify-content:center;font-weight:800;margin-bottom:10px;}
.cname {font-size:17px;font-weight:700;}
.meta {color:#46d369;font-size:13px;font-weight:600;margin:4px 0 8px 0;}
.snip {color:#b3b3b3;font-size:13px;line-height:1.4;}
.card,.hero,.chips span,[data-testid="stMetric"] {background:rgba(255,255,255,.08);backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%);border:1px solid rgba(255,255,255,.18);box-shadow:0 8px 32px rgba(0,0,0,.35);}
section[data-testid="stSidebar"] {background:rgba(0,0,0,.35);backdrop-filter:blur(22px);border-right:1px solid rgba(255,255,255,.12);}
[data-testid="stFileUploaderDropzone"] {background:rgba(255,255,255,.08);border:1px dashed rgba(255,255,255,.35);border-radius:18px;}
div[data-baseweb="input"] > div {background:rgba(255,255,255,.08) !important;border:1px solid rgba(255,255,255,.18);border-radius:16px;backdrop-filter:blur(14px);}
.stTabs [data-baseweb="tab-list"] {background:rgba(255,255,255,.08);backdrop-filter:blur(16px);border:1px solid rgba(255,255,255,.15);border-radius:18px;padding:6px;gap:6px;}
.stTabs [data-baseweb="tab"] {color:#b3b3b3;font-weight:600;}
.stTabs [aria-selected="true"] {color:#fff;background:rgba(255,255,255,.2);border-radius:13px;}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"] {display:none;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)
st.markdown('<div class="logo">RESUMEFLIX</div>', unsafe_allow_html=True)


def make_card(r):
    name = str(r["name"])
    initials = "".join(w[0] for w in name.split()[:2]).upper()
    snippet = html.escape(str(r["resume_text"])[:95]) + "..."
    return (
        '<div class="card">'
        f'<div class="avatar">{html.escape(initials)}</div>'
        f'<div class="cname">{html.escape(name)}</div>'
        f'<div class="meta">{html.escape(str(r["role"]))} · {r["experience_years"]:g} yrs</div>'
        f'<div class="snip">{snippet}</div>'
        '</div>'
    )


def extract_skills(text, skill_list):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None, "No API key found."
    prompt = (
        "Find which skills from this list are in the resume. "
        "Use the exact spelling from the skill list. "
        f"Skill list: {skill_list}. "
        'Answer ONLY with JSON like {"skills": ["Python"]}.\n\n'
        f"Resume: {text}"
    )
    try:
        client = Groq(api_key=key)
        reply = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
        )
        raw = reply.choices[0].message.content
        data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    except Exception as e:
        return None, f"AI problem: {e}"
    found = [s for s in data.get("skills", []) if s in skill_list]
    return found, None


def rank_resumes(job_text, data):
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None, "No API key found."
    valid = set(data["resume_id"].astype(str))
    items = [
        {"id": str(r["resume_id"]), "text": str(r["resume_text"])[:600]}
        for _, r in data.iterrows()
    ]
    prompt = (
        "Score each resume from 0 to 100 for how well it fits the job. "
        "Use ONLY the ids given. Give a short reason (max 15 words). "
        'Answer ONLY with JSON like {"scores": [{"id": "R001", "score": 80, "reason": "..."}]}.\n\n'
        f"Job: {job_text}\n\nResumes: {json.dumps(items)}"
    )
    try:
        client = Groq(api_key=key)
        reply = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0,
            max_completion_tokens=4000,
        )
        raw = reply.choices[0].message.content
        parsed = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
    except Exception as e:
        return None, f"AI problem: {e}"
    rows = []
    for item in parsed.get("scores", []):
        rid = str(item.get("id"))
        if rid not in valid:
            continue
        try:
            score = max(0, min(100, int(item.get("score"))))
        except (TypeError, ValueError):
            continue
        rows.append({"resume_id": rid, "score": score, "reason": str(item.get("reason", ""))[:150]})
    if not rows:
        return None, "The AI gave no valid scores. Try again."
    return pd.DataFrame(rows), None


with st.sidebar:
    st.header("Upload")
    file = st.file_uploader("Resumes CSV", type="csv")

if file is None:
    st.markdown(
        '<div class="hero"><h1>Find the right talent.<br>Fast.</h1>'
        '<p>Upload a CSV of resumes in the sidebar. We will find the skills '
        'and match every person to your job.</p></div>',
        unsafe_allow_html=True,
    )
    st.stop()

try:
    df = pd.read_csv(file)
except Exception:
    st.error("Could not read this file. Please upload a proper CSV.")
    st.stop()

if df.empty:
    st.error("The file is empty.")
    st.stop()

missing = [c for c in REQUIRED if c not in df.columns]
if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()

df["experience_years"] = pd.to_numeric(df["experience_years"], errors="coerce")

st.markdown(
    '<div class="hero"><h1>Your talent pool is ready.</h1>'
    '<p>Browse every candidate like a show. Pick a row, find your star.</p>'
    '<div class="chips">'
    f'<span>👤 {len(df)} resumes</span>'
    f'<span>🎭 {df["role"].nunique()} roles</span>'
    f'<span>⏱ {df["experience_years"].mean():.1f} yrs average</span>'
    '</div></div>',
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs(["🎬 Browse", "📊 Charts", "🎯 Match"])

with tab1:
    search = st.text_input("🔍 Search name or skill", placeholder="Try: Python")
    shown = df
    if search:
        mask = (
            df["name"].astype(str).str.contains(search, case=False)
            | df["resume_text"].astype(str).str.contains(search, case=False)
        )
        shown = df[mask]
    if shown.empty:
        st.warning("No resume found.")
    for role in shown["role"].value_counts().index:
        cards = "".join(make_card(r) for _, r in shown[shown["role"] == role].iterrows())
        st.markdown(
            f'<div class="rowtitle">{html.escape(str(role))}</div>'
            f'<div class="row">{cards}</div>',
            unsafe_allow_html=True,
        )

with tab2:
    left, right = st.columns(2)
    with left:
        st.subheader("Resumes per role")
        st.bar_chart(df["role"].value_counts(), color="#E50914")
    with right:
        st.subheader("Average experience per role")
        st.bar_chart(df.groupby("role")["experience_years"].mean(), color="#E50914")

with tab3:
    skills_text = st.text_input(
        "Skills to look for (comma separated)",
        "Python, SQL, Java, React, Docker, AWS, Pandas, Git",
    )
    skill_list = [s.strip() for s in skills_text.split(",") if s.strip()]
    choices = df["resume_id"].astype(str) + " - " + df["name"].astype(str)
    pick = st.selectbox("Choose a resume", choices)
    if st.button("Find skills"):
        row = df[df["resume_id"].astype(str) == pick.split(" - ")[0]].iloc[0]
        with st.spinner("AI is reading the resume..."):
            found, err = extract_skills(row["resume_text"], skill_list)
        if err:
            st.error(err)
        elif not found:
            st.warning("No skill from your list was found in this resume.")
        else:
            st.success("Skills found: " + ", ".join(found))

    st.divider()
    st.subheader("Match to a job")
    job_text = st.text_area("Paste the job description", height=150)
    if st.button("Rank all resumes"):
        if not job_text.strip():
            st.warning("Please paste a job description first.")
        else:
            with st.spinner("AI is scoring every resume..."):
                ranked, err = rank_resumes(job_text, df)
            if err:
                st.error(err)
            else:
                info = df[["resume_id", "name", "role"]].copy()
                info["resume_id"] = info["resume_id"].astype(str)
                out = ranked.merge(info, on="resume_id").sort_values("score", ascending=False)
                st.dataframe(
                    out[["resume_id", "name", "role", "score", "reason"]],
                    hide_index=True,
                    use_container_width=True,
                )
                st.bar_chart(out.set_index("name")["score"], color="#E50914")