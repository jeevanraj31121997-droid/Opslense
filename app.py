import streamlit as st
import joblib
from pathlib import Path

st.set_page_config(page_title="OpsLense Ticket Classifier by Linkzie")
MODEL_PATH = (Path(__file__).resolve().parent/"artifacts"/"opslens_ticket_classifier.joblib")

TEAMS = {
    "application":"Application Support",
    "network":"Network Support",
    "database":"Database Support",
    "access":"Access Support"
}

EXAMPLES = {
    "VPN Drops": "My VPN connection drops every time i join a video call.",
    "Sign-in Blocked": "My Password reset link expired and I cannot signin.",
    "Portal Freezes":"The web app freezes when i click on submit form",
    "Query Blocked":"The Database Query is waiting for a locked table."
}

@st.cache_resource
def load_model(path,modified_ns):
  artifact = joblib.load(path)
  return artifact["pipeline"] if isinstance(artifact,dict) else artifact

def clear_prediction():
  st.session_state.pop("category",None)

def use_example(text):
  st.session_state["ticket"] = text
  clear_prediction()

st.html("""
<style>
  .stApp {background: #FAF8F2; }
  .ops-kicker {color: #176350; font-weight: 700; letter-spacing: .08em; }
  .ops-heading h1 {color: #132E28; font-size: clamp(2rem, 5vw, 4rem); }
  .ops-heading p {color: #415D55}
  .st-key-result {
     background: #E8F2E8;
     border: 1px solid #C8DBCE; 
     border-radius: 1rem;
     padding: 1.25rem;

  }
</style>

<div class="ops-heading">
  <div class="ops-kicker">OPSLENS / IT SUPPORT</div>
  <h1>Which Team should handle this ticket ?</h1>
  <p>Describe the Issue to get a suggested support category</p>
</div>
""")

if not MODEL_PATH.is_file():
  st.error(f"Model not found at {MODEL_PATH}")
  st.stop()

entry,result = st.columns([3,2],gap = "large")

with entry:
  st.subheader("Enter a Ticket Description")
  st.caption("Choose an example or enter your own ticket")

  for column,(label,text) in zip(st.columns(4),EXAMPLES.items()):
    column.button(label,on_click = use_example,args = (text,))

  description = st.text_area(
      "Ticket Description",
      key = "ticket",
      height = 150,
      max_chars = 2000,
      placeholder = "Describe the Problem and the system affected",
      on_change = clear_prediction
  )

if st.button("Suggest Category",type = 'primary'):
  clear_prediction()
  if not description.strip():
    st.warning("Enter a ticket description first.")
  else:
    model = load_model(str(MODEL_PATH),MODEL_PATH.stat().st_mtime_ns)
    prediction = model.predict([description.strip()])[0]
    st.session_state["category"] = str(prediction).lower()

with result:
  with st.container(key="result"):
    st.subheader("Suggested Category")
    category = st.session_state.get("category")
    if category:
      st.success(category.title())
      st.write(f"Suggested Team: {TEAMS[category]}")
      st.caption("Review the suggestion before assigning the ticket.")
    else:
        st.write("Your suggested category will appear here.")

st.caption("Linkzie Technologies . OpsLens Workshop")
