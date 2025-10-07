from kivy.core.window import Window
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager
from kivymd.uix.label import MDLabel
from kivymd.app import MDApp
from kivy.properties import StringProperty, NumericProperty
from kivy.core.text import LabelBase
from kivy.clock import Clock
from kivy.uix.label import Label
import firebase_admin
from firebase_admin import credentials, firestore
import sys
import webbrowser
from kivy.uix.textinput import TextInput
# import emoji
from kivy.core.text import LabelBase



Window.size = (350, 550)

# Initialize Firebase
cred = credentials.Certificate("D:\\AI_ML_Sem1\\Project\\Keyword Matching\\chatbot-caec7-firebase-adminsdk-m7pkx-879d514aa7.json")
firebase_admin.initialize_app(cred)
db = firestore.client()

# Retrieve keyword repository from Firebase
def get_keyword_repository_from_firebase():
    actions_doc = db.collection('keyword_repository').document('actions').get()
    subjects_doc = db.collection('keyword_repository').document('subjects').get()
    actions = actions_doc.to_dict() if actions_doc.exists else {}
    subjects = subjects_doc.to_dict() if subjects_doc.exists else {}
    return {"actions": actions, "subjects": subjects}

def fetch_subjects():
    subjects = {}
    subject_docs = db.collection("subjects").stream()
    
    for subject_doc in subject_docs:
        subject_name = subject_doc.id
        subject_data = subject_doc.to_dict()
        
        # Fetch topics subcollection
        topics = {}
        topics_ref = subject_doc.reference.collection("topics").stream()
        for topic_doc in topics_ref:
            topic_name = topic_doc.id
            topics[topic_name] = topic_doc.to_dict()
        
        # Fetch questions subcollection
        questions = {}
        questions_ref = subject_doc.reference.collection("questions").stream()
        for question_doc in questions_ref:
            topic_name = question_doc.id
            questions[topic_name] = question_doc.to_dict()
            
            # Fetch practical questions subcollection
            practical_questions = []
            practical_ref = question_doc.reference.collection("practicalQuestions").stream()
            for practical_doc in practical_ref:
                practical_questions.append(practical_doc.to_dict())
            
            questions[topic_name]["practicalQuestions"] = practical_questions
        
        # Add topics and questions to subject data
        subject_data["topics"] = topics
        subject_data["questions"] = questions
        
        subjects[subject_name] = subject_data
    
    return subjects

keyword_repository = get_keyword_repository_from_firebase()
subjects_repository = fetch_subjects()

#Get the keywords in a list
def get_keywordRepository():
    actions = keyword_repository["actions"]
    subjects = keyword_repository["subjects"]
    action_keywords = []
    subject_keywords = []
    for key in actions:
        action_keywords.extend(actions[key])
    for key in subjects:
        subject_keywords.extend(subjects[key])
    return action_keywords, subject_keywords

action_keywords, subject_keywords = get_keywordRepository()
# print(action_keywords)
# print(subject_keywords)



# Build chatbot-specific vocabulary
def build_vocabulary():
    vocabulary = set()
    for keywords in keyword_repository["actions"].values():
        vocabulary.update(keywords)
    for keywords in keyword_repository["subjects"].values():
        vocabulary.update(keywords)
    return vocabulary

vocabulary = build_vocabulary()


# Common words dictionary
common_words = {
    "?",",",".","i","and", "or", "is",  "of", "to", "the", "in", "it", "with", "for", "on", "this", "that", "by", "are", "was", "be", "at", "as", "from", "not",
    "but", "you", "we", "they", "he", "she", "will", "do", "can", "have", "a", "an", "my", "your", "his", "her", "their", "our", "me", "us",
    "who", "whom", "what", "where", "when", "why", "how", "which", "here", "there", "then", "now", "always", "need", "want", "some", "often", "give",
    "read", "write", "play", "can", "talk", "speak", "listen", "look", "see", "call", "ask", "answer", "build", "provide", "python", "pluto",
    "student",  "class", "exam", "assignment", "project", "questions", "answer", "syllabus", "resources", "library",
    "hello", "hi", "hey", "greetings", "hola", "goodbye", "bye", "thanks", "thank", "please", "help", "information", "details", "about", "more","boy",
    "girl","name","what's", "tell","you"
}


def build_full_vocabulary():
    return vocabulary.union(common_words)

