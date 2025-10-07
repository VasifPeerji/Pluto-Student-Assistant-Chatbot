import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase app
cred = credentials.Certificate("D:\\AI_ML_Sem1\\Project\\Keyword Matching\\chatbot-caec7-firebase-adminsdk-m7pkx-879d514aa7.json")
firebase_admin.initialize_app(cred)

# Get Firestore client
db = firestore.client()

def get_document_ids(collection_ref):
    if isinstance(collection_ref, firestore.CollectionReference):
        docs = collection_ref.stream()  # Get all documents in the collection
    else:
        docs = collection_ref.collections()  # Get all sub-collections
    doc_ids = [doc.id for doc in docs]  # Extract document IDs
    return doc_ids

def get_subject_ids():
    subjects_ref = db.collection('subjects')
    return get_document_ids(subjects_ref)

def get_topic_ids(subject_id):
    subject_ref = db.collection('subjects').document(subject_id)
    topics_ref = subject_ref.collection('topics')
    print(get_document_ids(topics_ref))
    questions_ref = subject_ref.collection('topics').document(topic_id).collection('questions')
    return get_document_ids(questions_ref)
    
def get_question_ids(subject_id, topic_id):
    subject_ref = db.collection('subjects').document(subject_id)
    questions_ref = subject_ref.collection('questions').document(topic_id)
    return get_document_ids(questions_ref)

def get_practical_question_ids(subject_id, topic_id):
    subject_ref = db.collection('subjects').document(subject_id)
    questions_ref = subject_ref.collection('questions').document(topic_id).collection('practicalQuestions')
    return get_document_ids(questions_ref)

# Get all subject IDs
subject_ids = get_subject_ids()
print("Subject IDs:", subject_ids)

# Get all topic IDs for a subject
subject_id = "C++"
topic_ids = get_topic_ids(subject_id)
print(f"Topic IDs for subject '{subject_id}':", topic_ids)

# Get all question IDs for a topic
topic_id = topic_ids[0]
question_ids = get_question_ids(subject_id, topic_id)

# Get all practical question IDs for a topic
practical_question_ids = get_practical_question_ids(subject_id, topic_id)
print(f"Question IDs for topic '{topic_id}':", question_ids)

print(f"Practical Question IDs for topic '{topic_id}':", practical_question_ids)

