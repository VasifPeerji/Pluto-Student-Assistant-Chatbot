# import firebase_admin
# from firebase_admin import credentials, firestore

# # Initialize Firebase Admin SDK
# cred = credentials.Certificate("D:\AI_ML_Sem1\Project\Keyword Matching\chatbot-caec7-firebase-adminsdk-m7pkx-879d514aa7.json")
# firebase_admin.initialize_app(cred)
# db = firestore.client()

# # Subjects repository to upload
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
#         "resources": ["Books", "Online Courses", "Tutorials"],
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

# # Upload the repository to Firestore
# def upload_subjects_to_firestore():
#     for subject, data in subjects_repository.items():
#         # Add each subject as a document in the "subjects" collection
#         db.collection("subjects_repository").document(subject).set(data)
#         print(f"Uploaded subject: {subject}")

# if __name__ == "__main__":
#     upload_subjects_to_firestore()



import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase app
cred = credentials.Certificate("\chatbot-caec7-firebase-adminsdk-m7pkx-879d514aa7.json")
firebase_admin.initialize_app(cred)

# Get Firestore client
db = firestore.client()

def add_subject(subject_name, course_links, playlist_links, books, assignments, syllabus, exam_papers, topics_data):
    # Create a document for the subject
    subject_ref = db.collection('subjects').document(subject_name)
    
    # Add topic and video links, and additional resources like books, assignments, syllabus, and exam papers
    subject_ref.set({
        'courseLinks': course_links,
        'playlistLinks': playlist_links,
        'books': books,
        'assignments': assignments,
        'syllabus': syllabus,
        'examPapers': exam_papers
    })
    
    # Add topics and their associated data
    for topic_name, topic_data in topics_data.items():
        add_topic(subject_ref, topic_name, topic_data['websites'], topic_data['videos'])
        
    # Add practice questions for the subject
    add_questions(subject_ref, topics_data)

def add_topic(subject_ref, topic_name, websites, videos):
    # Add topic data under the 'topics' subcollection
    topic_ref = subject_ref.collection('topics').document(topic_name)
    topic_ref.set({
        'websites': websites,
        'videos': videos
    })

def add_questions(subject_ref, topics_data):
    # Add questions for each topic
    for topic_name, topic_data in topics_data.items():
        questions_ref = subject_ref.collection('questions').document(topic_name)
        questions_ref.set({
            'questions': topic_data['questions']
        })
        
        # Add practical questions for the topic
        practical_ref = questions_ref.collection('practicalQuestions')
        for idx, practical in enumerate(topic_data['practicalQuestions']):
            practical_ref.document(f'Practical {idx + 1}').set({
                'question': practical['question'],
                'code': practical['code']
            })


subject_name = "Artifical Intelligence"
course_links = [
    "",
    ""
]
playlist_links = [
    "",
    ""
]

# Adding Books, Assignments, Syllabus, and Exam Papers
books = [
    "",
    ""
]
assignments = [
    "",
    ""
]
syllabus = "1. Introduction to Set Theory Basic Concepts, notations, inclusion and equality, power set, operations of union, intersection and complement, Venn diagrams, set identities, ordered pairs and n-tuples, Cartesian product \n2. Introduction to Coordinate Geometry Definition of coordinates and axes, coordinate plane, plotting of points, scatter diagram, general form of a straight line, slope and intercept, distance formula, section formula, mid-point formula angle between two lines, triangle in Cartesian plane, distance of a point from the line, equation of a normal to the line, Equation of plane, hyper plane, equation of normal to plane, to classify point to side of plane 3. Fundamentals of Single Variable Calculus Functions of single variable, definition and their graphs, special functions like polynomials, trigonometric , exponential , hyperbolic , limit, continuity, definition of derivative and its graphical meaning , rules of differentiation, chain rule, higher order derivatives, definition of integration and its geometric interpretation ,indefinite and definite integral and their evaluation, Optimization of functions : Local Maxima and minima of functions, saddle point, , necessary and sufficient conditions, global maxima, convex functions, Taylor Series"
exam_papers = [
    "",
    ""
]

topics_data = {
    #Topic1 Name
    "": {
        "websites": [
            "",
            ""
        ],
        "videos": [
            "",
            ""
        ],
        "questions": [
            {"question": "", "answer": ""},
            {"question": "", "answer": ""},
            {"question": "", "answer": ""},
            {"question": "", "answer": ""}
            
        ],
        "practicalQuestions": [
            {"question": "", "code": ""},
            {"question": "", "code": ""}
        ]
    },
    #Topic2 Name
    "Python Variables and Data Types": {
        "websites": [
            "",
            "",
            "",
            ""
        ],
        "videos": [
            "",
            ""
        ],
        "questions": [
            {"question": "", "answer": ""},
            {"question": "", "answer": ""}
        ],
        "practicalQuestions": [
            {"question": "", "code": ""},
            {"question": "", "code": ""}
        ]
    },
    #Topic3 Name
    "Python Operators and Expressions": {
        "websites": [
            "",
            ""
        ],
        "videos": [
            "",
            ""
        ],
        "questions": [
            {"question": "", "answer": ""},
            {"question": "", "answer": ""}
        ],
        "practicalQuestions": [
            {"question": "", "code": ""},
            {"question": "", "code": ""}
        ]
    },
}

# Add subject with all topics, books, assignments, syllabus, and exam papers
try:
    add_subject(subject_name, course_links, playlist_links, books, assignments, syllabus, exam_papers, topics_data)
    print(f"Subject '{subject_name}' added successfully!")
except Exception as e:
    print(f"An error occurred: {e}")
    