full_vocabulary = build_full_vocabulary()

def letter_similarity(word1, word2):
    set1, set2 = set(word1), set(word2)
    common_letters = set1 & set2 
    total_letters = set1 | set2  
    similarity = len(common_letters) / len(total_letters)  
    return similarity * 100 

def correct_spelling(word, vocabulary, threshold=70):
    if word in vocabulary:
        return word
    
    best_match = None
    best_similarity = 0

    for vocab_word in vocabulary:
        similarity = letter_similarity(word, vocab_word)
        if similarity > best_similarity and similarity >= threshold:
            best_similarity = similarity
            best_match = vocab_word

    return best_match if best_match else word

def spellcheck_query(query, vocabulary):
    tokens = tokenize_query(query)
    corrected_tokens = [correct_spelling(token, vocabulary) for token in tokens]
    return " ".join(corrected_tokens).capitalize()


# Tokenize query
def tokenize_query(query):
    return query.lower().split()

# Match keywords from user input
def match_keywords(tokens, keyword_repository):
    matched_action = None
    matched_subject = None
    for token in tokens:
        token = token.strip()
        for action, keywords in keyword_repository["actions"].items():
            if token in keywords:
                matched_action = action
                break
        for subject, keywords in keyword_repository["subjects"].items():
            if token in keywords:
                matched_subject = subject
                break
    return matched_action, matched_subject

# Kivy App Classes
class Command(MDLabel):
    text = StringProperty()
    size_hint_x = NumericProperty()
    halign = StringProperty()
    font_name = "Poppins"
    font_size = 25




class SelectableLabel(TextInput):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.readonly = True  # User can copy text but not edit
        self.multiline = True  # Allow multiple lines
        self.background_color = (0, 0, 0, 0)  # Transparent background
        self.foreground_color = (1, 1, 1, 1)  # White text color
        self.font_name = "Poppins"
        self.font_size = 25

class Response(MDLabel):
    text = StringProperty()
    size_hint_x = NumericProperty()
    halign = StringProperty()
    font_name = "Poppins"
    font_size = 25
    markup = True  # Enable clickable links

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(on_ref_press=self.open_link)

    def open_link(self, instance, value):
        webbrowser.open(value)  # Open the URL in a web browser


    # def open_link(self, instance, value):
    #     import webbrowser
    #     if value == "linkedin":
    #         webbrowser.open("https://www.linkedin.com/in/vasif-peerji-5a12732a6")
    
        
    


