import streamlit as st
import pandas as pd
import pickle, uuid, datetime
from pathlib import Path
import os

# =========================
# CONFIGURATION
# =========================
BASE = Path(__file__).parent
BASE_DIR = os.path.dirname(os.path.dirname(__file__))
MODEL_PATH = BASE / "models/model.pkl"
HOTELS_CSV = "data/hotels.csv"
BOOKINGS_CSV = "data/bookings.csv"
LOGS_CSV = BASE / "logs/chat_logs.csv"

# =========================
# LOAD MODEL & DATA
# =========================
@st.cache_resource(show_spinner=False)
def load_model():
    """Load the trained ML model"""
    if MODEL_PATH.exists():
        with open(MODEL_PATH, "rb") as f:
            return pickle.load(f)
    return None

@st.cache_data(show_spinner=False)
def load_hotels():
    """Load hotels dataset"""
    return pd.read_csv(HOTELS_CSV)

def save_booking(record):
    """Save booking to CSV"""
    df = pd.read_csv(BOOKINGS_CSV) if os.path.exists(BOOKINGS_CSV) else pd.DataFrame(columns=record.keys())
    df = pd.concat([df, pd.DataFrame([record])], ignore_index=True)
    df.to_csv(BOOKINGS_CSV, index=False)

# =========================
# STREAMLIT CONFIG
# =========================
st.set_page_config(layout="wide", page_title="🏨 Hotel Booking Assistant Chatbot")
st.title("🏨 Hotel Booking Assistant (English)")

# Load model & data
model = load_model()
hotels_df = load_hotels()

# =========================
# SESSION STATE INIT
# =========================
if "chat" not in st.session_state:
    st.session_state.chat = [{"sender": "bot", "text": "Hi 👋 — Welcome! Are you looking to book a hotel today? (Yes/No)"}]
    st.session_state.context = {"state": None, "district": None, "selected_hotel": None, "preferences": {}, "pending_confirmation": False}
if "user_input" not in st.session_state:
    st.session_state.user_input = ""

# =========================
# SEND MESSAGE FUNCTION
# =========================
def send_message():
    user_input = st.session_state.user_input.strip()
    if not user_input:
        return

    # Append user message
    st.session_state.chat.append({"sender": "user", "text": user_input})
    text = user_input.lower()

    # 1️⃣ GREETING
    if text in ["hi", "hello", "hey"]:
        st.session_state.chat.append({"sender": "bot", "text": "Hi 👋 — Welcome! Are you looking to book a hotel today? (Yes/No)"})

    # 2️⃣ YES RESPONSE
    elif text in ["yes", "y"]:
        states = sorted(hotels_df['state'].unique())
        st.session_state.chat.append({"sender": "bot", "text": "Great! Which state are you interested in? 🗺️\nAvailable states: " + ", ".join(states)})

    # 3️⃣ NO RESPONSE
    elif text in ["no", "n"]:
        st.session_state.chat.append({"sender": "bot", "text": "No problem 😊 If you change your mind, just say 'hi'."})

    # 4️⃣ STATE SELECTION OR CITY INPUT
    elif text in [s.lower() for s in hotels_df['state'].unique()]:
        st.session_state.context['state'] = user_input.title()
        districts = hotels_df[hotels_df['state'].str.lower() == text]['district'].unique().tolist()
        st.session_state.chat.append({"sender": "bot", "text": f"Found **{user_input.title()}** ✅. Which district? Available: {', '.join(districts)}"})

    # 5️⃣ DISTRICT SELECTION
    elif text in [d.lower() for d in hotels_df['district'].unique()]:
        st.session_state.context['district'] = user_input.title()
        subset = hotels_df[hotels_df['district'].str.lower() == text]
        if len(subset) == 0:
            st.session_state.chat.append({"sender": "bot", "text": "No hotels found in this district 😔"})
        else:
            hotels_list = subset.apply(lambda r: f"🏨 **{r['hotel_name']}** → Rooms: {r['rooms_available']} | Facilities: {r['facilities']} | Price: ₹{r['price_per_night']}/night", axis=1).tolist()
            st.session_state.chat.append({"sender": "bot", "text": "Available hotels:\n" + "\n".join(hotels_list) + "\n\nType the **hotel name** to choose one."})

    # 6️⃣ HOTEL SELECTION
    elif text in [h.lower() for h in hotels_df['hotel_name'].unique()]:
        st.session_state.context['selected_hotel'] = user_input.title()
        st.session_state.chat.append({"sender": "bot", "text": f"You selected **{user_input.title()}** ✅. Please enter your **preferences** (e.g., AC room, Deluxe, Non-smoking, etc.)"})

    # 7️⃣ ROOM PREFERENCES
    elif st.session_state.context.get('selected_hotel') and not st.session_state.context['preferences']:
        st.session_state.context['preferences']['text'] = user_input
        st.session_state.chat.append({"sender": "bot", "text": "Preferences saved ✅. Please provide your **name** and **phone number**."})

    # 8️⃣ USER DETAILS
    elif st.session_state.context.get('preferences') and not st.session_state.context.get('customer_name'):
        words = user_input.split()
        phone = next((w for w in words if w.isdigit() and len(w) >= 7), None)
        name = " ".join([w for w in words if not (w.isdigit() and len(w) >= 7)])
        st.session_state.context['customer_name'] = name.strip() if name else None
        st.session_state.context['phone'] = phone
        st.session_state.chat.append({"sender": "bot", "text": "Thanks! Please type **confirm** to finalize your booking."})

    # 9️⃣ CONFIRM BOOKING
    elif "confirm" in text:
        if st.session_state.context.get('selected_hotel') and st.session_state.context.get('customer_name'):
            rec = {
                "booking_id": str(uuid.uuid4()),
                "customer_name": st.session_state.context['customer_name'],
                "phone": st.session_state.context['phone'],
                "state": st.session_state.context.get('state'),
                "district": st.session_state.context.get('district'),
                "hotel_name": st.session_state.context.get('selected_hotel'),
                "room_type": st.session_state.context['preferences']['text'],
                "nights": 1,
                "price_total": 0,
                "timestamp": datetime.datetime.now().isoformat()
            }
            save_booking(rec)
            st.session_state.chat.append({"sender": "bot", "text": f"🎉 Booking confirmed! Your booking ID is **{rec['booking_id']}** ✅"})
        else:
            st.session_state.chat.append({"sender": "bot", "text": "Please select a hotel and provide your details first."})

    # 🔟 FALLBACK
    else:
        st.session_state.chat.append({"sender": "bot", "text": "Sorry 😕 I didn't understand. Try saying **Yes** or provide a **state/district/hotel name**."})

    # Clear input automatically
    st.session_state.user_input = ""

# =========================
# CHAT DISPLAY
# =========================
for m in st.session_state.chat:
    if m["sender"] == "bot":
        st.markdown(f"**🤖 Bot:** {m['text']}")
    else:
        st.markdown(f"**🧑 You:** {m['text']}")

# =========================
# USER INPUT BOX + BUTTON
# =========================
col1, col2 = st.columns([4, 1])
with col1:
    st.text_input("Type your message here", key="user_input", on_change=send_message)
with col2:
    st.button("Send", on_click=send_message)

# =========================
# SIDEBAR CONTROLS
# =========================
with st.sidebar:
    st.header("📌 Controls & Data")
    if st.button("Show Bookings"):
        st.write(pd.read_csv(BOOKINGS_CSV) if os.path.exists(BOOKINGS_CSV) else "No bookings yet.")
    st.markdown("---")
    st.write("🏨 Hotels Data:")
    st.write(hotels_df)
