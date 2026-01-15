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
st.set_page_config(
    page_title="TaskMind AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------- CLEAN WHITE UI + BLUE/GREEN BUTTONS ----------------
st.markdown("""
<style>
/* -------- GLOBAL -------- */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #ffffff !important;
    color: #000000 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #cccccc !important;
}

/* Text */
h1, h2, h3, h4, p, span, label, div {
    color: #000000 !important;
}

/* -------- INPUTS -------- */
input, textarea, select {
    background-color: #ffffff !important;
    color: #000000 !important;
    border: 1.5px solid #000000 !important;
    border-radius: 6px !important;
}

/* -------- BUTTONS (BLUE → GREEN) -------- */
.stButton > button {
    background: linear-gradient(135deg, #1e90ff, #00c853) !important;
    color: #ffffff !important;
    border-radius: 6px !important;
    border: none !important;
    font-weight: 600 !important;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #1565c0, #00a152) !important;
}

/* -------- DATE INPUT -------- */
[data-testid="stDateInput"] input {
    background-color: #ffffff !important;
    color: #000000 !important;
    border: 2px solid #000000 !important;
}

/* Calendar */
.react-datepicker,
.react-datepicker__header,
.react-datepicker__month,
.react-datepicker__day,
.react-datepicker__day-name,
.react-datepicker__current-month {
    background-color: #ffffff !important;
    color: #000000 !important;
}

/* Selected date */
.react-datepicker__day--selected,
.react-datepicker__day--keyboard-selected {
    background-color: #000000 !important;
    color: #ffffff !important;
}

/* Hover date */
.react-datepicker__day:hover {
    background-color: #e6e6e6 !important;
    color: #000000 !important;
}

/* -------- TIME INPUT -------- */
[data-testid="stTimeInput"] input {
    background-color: #ffffff !important;
    color: #000000 !important;
    border: 2px solid #000000 !important;
}

/* Time dropdown */
.react-datepicker__time-container,
.react-datepicker__time-box,
.react-datepicker__time-list,
.react-datepicker__time-list-item {
    background-color: #ffffff !important;
    color: #000000 !important;
}

/* Hover time */
.react-datepicker__time-list-item:hover {
    background-color: #e6e6e6 !important;
    color: #000000 !important;
}

/* -------- METRICS -------- */
[data-testid="metric-container"] {
    background-color: #ffffff !important;
    border: 1px solid #000000 !important;
    border-radius: 6px;
}

/* -------- EXPANDERS -------- */
.streamlit-expanderHeader {
    background-color: #ffffff !important;
    border: 1px solid #000000 !important;
    border-radius: 6px;
}

/* -------- SCROLLBAR -------- */
::-webkit-scrollbar {
    width: 8px;
}
::-webkit-scrollbar-thumb {
    background: #cccccc;
    border-radius: 4px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.title("🤖 TaskMind AI")
st.caption("NLP-powered task scheduler")

# ---------------- USER ----------------
username = st.sidebar.text_input("Enter your name")
if not username:
    st.stop()

# ---------------- STATE ----------------
if "state" not in st.session_state:
    st.session_state.state = init_state()

state = st.session_state.state

if username not in state:
    state[username] = {
        "active": [],
        "archived": [],
        "history": []
    }
    save_state(state)

# ---------------- ADD TASK ----------------
st.subheader("Add Task")
task_input = st.text_input("Task description")

col1, col2 = st.columns(2)
with col1:
    selected_date = st.date_input("Due date", value=None)
with col2:
    selected_time = st.time_input("Due time", value=None)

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
            st.success("Task added successfully")

# ---------------- ACTIVE TASKS ----------------
st.subheader("My Tasks")
tasks = schedule(state[username]["active"])

def format_dt(dt):
    return dt.strftime("%d %b %Y %I:%M %p") if dt else "N/A"

for task in tasks:
    col1, col2 = st.columns([4, 1])
    with col1:
        st.write(f"**{task['raw']}**")
        st.caption(
            f"Priority: {task['priority']} | Due: {format_dt(task['due_datetime'])}"
        )
    with col2:
        if st.button("Done", key=f"done_{task['id']}"):
            state[username]["archived"].append(task)
            state[username]["active"] = [
                t for t in state[username]["active"] if t["id"] != task["id"]
            ]
            save_state(state)
            st.rerun()

# ---------------- NOTIFICATIONS ----------------
for task in state[username]["active"]:
    if should_notify(task):
        st.toast(f"Reminder: {task['raw']}")
        task["notified"] = True
        save_state(state)

# ---------------- ANALYTICS ----------------
st.subheader("Analytics")
total = len(state[username]["active"]) + len(state[username]["archived"])
completed = len(state[username]["archived"])

st.metric("Total Tasks", total)
st.metric("Completed Tasks", completed)

# ---------------- AI SUMMARY ----------------
summary = generate_llm_summary(state[username]["active"])
if summary:
    st.subheader("AI Summary")
    st.info(summary)

# ---------------- FOOTER ----------------
st.markdown("---")
st.markdown(
    """
    <div style="text-align:center; padding:12px;">
        <p style="font-size:13px;">
            Done by <strong>AI Student</strong>
        </p>
    </div>
    """,
    unsafe_allow_html=True
)
