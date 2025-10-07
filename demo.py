from textblob import TextBlob
import nltk
nltk.download('punkt_tab')
import firebase_admin
from firebase_admin import credentials,firestore

cred = credentials.Certificate("D:\AI_ML_Sem1\Project\Keyword Matching\chatbot-caec7-firebase-adminsdk-m7pkx-879d514aa7.json")
firebase_admin.initialize_app(cred)

# Initialize Firestore (Firebase Database)
db = firestore.client()

# def upload_keyword_repository_to_firebase():
#     # Define actions and subjects
#     keyword_repository = {
#         "actions": {
#             "questions": ["question", "quiz", "inquire", "ask", "practice", "problems", "challenge", "exercise"],
#             "syllabus": ["syllabus", "curriculum", "outline", "schedule"],
#             "resources": ["resource", "material", "book", "video", "tutorial", "link", "website", "source", "reference", "notes"],
#             "assignments": ["assignment", "homework", "project", "task", "work"],
#             "exams": ["exam", "internal", "sessional", "external", "evaluation", "assessment", "paper"],
#             "timetable": ["timetable", "schedule", "routine", "calendar", "agenda", "itinerary", "plan", "program"],
#             "attendance": ["attendance", "presence", "participation", "absence", "leave", "missing"]
#         },
#         "subjects": {
#             "artificial_intelligence": ["ai", "artificial intelligence", "a.i.", "ai-ml"],
#             "mathematical_foundation": ["mathematical foundation", "math", "maths", "mathematics", "mf", "maths foundation"],
#             "linear_algebra": ["linear algebra", "la", "algebra", "conm", "lanm", "linear"],
#             "python": ["python", "py", "problem solving with python"],
#             "c++": ["c++", "cpp", "object oriented programming", "oops", "c plus plus"]
#         }
#     }
    
#     # Upload actions and subjects to Firebase
#     db.collection('keyword_repository').document('actions').set(keyword_repository["actions"])
#     db.collection('keyword_repository').document('subjects').set(keyword_repository["subjects"])

# # Call the function to upload the keyword repository
# upload_keyword_repository_to_firebase()



# subjects_repository = {
#     "artificial_intelligence": {
#         "questions": ["What is A*?", "How does AI handle uncertainty?", "What is Heuristic Search?"],
#         "syllabus": ["Search Algorithms", "Game Theory", "Uncertainty"],
#         "resources": ["Books", "Online Courses", "Tutorials"],
#         "assignments": ["Projects", "Homework", "Exercises"],
#         "exams": ["Sessional 1", "Sessional 2", "Externals"]

#     },
#     "mathematical_foundation": {
#         "questions": ["What is Probability?", "What is Calculus?"],
#         "syllabus": ["Set Theory", "Co-ordinate Geometry", "Calculus", "Vector Spaces"],
#         "resources": ["Books", "Online Courses", "Tutorials"],
#         "assignments": ["Projects", "Homework", "Exercises"],
#         "exams": ["Sessional 1", "Sessional 2", "Externals"]
#     },
#     "linear_algebra": {
#         "questions": ["What are Eigenvalues?", "How do you multiply matrices?"],
#         "syllabus": ["Vectors", "Matrices", "Eigenvalues", "SVD"],
#         "resources": ["Books", "Online Courses", "Tutorials"],
#         "assignments": ["Projects", "Homework", "Exercises"],
#         "exams": ["Sessional 1", "Sessional 2", "Externals"]
#     },
#     "python": {
#         "questions": ["What is Python OOP?", "What is Python scripting?"],
#         "syllabus": ["Python Basics", "Data Structures", "Algorithms", "OOP", "Functional Programming"],
#         # "resources": ["Books", "Online Courses", "Tutorials"],
#         "assignments": ["Projects", "Homework", "Exercises"],
#         "exams": ["Sessional 1", "Sessional 2", "Externals"]
#     },
#     "c++": {
#         "questions": ["How does memory management work in C++?", "What are C++ pointers?"],
#         "syllabus": ["Basics", "Pointers", "Memory Management", "OOP"],
#         "resources": ["Books", "Online Courses", "Tutorials"],
#         "assignments": ["Projects", "Homework", "Exercises"],
#         "exams": ["Sessional 1", "Sessional 2", "Externals"]
#     }
# }

# keyword_repository = {
#     "actions": {
#         "questions": ["question", "quiz", "inquire", "ask", "practice", "problems", "challenge", "exercise"],
#         "syllabus": ["syllabus", "curriculum", "outline", "schedule"],
#         "resources": ["resource", "material", "book", "video", "tutorial", "link", "website", "source", "reference", "notes","knowledge"],
#         "assignments": ["assignment", "homework", "project", "task", "work"],
#         "exams": ["exam", "internal", "sessional", "external", "evaluation", "assessment","paper"],
#         "timetable": ["timetable", "schedule", "routine", "calendar", "agenda", "itinerary", "plan", "program"],
#         "attendance": ["attendance", "presence", "participation", "absence", "leave", "missing"],
#     },
#     "subjects": {
#         "artificial_intelligence": ["ai", "artificial intelligence","a.i.", "ai-ml"],
#         "mathematical_foundation": ["mathematical foundation", "math", "maths", "mathematics", "mf", "maths foundation"],
#         "linear_algebra": ["linear algebra", "la", "algebra", "conm", "lanm", "linear"],
#         "python": ["python", "py", "problem solving with python"],
#         "c++": ["c++", "cpp", "object oriented programming", "object oriented programming with c++", "oops", "c plus plus"]
#     }
# }

