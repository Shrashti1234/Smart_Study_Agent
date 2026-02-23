import os, sys, subprocess
try:
    import streamlit as st
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
    import streamlit as st

import datetime
import random
import time
import json


QUOTES = [
    "“Success is the sum of small efforts, repeated day in and day out.” 💪",
    "“Don’t watch the clock; do what it does. Keep going.” ⏳",
    "“The secret of getting ahead is getting started.” 🚀",
    "“Your future is created by what you do today, not tomorrow.” 🌟",
    "“Push yourself, because no one else is going to do it for you.” 🔥",
    "“Dream big. Start small. Act now.” 🌱"
]

TIME_SCALE = 5  



def divide_time(subjects, priorities, total_time):
    total_priority = sum(priorities.values())
    if total_priority == 0:
        total_priority = 1
    schedule = {sub: int((priorities[sub]/total_priority)*total_time) for sub in subjects}
    return schedule


def make_schedule(schedule, study_block=25, short_break=5, long_break=15):
    timeline = []
    block_count = 0
    for subject, total_time in schedule.items():
        remaining = total_time
        while remaining > 0:
            block = min(study_block, remaining)
            timeline.append((subject, "Study", block))
            remaining -= block
            block_count += 1
            if remaining > 0:
                if block_count % 4 == 0:
                    timeline.append(("Break", "Break", long_break))
                else:
                    timeline.append(("Break", "Break", short_break))
    return timeline


def save_log(timeline, filename="study_log.json"):
    data = {
        "date": str(datetime.date.today()),
        "sessions": [{"subject": s, "type": t, "duration": d} for s, t, d in timeline]
    }
    logs = []
    if os.path.exists(filename):
        with open(filename, "r") as f:
            try:
                logs = json.load(f)
            except:
                logs = []
    logs.append(data)
    with open(filename, "w") as f:
        json.dump(logs, f, indent=2)


def run_timeline_simulation(timeline, fast_mode=True):
    total_completed = 0
    for subject, typ, duration in timeline:
        if typ == "Break":
            st.markdown(f"<h3 style='color:#FFB74D;'>☕ {typ} for {duration} min</h3>", unsafe_allow_html=True)
        else:
            st.markdown(f"<h3 style='color:#81C784;'>📘 {typ} {subject} for {duration} min</h3>", unsafe_allow_html=True)


        scaled_time = duration / TIME_SCALE if fast_mode else duration * 60
        progress = st.progress(0)
        for sec in range(int(scaled_time)):
            time.sleep(1)
            progress.progress((sec + 1) / int(scaled_time))

        st.success(f"✅ {typ} completed!")
        if typ == "Study":
            total_completed += duration

    return total_completed



st.set_page_config(page_title="Smart Study Assistant", page_icon="📘", layout="wide")


st.markdown("""
<style>
body {
    background-color: #1C1C1C;
    color: #E0E0E0;
}
h1, h2, h3 {
    color: #81C784;
}
.stButton>button {
    background-color: #4CAF50;
    color: white;
    border-radius: 10px;
}
.stProgress>div>div>div>div {
    background-color: #81C784;
}
.stNumberInput>div>input, .stTextInput>div>input, .stSelectbox>div>div>div>div {
    background-color: #2E2E2E;
    color: #E0E0E0;
}
</style>
""", unsafe_allow_html=True)


st.markdown("""
<h1 style="text-align:center; color:#81C784;">📘 Smart Study Assistant</h1>
<p style="text-align:center; color:#B0BEC5;">Plan. Focus. Achieve. 🚀</p>
<hr style='border:1px solid #4CAF50'>
""", unsafe_allow_html=True)


st.sidebar.title("⚙️ Settings")
st.sidebar.info("AI-powered Study Assistant with Pomodoro timer & focus tracking")


subjects_input = st.text_input("Enter subjects separated by commas:")
total_time = st.number_input("Total study time available (minutes)", min_value=30, step=5)

priorities = {}
subjects = []
if subjects_input:
    subjects = [s.strip() for s in subjects_input.split(",") if s.strip()]
    st.markdown("### 🎯 Set Priority for Each Subject (1=Low,5=High)", unsafe_allow_html=True)
    for sub in subjects:
        priorities[sub] = st.slider(f"{sub}", 1, 5, 3)

st.markdown("### ⏳ Pomodoro Settings", unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)
with col1:
    study_block = st.number_input("Study block (min)", min_value=10, value=25)
with col2:
    short_break = st.number_input("Short break (min)", min_value=3, value=5)
with col3:
    long_break = st.number_input("Long break (min)", min_value=10, value=15)

fast_mode = st.checkbox("⚡ Fast Simulation Mode (5 min = 1 sec)", value=True)


if st.button("🚀 Generate Schedule"):
    if subjects and total_time > 0:
        schedule = divide_time(subjects, priorities, total_time)
        timeline = make_schedule(schedule, study_block, short_break, long_break)
        save_log(timeline)
        st.success("✅ Schedule Generated Successfully!")

        st.markdown("### 📅 Today's Schedule", unsafe_allow_html=True)
        for subject, typ, duration in timeline:
            icon = "📘" if typ == "Study" else "☕"
            st.markdown(f"- {icon} **{typ} {subject if typ=='Study' else ''}** → {duration} min", unsafe_allow_html=True)

        st.markdown("### 📊 Study Time Distribution", unsafe_allow_html=True)
        st.bar_chart(schedule)

        st.info("💬 Motivation: " + random.choice(QUOTES))


if st.button("▶️ Start Live Timer"):
    if subjects and total_time > 0:
        st.write("⏳ Timer started...")
        schedule = divide_time(subjects, priorities, total_time)
        timeline = make_schedule(schedule, study_block, short_break, long_break)
        total_study = run_timeline_simulation(timeline, fast_mode)
        st.balloons()
        st.success(f"🏁 Session Complete! Total Study Time: {total_study} min")
        st.info("💬 Motivation: " + random.choice(QUOTES))



if __name__ == "__main__":
    print("\n⚠️  Please run this app using:")
    print("   streamlit run smart_study.py\n")