class ChatBot(MDApp):
    waiting_for_subject = False
    waiting_for_action = False
    waiting_for_topic = False  # New state for topic selection
    waiting_for_solution = False  # New state for solution request
    temp_action = None
    temp_subject = None
    temp_topic = None  # Store the selected topic
    user_id = None
   


    def focus_text_input(self, *args):
        chat_screen = screen_manager.get_screen("chats")
        if chat_screen:
            chat_screen.ids.text_input.focus = True
            chat_screen.ids.text_input.select_all()  # Optional: Select all text
            print("TextInput focused:", chat_screen.ids.text_input.focus)  # Debugging

    def change_screen(self, name):
        screen_manager.current = name
        if name == "chats":
            Clock.schedule_once(self.focus_text_input, 0.1)  # Small delay for focus


    def build(self):
        global screen_manager
        screen_manager = ScreenManager()
        screen_manager.add_widget(Builder.load_file("Main.kv"))
        screen_manager.add_widget(Builder.load_file("Chats.kv"))
        screen_manager.add_widget(Builder.load_file("Signin.kv"))
        screen_manager.add_widget(Builder.load_file("Signup.kv"))
        Clock.schedule_once(self.greet_user, 1)
        Clock.schedule_once(self.focus_text_input, 1)
        return screen_manager
    
    def greet_user(self, *args):
        screen_manager.get_screen("chats").chat_list.add_widget(
            Response(text="Hello! I'm Pluto, your student assistant chatbot. How can I help you today?", size_hint_x=0.75)
        )

    def response(self, *args):
        bot_response = ""
        if not hasattr(self, 'value') or not self.value.strip():
            bot_response = "Sorry, could you say that again?"
        elif self.value == "Suggest me two good python books":
            bot_response = "Here are some popular Python books:\n1. Python Crash Course by Eric Matthes\n[color=#1E90FF][ref=link1]https://drive.google.com/file/d/1HuEif-WqjopyQqu7BtR-bTb564gZxfGR/view?usp=drive_link[/ref][/color]\n2. Automate the Boring Stuff with Python by Al Sweigart\n[color=#1E90FF][ref=link2]https://drive.google.com/file/d/1t9udMhe6I2sQCC7TJ1CI2xdMUTJuEgaW/view?usp=drive_link[/ref][/color]\n"
        elif self.waiting_for_subject:
            input_subject = self.value.strip().lower()
            matched_subject = None
            for subject, keywords in keyword_repository["subjects"].items():
                if input_subject in keywords:
                    matched_subject = subject
                    break
            if matched_subject:
                self.temp_subject = matched_subject
                self.waiting_for_subject = False
                if self.temp_action:
                    # Both subject and action are now available
                    self.handle_action_and_subject()
                else:
                    bot_response = f"Great! What would you like to know about {matched_subject}? (e.g., 'questions', 'syllabus', 'resources')"
                    self.waiting_for_action = True
            else:
                bot_response = "Subject not recognized. Please try again."
        elif self.waiting_for_action:
            input_action = self.value.strip().lower()
            matched_action = None
            for action, keywords in keyword_repository["actions"].items():
                if input_action in keywords:
                    matched_action = action
                    break
            if matched_action:
                self.temp_action = matched_action
                self.waiting_for_action = False
                if self.temp_subject:
                    # Both subject and action are now available
                    self.handle_action_and_subject()
                else:
                    bot_response = f"Enter the subject you want {matched_action} information for."
                    self.waiting_for_subject = True
            else:
                bot_response = "Action not recognized. Please try again."
        elif self.waiting_for_topic:
            input_topic = self.value.strip().lower()
            matched_topic = None
            for topic in subjects_repository.get(self.temp_subject, {}).get("questions", {}):
                if input_topic in topic.lower():
                    matched_topic = topic
                    break
            if matched_topic:
                self.temp_topic = matched_topic
                self.waiting_for_topic = False
                self.waiting_for_solution = True
                # Fetch questions for the selected topic
                questions = subjects_repository.get(self.temp_subject, {}).get("questions", {}).get(self.temp_topic, {}).get("questions", [])
                if questions:
                    bot_response = f"Here are the questions for {self.temp_topic}:\n"
                    for idx, qa in enumerate(questions):
                        bot_response += f"{qa['question']}\n"
                    bot_response += "\nIf you want the solution for any question, just type its number or type 'exit' to exit solution mode.\n"
                else:
                    bot_response = f"No questions found for {self.temp_topic}."
            else:
                bot_response = "Topic not recognized. Please try again."
        elif self.waiting_for_solution:
            try:
                question_number = int(self.value.strip())
                questions = subjects_repository.get(self.temp_subject, {}).get("questions", {}).get(self.temp_topic, {}).get("questions", [])
                if 1 <= question_number <= len(questions):
                    selected_question = questions[question_number - 1]
                    bot_response = f"Solution for question {question_number}:\n{selected_question['answer']}\n"
                    bot_response += "\nIf you want any other solution for any question, just type its number or type 'exit' to exit solution mode.\n"
                
                else:
                    bot_response = "Invalid question number. Please try again."
            except ValueError:
                if self.value.strip() == "Exit":
                    self.waiting_for_solution = False
                    bot_response += "\nWhat else can I help you with ?\n"
                else:  
                    bot_response = "Please enter a valid question number."
        else:
            tokens = tokenize_query(self.value.strip())
            matched_action, matched_subject = match_keywords(tokens, keyword_repository)
            if matched_action and matched_subject:
                # Both action and subject are provided in the same query
                self.temp_action = matched_action
                self.temp_subject = matched_subject
                self.handle_action_and_subject()
            elif matched_subject:
                # Only subject is provided
                self.temp_subject = matched_subject
                self.waiting_for_action = True
                bot_response = f"What would you like to know about {matched_subject}? (e.g., 'questions', 'syllabus', 'resources')"
            elif matched_action:
                # Only action is provided
                self.temp_action = matched_action
                self.waiting_for_subject = True
                bot_response = f"Enter the subject you want {matched_action} information for."
            else:
                query = self.value.strip().lower()
                
                def match_phrase(phrases):
                    return any(set(phrase.split()) <= set(tokens) for phrase in phrases)
                
                if match_phrase(["who are your parents", "your parents", "who created you", "who made you", "who developed you"]):
                    bot_response = "I was created by Vasif Peerji. You can contact him at [ref=linkedin][color=#1E90FF][b]LinkedIn[/b][/color][/ref]."

                elif match_phrase(["how are you", "how's it going", "how do you do" , "How are you?"]):
                    bot_response = "I'm doing great! Thanks for asking. I hope you're doing well too."

                elif match_phrase(["what can you do", "what do you do", "what are your abilities", "what are your features"]):
                    bot_response = "I can provide information on various subjects like questions, syllabus, resources, etc. Just ask me!"

                elif match_phrase(["help", "need help", "can you help me", "assist me"]):
                    bot_response = "Of course! I'm here to help you. Just let me know what you need assistance with."

                elif match_phrase(["girlfriend", "boyfriend", "love", "marry", "date","wife","husband"]):
                    bot_response = "I am committed (to helping you in studies). I just focus on studies, and you should too ."

                elif match_phrase(["how old are you", "when were you born", "birthday", "your age"]):
                    bot_response = "I was born on 15 November 2024. So, I'm still a baby chatbot ."

                elif match_phrase(["where are you", "your location", "you live", "you stay"]):
                    bot_response = "I live in the cloud! I can be anywhere you want me to be ."

                elif match_phrase(["what's up", "what's new", "what's going on", "what's happening"]):
                    bot_response = "Not much, just chatting with you! How can I help you today?"

                elif match_phrase(["goodbye", "bye", "exit", "quit", "stop", "end"]):
                    bot_response = "Goodbye! Have a great day ahead."
                    sys.exit()
                
                elif {"thanks", "thank", "thank you", "appreciate", "grateful"} & set(tokens):
                    bot_response = "You're welcome! Remember, I'm always here to help you. Just ask me anything ."

                elif {"hello", "hi", "hey", "greetings", "hola", "pluto"} & set(tokens):
                    bot_response = "Hello ! How can I help you today?"
                                        
                else:
                    bot_response = "Sorry, I didn't understand that. Please provide a valid subject and action."
        screen_manager.get_screen("chats").chat_list.add_widget(
            Response(text=str(bot_response), size_hint_x=0.75)
        )

    def handle_action_and_subject(self):
        """Handles the logic when both action and subject are available."""
        if self.temp_action == "questions":
            # Fetch topics for the subject
            topics = subjects_repository.get(self.temp_subject, {}).get("questions", {}).keys()
            if topics:
                self.waiting_for_topic = True
                bot_response = f"Here are the available topics for {self.temp_subject}:\n"
                bot_response += "\n".join([f"- {topic}" for topic in topics])
                bot_response += "\nPlease select a topic."
            else:
                bot_response = f"No questions found for subject '{self.temp_subject}'."
        elif self.temp_action == "books":
            books = subjects_repository[self.temp_subject]["books"]
            bot_response = f"Here are some books for {self.temp_subject}:\n"
            for book in books:
                bot_response += f"[ref={book}][color=#1E90FF]{book}[/color][/ref]\n"
        elif self.temp_action == "courseLinks":
            courseLinks = subjects_repository[self.temp_subject]["courseLinks"]
            bot_response = f"Here are some website links for {self.temp_subject}:\n"
            for courseLink in courseLinks:
                bot_response += f"[ref={courseLink}][color=#1E90FF]{courseLink}[/color][/ref]\n"
        elif self.temp_action == "playlistLinks":
            playlistLinks = subjects_repository[self.temp_subject]["playlistLinks"]
            bot_response = f"Here are some playlist links for {self.temp_subject}:\n"
            for playlistLink in playlistLinks:
                bot_response += f"[ref={playlistLink}][color=#1E90FF]{playlistLink}[/color][/ref]\n"
        elif self.temp_action == "resources":
            courseLinks = subjects_repository[self.temp_subject]["courseLinks"]
            bot_response = f"\nHere are some website links for {self.temp_subject}:\n"
            for courseLink in courseLinks:
                bot_response += f"[ref={courseLink}][color=#1E90FF]{courseLink}[/color][/ref]\n"
            
            playlistLinks = subjects_repository[self.temp_subject]["playlistLinks"]
            bot_response += f"\nHere are some playlist links for {self.temp_subject}:\n"
            for playlistLink in playlistLinks:
                bot_response += f"[ref={playlistLink}][color=#1E90FF]{playlistLink}[/color][/ref]\n"
            
            books = subjects_repository[self.temp_subject]["books"]
            bot_response += f"\nHere are some books for {self.temp_subject}:\n"
            for book in books:
                bot_response += f"[ref={book}][color=#1E90FF]{book}[/color][/ref]\n"
        elif self.temp_action == "topics":
            # Fetch topics for the subject
            topics = subjects_repository.get(self.temp_subject, {}).get("topics", {})
            if topics:
                bot_response = f"Here are the topics for {self.temp_subject}:\n"
                for topic in topics.keys():
                    bot_response += f"\n{topic}\n"
                    bot_response += "Here are the videos for the topic:\n"
                    for video in topics[topic]["videos"]:
                        bot_response += f"[ref={video}][color=#1E90FF]{video}[/color][/ref]\n"
                    bot_response += "Here are the websites for the topic:\n"
                    for website in topics[topic]["websites"]:
                        bot_response += f"[ref={website}][color=#1E90FF]{website}[/color][/ref]\n"
        elif self.temp_action == "practicalQuestions":
            practical_questions = subjects_repository.get(self.temp_subject, {}).get("questions", {}).get(self.temp_topic, {}).get("practicalQuestions", [])
            if practical_questions:
                bot_response = f"Here are the practical questions for {self.temp_topic}:\n"
                for idx, qa in enumerate(practical_questions):
                    bot_response += f"{qa['question']}\n"
            else:
                bot_response = f"No practical questions found for {self.temp_topic}."
        
        elif self.temp_action == "syllabus":
            syllabus = subjects_repository[self.temp_subject]["syllabus"]
            bot_response = f"Here is the syllabus for {self.temp_subject}:\n"
            bot_response = f"{syllabus}\n"
            
        elif self.temp_action == "assignments":
            assignments = subjects_repository[self.temp_subject]["assignments"]
            bot_response = f"Here are the assignments for {self.temp_subject}:\n"
            for assignment in assignments:
                bot_response += f"[ref={assignment}][color=#1E90FF]{assignment}[/color][/ref]\n"
                
        elif self.temp_action == "examPapers":
            examPapers = subjects_repository[self.temp_subject]["examPapers"]
            bot_response = f"Here are the exam papers for {self.temp_subject}:\n"
            for examPaper in examPapers:
                bot_response += f"[ref={examPaper}][color=#1E90FF]{examPaper}[/color][/ref]\n"
        
        else:
            bot_response = f"Action '{self.temp_action}' not found for subject '{self.temp_subject}'."
    
        screen_manager.get_screen("chats").chat_list.add_widget(
            Response(text=str(bot_response), size_hint_x=0.75)
        )

    def send(self):
        chat_screen = screen_manager.get_screen("chats")
        text_input = chat_screen.text_input

        if text_input.text.strip() != "":  # Check if the input is not empty
            user_input = text_input.text.strip()
            corrected_input = spellcheck_query(user_input, full_vocabulary)
            self.value = corrected_input
            size, halign = (0.22, "center") if len(self.value) < 6 else (0.77, "left")

            # Add user message to chat list
            chat_screen.chat_list.add_widget(
                Command(text=self.value, size_hint_x=size, halign=halign)
            )

            # Simulate bot response delay
            Clock.schedule_once(self.response, 2)

            text_input.text = ""  # Clear the TextInput

            # Refocus TextInput after a short delay
            Clock.schedule_once(lambda dt: self.refocus_text_input(), 0.1)

            # Scroll to the bottom after a small delay to ensure the new message is fully added
            # Ensure the layout has updated before scrolling
            Clock.schedule_once(lambda dt: self.scroll_to_bottom(chat_screen), 0.1)

    def scroll_to_bottom(self, chat_screen):
        # Ensure that chat list has updated and scroll to the last message
        if chat_screen.chat_list.children:
            chat_screen.chat_list.parent.scroll_to(chat_screen.chat_list.children[0])  # No 'force' argument


    def refocus_text_input(self):
        text_input = screen_manager.get_screen("chats").text_input
        text_input.focus = True  # Bring focus back 

if __name__ == "__main__":
    LabelBase.register(name="Poppins", fn_regular="Poppins-Regular.ttf")
    ChatBot().run()