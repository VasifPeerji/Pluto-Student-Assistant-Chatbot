import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase
cred = credentials.Certificate("D:\\AI_ML_Sem1\\Project\\Keyword Matching\\chatbot-caec7-firebase-adminsdk-m7pkx-879d514aa7.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

# Reference to the 'subjects' document
subjects_ref = db.collection("keyword_repository").document("subjects")

# Old and new field names
old_field = "python"
new_field = "Mathematical Foundation"  # Rename to Firestore-friendly name

# Get the existing data
doc = subjects_ref.get()
if doc.exists:
    data = doc.to_dict()

    if old_field in data:
        # Copy old field data to new field
        data[new_field] = data.pop(old_field)

        # Update Firestore document
        subjects_ref.set(data)
        print(f"Renamed field '{old_field}' → '{new_field}' successfully!")
    else:
        print(f"Field '{old_field}' not found in the document.")
else:
    print("Document 'subjects' does not exist.")
