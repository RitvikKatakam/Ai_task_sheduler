import streamlit as st
from datetime import datetime

from nlp.preprocess import preprocess
from nlp.intent import classify_intent
from nlp.entities import extract_entities
from nlp.similarity import is_duplicate

from planner.scheduler import schedule
from utils.llm import generate_llm_summary
from utils.notifications import should_notify
from data.state import init_state, save_state

# ---------------- CONFIG ----------------
st.set_page_config("NLP To-Do App", "🧠", layout="wide")

# ---------------- USER LOGIN ----------------
username = st.text_input("👤 Enter your name")
if not username:
    st.stop()

st.title(f"🧠 {username}'s Workspace")
st.caption("Shared NLP-powered task management")

# ---------------- GLOBAL STATE ----------------
if "state" not in st.session_state:
    st.session_state.state = init_state()

state = st.session_state.state

# Initialize user if new
if username not in state:
    state[username] = {
        "active": [],
        "archived": [],
        "history": []
    }
    save_state(state)

# ---------------- ADD TASK ----------------
st.subheader("➕ Add Task")

task_input = st.text_input("Task description")

col_date, col_time = st.columns(2)
with col_date:
    selected_date = st.date_input("📅 Due date", value=None)
with col_time:
    selected_time = st.time_input("⏰ Due time", value=None)

if st.button("Add Task"):
    if classify_intent(task_input) == "ADD":
        if is_duplicate(state[username]["active"], task_input):
            st.warning("Duplicate task detected")
        else:
            entities = extract_entities(task_input)
            due_datetime = entities.get("due_datetime")

            if selected_date and selected_time:
                due_datetime = datetime.combine(selected_date, selected_time)

            task = {
                "id": f"{username}_T{len(state[username]['active'])+1}",
                "owner": username,
                "raw": task_input,
                "processed": preprocess(task_input),
                "priority": entities["priority"],
                "due_datetime": due_datetime,
                "created_at": datetime.now(),
                "notified": False
            }

            state[username]["active"].append(task)
            save_state(state)
            st.success("Task added")

# ---------------- MY TASKS ----------------
st.subheader("📋 My Tasks")

my_tasks = schedule(state[username]["active"])

def format_dt(dt):
    return dt.strftime("%d %b %Y %I:%M %p") if dt else "N/A"

for task in my_tasks:
    col1, col2, col3 = st.columns([4, 1, 1])

    with col1:
        st.write(f"**{task['raw']}**")
        st.caption(f"Priority: {task['priority']} | Due: {format_dt(task['due_datetime'])}")

    with col2:
        if st.button("✔ Done", key=f"done_{task['id']}"):
            state[username]["archived"].append(task)
            state[username]["history"].append(task)
            state[username]["active"] = [
                t for t in state[username]["active"]
                if t["id"] != task["id"]
            ]
            save_state(state)
            st.experimental_rerun()

    with col3:
        if st.button("🗑 Delete", key=f"del_{task['id']}"):
            state[username]["history"].append(task)
            state[username]["active"] = [
                t for t in state[username]["active"]
                if t["id"] != task["id"]
            ]
            save_state(state)
            st.experimental_rerun()

# ---------------- NOTIFICATIONS (OWN TASKS ONLY) ----------------
for task in state[username]["active"]:
    if should_notify(task):
        st.toast(f"⏰ Reminder: {task['raw']}", icon="🔔")
        task["notified"] = True
        save_state(state)

# ---------------- TEAM TASKS (VIEW ONLY) ----------------
st.subheader("👥 Team Tasks (View Only)")

for user, data in state.items():
    if user == username:
        continue

    with st.expander(f"📁 {user}'s Tasks"):
        # Support legacy / malformed formats: data may be a dict with 'active', or a list
        active_list = None
        if isinstance(data, dict):
            active = data.get("active")
            if isinstance(active, list):
                active_list = active
        elif isinstance(data, list):
            active_list = data

        if not active_list:
            st.write("No tasks or unexpected data format")
            continue

        for t in schedule(active_list):
            st.write(f"• {t['raw']}")
            st.caption(
                f"Priority: {t['priority']} | Due: {format_dt(t['due_datetime'])}"
            )

# ---------------- ANALYTICS ----------------
st.subheader("📊 My Analytics")

total = len(state[username]["active"]) + len(state[username]["archived"])
completed = len(state[username]["archived"])

st.metric("Total Tasks", total)
st.metric("Completed", completed)
st.metric("Completion Rate", f"{(completed/total*100):.1f}%" if total else "0%")

# ---------------- AI SUMMARY ----------------
summary = generate_llm_summary(state[username]["active"])
if summary:
    st.subheader("🤖 AI Summary (Powered by Grok)")
    st.success(summary)
