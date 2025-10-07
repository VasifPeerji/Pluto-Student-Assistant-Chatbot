import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase
cred = credentials.Certificate("D:\\AI_ML_Sem1\\Project\\Keyword Matching\\chatbot-caec7-firebase-adminsdk-m7pkx-879d514aa7.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# Function to create/update user data
def store_user_data(user_data):
    user_ref = db.collection("users").document(user_data["localId"])
    user_ref.set({
        "name": user_data.get("displayName", "Unknown"),
        "email": user_data.get("email", ""),
        "photo": user_data.get("photoUrl", ""),
        "progress": {},
        "chat_history": []
    }, merge=True)

# Function to store chat history
def store_chat_history(user_id, user_input, bot_response):
    user_ref = db.collection("users").document(user_id)
    user_ref.collection("chat_history").add({
        "query": user_input,
        "response": bot_response,
        "timestamp": firestore.SERVER_TIMESTAMP
    })

# Function to track user progress
def update_progress(user_id, subject, total_questions):
    user_ref = db.collection("users").document(user_id)
    user_data = user_ref.get().to_dict() or {}

    if "progress" not in user_data:
        user_data["progress"] = {}

    if subject not in user_data["progress"]:
        user_data["progress"][subject] = {"questions_practiced": 0, "marks": 0}

    user_data["progress"][subject]["questions_practiced"] += total_questions
    user_ref.set(user_data, merge=True)

# Function to track personalized questions
def get_next_question_index(user_id, subject):
    user_ref = db.collection("users").document(user_id)
    user_data = user_ref.get().to_dict() or {}

    if "progress" not in user_data or subject not in user_data["progress"]:
        return 1  # Start from question 1

    return user_data["progress"][subject]["questions_practiced"] + 1

# Function to get subject recommendations
def get_subject_suggestions(user_id):
    user_ref = db.collection("users").document(user_id)
    user_data = user_ref.get().to_dict() or {}

    if "progress" not in user_data:
        return "Start practicing subjects to see suggestions!"

    subjects = user_data["progress"]
    lowest_subject = min(subjects, key=lambda s: subjects[s]["marks"], default=None)

    if lowest_subject:
        return f"You should focus more on {lowest_subject}, as you have the lowest marks there."
    
    return "You're doing great! Keep practicing."