# Function to retrieve keyword repository from Firebase
def get_keyword_repository_from_firebase():
    # Retrieve actions and subjects
    actions_doc = db.collection('keyword_repository').document('actions').get()
    subjects_doc = db.collection('keyword_repository').document('subjects').get()
    
    # Convert the Firestore documents to dictionaries
    actions = actions_doc.to_dict() if actions_doc.exists else {}
    subjects = subjects_doc.to_dict() if subjects_doc.exists else {}
    
    return {"actions": actions, "subjects": subjects}

def fetch_subjects():
    subjects = {}
    docs = db.collection("subjects_repository").stream()
    for doc in docs:
        subjects[doc.id] = doc.to_dict()
    return subjects


subjects_repository = fetch_subjects()
keyword_repository = get_keyword_repository_from_firebase()



#Function to send files,notes,papers,links etc to the user 
def send_content(material):
    resources = {
        "video": "https://www.youtube.com/watch?v=J5bXOOmk7yM",
        "book": "https://www.amazon.com/Artificial-Intelligence-Modern-Approach-3rd/dp/0136042597",
        "paper": "https://arxiv.org/abs/2005.14165",
        "assignment": "https://www.kaggle.com/c/titanic"
        #For material key input the name of material user wants like video,book,paper,assignment etc

    }
    return f"Here is a {material} link for you: {resources.get(material, 'Resource not available.')}"


def tokenize_query(query):
    return query.strip().lower().split()

def match_keywords(tokens, keyword_repository):
    matched_action = None
    matched_subject = None
    for token in tokens:
        token = token.strip()
        print("The token is :",token)
        blob = TextBlob(token)
        print("The blob is :",blob)
        print("The plural of blob is :",blob.words.pluralize())
        print("The singular of blob is :",blob.words.singularize())
        for action, keywords in keyword_repository["actions"].items():
            if token in keywords or blob.words.pluralize()[0] in keywords or blob.words.singularize()[0] in keywords:
                print("The action is : ",action)
            # if token in keywords :
                matched_action = action
                break
        for subject, keywords in keyword_repository["subjects"].items():
            if token in keywords:
                matched_subject = subject
                break
    return matched_action, matched_subject

def handle_action(matched_action, matched_subject, subjects_repository):
    # Prompt the user for a subject if it's not identified
    if not matched_subject and not matched_action:
        return "Sorry, I didn't understand that. Please provide a valid subject and action."
    elif not matched_subject:
        input_subject = input(f"Enter the subject you want {matched_action} information for: ").strip().lower()
        # Loop through subjects in keyword repository to find a match
        for subject, keywords in keyword_repository["subjects"].items():
            if input_subject in keywords:  # Check if user input matches any of the keywords
                matched_subject = subject
                break  # Exit loop once a match is found
        if not matched_subject:  # If no subject matched, return an error message
            return "Subject not recognized. Please enter a valid subject."

    # Prompt the user for an action if it's not identified
    elif not matched_action:
        input_action = input(f"What would you like to know about {matched_subject}? (e.g., 'questions', 'syllabus', 'resources'): ").strip().lower()
        # Loop through actions in keyword repository to find a match
        for action, keywords in keyword_repository["actions"].items():
            if input_action in keywords:  # Check if user input matches any of the keywords
                matched_action = input_action
                break  # Exit loop once a match is found
        if not matched_action:  # If no action matched, return an error message
            return "Information not found. Please enter a valid action."

    # If both matched_action and matched_subject are found, return corresponding information
    if matched_action in subjects_repository[matched_subject]:
        return subjects_repository[matched_subject][matched_action]
    else:
        return f"Action '{matched_action}' not found for subject '{matched_subject}'."


def get_chatbot_response(user_message):
    tokens = tokenize_query(user_message)
    matched_action, matched_subject = match_keywords(tokens, keyword_repository)
    return handle_action(matched_action, matched_subject, subjects_repository)


def console_chatbot():
    print("Welcome to the AI-ML Chatbot! Ask me anything about AI-ML subjects.")
    
    while True:
        user_message = input("You: ").strip().lower()
        
        if user_message in ['exit', 'quit', 'bye', 'goodbye', 'stop', 'end']:
            print("Goodbye!")
            break
        
        bot_response = get_chatbot_response(user_message)
        print(f"Bot: {bot_response}")

console_chatbot()


