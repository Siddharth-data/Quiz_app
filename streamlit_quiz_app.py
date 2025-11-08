import streamlit as st
import random
import hashlib
import json
from datetime import datetime
import os

# Page configuration
st.set_page_config(
    page_title="Student Quiz Application",
    page_icon="🎓",
    layout="centered"
)

# Likert scale options (same for all questions)
LIKERT_OPTIONS = ['Strongly Agree', 'Agree', 'Disagree', 'Strongly Disagree']

# Quiz questions (you can add/modify questions here)
# Note: These don't have "correct" answers since it's a Likert scale survey
QUIZ_QUESTIONS = [
    "I find the course material engaging and interesting.",
    "The instructor explains concepts clearly.",
    "I feel confident about my understanding of the subject.",
    "The assignments help me learn the material effectively.",
    "I would recommend this course to other students.",
    "The course pace is appropriate for my learning style.",
    "I have access to adequate resources to succeed in this course.",
    "The feedback I receive helps me improve my performance.",
    "I feel motivated to learn more about this subject.",
    "The course meets my expectations.",
    "I can easily access course materials when needed.",
    "The course workload is manageable.",
    "I feel comfortable asking questions in this course.",
    "The course objectives are clear to me.",
    "I am satisfied with my overall learning experience."
]

# Simple user database (in production, use a proper database)
# Format: {username: password}
USER_DATABASE = {
    "student1": "pass123",
    "student2": "pass123",
    "student3": "pass123",
    "admin": "admin123"
}

# File to store responses
RESPONSES_FILE = "student_responses.json"

def load_responses():
    """Load student responses from file"""
    if os.path.exists(RESPONSES_FILE):
        with open(RESPONSES_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_responses(responses):
    """Save student responses to file"""
    with open(RESPONSES_FILE, 'w') as f:
        json.dump(responses, f, indent=2)

def authenticate_user(username, password):
    """Check if username and password are valid"""
    return username in USER_DATABASE and USER_DATABASE[username] == password

def get_question_order(username):
    """Get randomized question order for a specific student"""
    # Use username hash as seed for consistent randomization per student
    seed = int(hashlib.md5(username.encode()).hexdigest(), 16) % (2**32)
    random.seed(seed)
    
    # Create shuffled list of question indices
    question_indices = list(range(len(QUIZ_QUESTIONS)))
    random.shuffle(question_indices)
    
    return question_indices

def initialize_student_session(username):
    """Initialize session for a logged-in student"""
    if 'question_order' not in st.session_state:
        st.session_state.question_order = get_question_order(username)
    if 'current_question' not in st.session_state:
        st.session_state.current_question = 0
    if 'answers' not in st.session_state:
        st.session_state.answers = []
    if 'quiz_completed' not in st.session_state:
        st.session_state.quiz_completed = False

def submit_answer(selected_option, username):
    """Handle answer submission"""
    # Get the actual question index from the shuffled order
    actual_question_idx = st.session_state.question_order[st.session_state.current_question]
    question_text = QUIZ_QUESTIONS[actual_question_idx]
    
    st.session_state.answers.append({
        "question_index": actual_question_idx,
        "question": question_text,
        "answer": LIKERT_OPTIONS[selected_option],
        "answer_index": selected_option
    })
    
    # Move to next question or complete quiz
    if st.session_state.current_question < len(QUIZ_QUESTIONS) - 1:
        st.session_state.current_question += 1
    else:
        st.session_state.quiz_completed = True
        # Save responses
        save_student_responses(username)

def save_student_responses(username):
    """Save student responses to file"""
    responses = load_responses()
    
    response_data = {
        "username": username,
        "timestamp": datetime.now().isoformat(),
        "question_order": st.session_state.question_order,
        "answers": st.session_state.answers
    }
    
    # Store responses by username (overwrites previous if exists)
    responses[username] = response_data
    save_responses(responses)

def reset_quiz(username):
    """Reset the quiz for a student"""
    st.session_state.current_question = 0
    st.session_state.answers = []
    st.session_state.quiz_completed = False
    # Keep the same question order for consistency
    st.session_state.question_order = get_question_order(username)

# Initialize session state
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'username' not in st.session_state:
    st.session_state.username = None

# Login page
if not st.session_state.logged_in:
    st.title("🎓 Student Quiz Application")
    st.markdown("---")
    
    st.subheader("Login")
    
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submit_login = st.form_submit_button("Login", use_container_width=True)
        
        if submit_login:
            if username and password:
                if authenticate_user(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    initialize_student_session(username)
                    st.success(f"Welcome, {username}!")
                    st.rerun()
                else:
                    st.error("Invalid username or password. Please try again.")
            else:
                st.warning("Please enter both username and password.")
    
    st.markdown("---")
    st.info("💡 **Demo Credentials:**\n- Username: `student1`, Password: `pass123`\n- Username: `student2`, Password: `pass123`\n- Username: `student3`, Password: `pass123`")

else:
    # Main quiz application
    username = st.session_state.username
    initialize_student_session(username)
    
    st.title("🎓 Student Quiz Application")
    st.markdown(f"**Logged in as:** {username}")
    
    # Logout button
    if st.button("🚪 Logout", use_container_width=False):
        st.session_state.logged_in = False
        st.session_state.username = None
        # Clear quiz state
        for key in ['current_question', 'answers', 'quiz_completed', 'question_order']:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
    
    st.markdown("---")
    
    # Check if quiz is completed
    if st.session_state.quiz_completed:
        # Show completion message
        st.header("✅ Quiz Completed!")
        st.success("Thank you for completing the quiz. Your responses have been saved.")
        
        total_questions = len(QUIZ_QUESTIONS)
        st.metric("Questions Answered", f"{total_questions}/{total_questions}")
        
        st.markdown("---")
        
        # Show summary of answers
        st.subheader("Your Responses Summary")
        
        # Count responses by type
        response_counts = {}
        for option in LIKERT_OPTIONS:
            response_counts[option] = sum(1 for ans in st.session_state.answers if ans["answer"] == option)
        
        # Display response distribution
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Strongly Agree", response_counts.get("Strongly Agree", 0))
        with col2:
            st.metric("Agree", response_counts.get("Agree", 0))
        with col3:
            st.metric("Disagree", response_counts.get("Disagree", 0))
        with col4:
            st.metric("Strongly Disagree", response_counts.get("Strongly Disagree", 0))
        
        st.markdown("---")
        
        # Show detailed responses
        with st.expander("📋 View All Your Responses", expanded=False):
            for idx, answer in enumerate(st.session_state.answers):
                st.markdown(f"**Question {idx + 1}:** {answer['question']}")
                st.markdown(f"**Your Answer:** {answer['answer']}")
                st.markdown("---")
        
        st.markdown("---")
        
        # Reset button
        if st.button("🔄 Retake Quiz", use_container_width=True):
            reset_quiz(username)
            st.rerun()
    
    else:
        # Show current question
        # Get the question index from the shuffled order
        question_idx = st.session_state.question_order[st.session_state.current_question]
        current_question = QUIZ_QUESTIONS[question_idx]
        
        question_num = st.session_state.current_question + 1
        total_questions = len(QUIZ_QUESTIONS)
        
        # Progress bar
        progress = question_num / total_questions
        st.progress(progress)
        st.caption(f"Question {question_num} of {total_questions}")
        
        st.markdown("---")
        
        # Display question
        st.subheader(f"Q{question_num}: {current_question}")
        
        st.markdown("")
        st.markdown("**Please select your level of agreement:**")
        
        # Display Likert scale options
        selected_option = st.radio(
            "Your answer:",
            options=range(len(LIKERT_OPTIONS)),
            format_func=lambda x: LIKERT_OPTIONS[x],
            key=f"question_{question_num}",
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Submit button
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("Submit Answer", use_container_width=True, type="primary"):
                submit_answer(selected_option, username)
                st.rerun()
        
        # Show progress
        st.markdown("")
        st.caption(f"Progress: {question_num}/{total_questions} questions answered")
    
    # Sidebar
    with st.sidebar:
        st.header("📊 Quiz Info")
        st.markdown(f"**Student:** {username}")
        st.markdown(f"**Total Questions:** {len(QUIZ_QUESTIONS)}")
        
        if not st.session_state.quiz_completed:
            st.markdown(f"**Current Question:** {st.session_state.current_question + 1}")
            st.markdown(f"**Answered:** {len(st.session_state.answers)}")
        else:
            st.markdown("**Status:** ✅ Completed")
        
        st.markdown("---")
        st.markdown("### Instructions")
        st.markdown("""
        1. Read each statement carefully
        2. Select your level of agreement
        3. Click 'Submit Answer'
        4. Complete all questions
        5. Review your responses at the end
        """)
        
        if not st.session_state.quiz_completed:
            if st.button("🔄 Restart Quiz", use_container_width=True):
                reset_quiz(username)
                st.rerun()
