import streamlit as st
import json
import os

from data.chatbot.ai_evaluator import evaluate_answer_with_ai


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Intelligent Interview Chatbot",
    page_icon="🤖",
    layout="wide"
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    .main-title {
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        font-size: 18px;
        color: #777;
        margin-bottom: 25px;
    }

    .score-box {
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #ddd;
        text-align: center;
        margin-bottom: 15px;
    }

    .selected-box {
        padding: 25px;
        border-radius: 12px;
        border: 2px solid #28a745;
        text-align: center;
        margin: 20px 0;
    }

    .shortlisted-box {
        padding: 25px;
        border-radius: 12px;
        border: 2px solid #ffc107;
        text-align: center;
        margin: 20px 0;
    }

    .rejected-box {
        padding: 25px;
        border-radius: 12px;
        border: 2px solid #dc3545;
        text-align: center;
        margin: 20px 0;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ============================================================
# LOAD QUESTIONS
# ============================================================

QUESTIONS_FILE = os.path.join(
    "data",
    "chatbot",
    "questions.json"
)


def load_questions():

    if not os.path.exists(QUESTIONS_FILE):

        return {}

    try:

        with open(
            QUESTIONS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except Exception as e:

        st.error(
            f"Unable to load questions.json: {e}"
        )

        return {}


questions_data = load_questions()


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_questions_for_role(
    role,
    round_name
):

    """
    Tries to support several possible
    questions.json structures.
    """

    role_data = questions_data.get(
        role,
        {}
    )


    # --------------------------------------------------------
    # Structure:
    #
    # {
    #   "Data Scientist": {
    #       "technical": [...],
    #       "hr": [...]
    #   }
    # }
    # --------------------------------------------------------

    if isinstance(role_data, dict):

        result = role_data.get(
            round_name,
            []
        )

        if isinstance(result, list):

            return result


    # --------------------------------------------------------
    # Structure:
    #
    # {
    #   "Data Scientist": {
    #       "Technical": [...],
    #       "HR": [...]
    #   }
    # }
    # --------------------------------------------------------

    if isinstance(role_data, dict):

        result = role_data.get(
            round_name.capitalize(),
            []
        )

        if isinstance(result, list):

            return result


    return []


def normalize_question(question):

    """
    Converts different question formats
    into a standard dictionary.
    """

    if isinstance(question, str):

        return {
            "question": question,
            "expected_concepts": []
        }


    if isinstance(question, dict):

        text = (
            question.get("question")
            or question.get("text")
            or question.get("Question")
            or ""
        )


        concepts = (
            question.get("expected_concepts")
            or question.get("concepts")
            or question.get("keywords")
            or []
        )


        if not isinstance(concepts, list):

            concepts = [str(concepts)]


        return {
            "question": text,
            "expected_concepts": concepts
        }


    return {
        "question": str(question),
        "expected_concepts": []
    }


def get_fallback_questions(role):

    """
    Used only if questions.json does not contain
    the selected role.
    """

    technical = {

        "Data Scientist": [
            {
                "question":
                    "What is overfitting and how can you prevent it?",
                "expected_concepts": [
                    "overfitting",
                    "training data",
                    "unseen data",
                    "regularization",
                    "cross validation"
                ]
            },
            {
                "question":
                    "What is the difference between supervised and unsupervised learning?",
                "expected_concepts": [
                    "supervised learning",
                    "unsupervised learning",
                    "labeled data",
                    "unlabeled data",
                    "classification",
                    "clustering"
                ]
            },
            {
                "question":
                    "Explain precision and recall.",
                "expected_concepts": [
                    "precision",
                    "recall",
                    "true positive",
                    "false positive",
                    "false negative"
                ]
            }
        ],

        "Data Analyst": [
            {
                "question":
                    "What is the difference between INNER JOIN and LEFT JOIN in SQL?",
                "expected_concepts": [
                    "inner join",
                    "left join",
                    "matching rows",
                    "unmatched rows"
                ]
            },
            {
                "question":
                    "What is the difference between WHERE and HAVING in SQL?",
                "expected_concepts": [
                    "where",
                    "having",
                    "filter",
                    "group by",
                    "aggregate"
                ]
            },
            {
                "question":
                    "What is the purpose of data visualization?",
                "expected_concepts": [
                    "visualization",
                    "patterns",
                    "trends",
                    "insights",
                    "charts"
                ]
            }
        ],

        "Python Developer": [
            {
                "question":
                    "What is the difference between a list and a tuple in Python?",
                "expected_concepts": [
                    "list",
                    "tuple",
                    "mutable",
                    "immutable"
                ]
            },
            {
                "question":
                    "What are Python decorators?",
                "expected_concepts": [
                    "decorator",
                    "function",
                    "wrapper",
                    "modify behavior"
                ]
            },
            {
                "question":
                    "Explain the difference between shallow copy and deep copy.",
                "expected_concepts": [
                    "shallow copy",
                    "deep copy",
                    "nested objects",
                    "reference"
                ]
            }
        ],

        "Machine Learning Engineer": [
            {
                "question":
                    "What is overfitting and how can you prevent it?",
                "expected_concepts": [
                    "overfitting",
                    "training data",
                    "unseen data",
                    "regularization",
                    "cross validation"
                ]
            },
            {
                "question":
                    "What is the difference between supervised and unsupervised learning?",
                "expected_concepts": [
                    "supervised learning",
                    "unsupervised learning",
                    "labeled data",
                    "unlabeled data"
                ]
            },
            {
                "question":
                    "What is the purpose of train, validation, and test datasets?",
                "expected_concepts": [
                    "training",
                    "validation",
                    "testing",
                    "model evaluation"
                ]
            }
        ]
    }


    hr_questions = [

        {
            "question":
                "Tell me about yourself.",
            "expected_concepts": [
                "education",
                "skills",
                "projects",
                "career goals"
            ]
        },

        {
            "question":
                "Why do you want to join this role?",
            "expected_concepts": [
                "interest",
                "skills",
                "career",
                "role"
            ]
        }
    ]


    technical_questions = technical.get(
        role,
        technical["Data Scientist"]
    )


    return {
        "technical": technical_questions,
        "hr": hr_questions
    }


# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================

defaults = {

    "started": False,

    "technical_started": False,

    "technical_completed": False,

    "hr_started": False,

    "hr_completed": False,

    "completed": False,

    "candidate_name": "",

    "role": "",

    "experience": "",

    "technical_questions": [],

    "hr_questions": [],

    "technical_answers": [],

    "hr_answers": [],

    "technical_results": [],

    "hr_results": [],

    "technical_index": 0,

    "hr_index": 0,

    "current_evaluation": None
}


for key, value in defaults.items():

    if key not in st.session_state:

        st.session_state[key] = value


# ============================================================
# TITLE
# ============================================================

st.markdown(
    '<div class="main-title">🤖 Intelligent Interview Chatbot</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Practice a realistic interview based on your selected job role.'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# START SCREEN
# ============================================================

if not st.session_state.started:

    st.header("🎯 Start Your Interview")


    candidate_name = st.text_input(
        "Candidate Name",
        placeholder="Enter your name"
    )


    role = st.selectbox(
        "Select Job Role",
        [
            "Data Scientist",
            "Data Analyst",
            "Python Developer",
            "Machine Learning Engineer"
        ]
    )


    experience = st.selectbox(
        "Experience Level",
        [
            "Fresher",
            "0-2 Years",
            "2-5 Years",
            "5+ Years"
        ]
    )


    if st.button(
        "🚀 Start Interview",
        use_container_width=True
    ):

        if not candidate_name.strip():

            st.warning(
                "Please enter your name."
            )

            st.stop()


        # ----------------------------------------------------
        # GET QUESTIONS
        # ----------------------------------------------------

        technical_questions = get_questions_for_role(
            role,
            "technical"
        )

        hr_questions = get_questions_for_role(
            role,
            "hr"
        )


        # ----------------------------------------------------
        # FALLBACK
        # ----------------------------------------------------

        if not technical_questions or not hr_questions:

            fallback = get_fallback_questions(
                role
            )

            if not technical_questions:

                technical_questions = fallback[
                    "technical"
                ]

            if not hr_questions:

                hr_questions = fallback[
                    "hr"
                ]


        # ----------------------------------------------------
        # NORMALIZE
        # ----------------------------------------------------

        technical_questions = [

            normalize_question(q)

            for q in technical_questions[:3]

        ]


        hr_questions = [

            normalize_question(q)

            for q in hr_questions[:2]

        ]


        # ----------------------------------------------------
        # SAVE SESSION
        # ----------------------------------------------------

        st.session_state.candidate_name = (
            candidate_name.strip()
        )

        st.session_state.role = role

        st.session_state.experience = experience

        st.session_state.technical_questions = (
            technical_questions
        )

        st.session_state.hr_questions = (
            hr_questions
        )

        st.session_state.technical_answers = []

        st.session_state.hr_answers = []

        st.session_state.technical_results = []

        st.session_state.hr_results = []

        st.session_state.technical_index = 0

        st.session_state.hr_index = 0

        st.session_state.started = True

        st.session_state.technical_started = True

        st.session_state.technical_completed = False

        st.session_state.hr_started = False

        st.session_state.hr_completed = False

        st.session_state.completed = False

        st.rerun()


    st.stop()


# ============================================================
# CANDIDATE HEADER
# ============================================================

st.success(
    f"Welcome, {st.session_state.candidate_name}! "
    f"Let's continue your "
    f"{st.session_state.role} interview."
)

st.write(
    f"**Experience Level:** "
    f"{st.session_state.experience}"
)


# ============================================================
# TECHNICAL ROUND
# ============================================================

if (
    st.session_state.technical_started
    and not st.session_state.technical_completed
):

    st.header("💻 Technical Round")


    total_questions = len(
        st.session_state.technical_questions
    )


    current_index = (
        st.session_state.technical_index
    )


    if current_index < total_questions:

        current_question = (
            st.session_state.technical_questions[
                current_index
            ]
        )


        st.progress(
            (
                current_index
                / total_questions
            )
        )


        st.subheader(
            f"Question {current_index + 1} "
            f"of {total_questions}"
        )


        st.write(
            current_question["question"]
        )


        answer_key = (
            f"technical_answer_{current_index}"
        )


        answer = st.text_area(
            "Your Answer",
            key=answer_key,
            height=180,
            placeholder=(
                "Type your answer here..."
            )
        )


        if st.button(
            "Submit Answer",
            key=f"technical_submit_{current_index}",
            use_container_width=True
        ):

            if not answer.strip():

                st.warning(
                    "Please enter an answer before submitting."
                )

                st.stop()


            with st.spinner(
                "🤖 Gemini is evaluating your answer..."
            ):

                result = evaluate_answer_with_ai(

                    question=current_question[
                        "question"
                    ],

                    answer=answer,

                    role=st.session_state.role,

                    expected_concepts=current_question[
                        "expected_concepts"
                    ]
                )


            if not result.get("success"):

                st.error(
                    "AI evaluation failed."
                )

                st.error(
                    result.get(
                        "error",
                        "Unknown error"
                    )
                )

                st.stop()


            # ------------------------------------------------
            # SAVE ANSWER AND RESULT
            # ------------------------------------------------

            st.session_state.technical_answers.append(
                answer
            )

            st.session_state.technical_results.append(
                result
            )


            # ------------------------------------------------
            # SHOW EVALUATION
            # ------------------------------------------------

            st.success(
                "Answer evaluated successfully."
            )


            st.metric(
                "Score",
                f"{result['overall_score']}/10"
            )


            st.write(
                "**Feedback:**"
            )

            st.write(
                result.get(
                    "feedback",
                    ""
                )
            )


            # ------------------------------------------------
            # NEXT QUESTION
            # ------------------------------------------------

            st.session_state.technical_index += 1

            st.rerun()


# ============================================================
# TECHNICAL ROUND COMPLETION
# ============================================================

if (
    st.session_state.technical_started
    and not st.session_state.technical_completed
    and st.session_state.technical_index
    >= len(st.session_state.technical_questions)
):

    st.session_state.technical_completed = True

    st.session_state.technical_started = False

    st.session_state.hr_started = True

    st.rerun()


# ============================================================
# TECHNICAL SUMMARY
# ============================================================

if st.session_state.technical_completed:

    st.success(
        "🎉 Technical Round Completed!"
    )


    technical_results = (
        st.session_state.technical_results
    )


    technical_total = sum(

        result["overall_score"]

        for result in technical_results

    )


    technical_average = (

        technical_total
        / len(technical_results)

        if technical_results

        else 0

    )


    technical_score = round(
        technical_total
    )


    st.header(
        "📊 Technical Round Summary"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "Total Score",
            f"{technical_score}/30"
        )


    with col2:

        st.metric(
            "Average Score",
            f"{technical_average:.1f}/10"
        )


# ============================================================
# HR ROUND
# ============================================================

if (
    st.session_state.hr_started
    and not st.session_state.hr_completed
):

    st.header("👔 HR Interview")


    total_hr = len(
        st.session_state.hr_questions
    )


    current_hr_index = (
        st.session_state.hr_index
    )


    if current_hr_index < total_hr:

        current_question = (
            st.session_state.hr_questions[
                current_hr_index
            ]
        )


        st.progress(
            current_hr_index / total_hr
        )


        st.subheader(
            f"HR Question "
            f"{current_hr_index + 1} "
            f"of {total_hr}"
        )


        st.write(
            current_question["question"]
        )


        answer = st.text_area(
            "Your Answer",
            key=f"hr_answer_{current_hr_index}",
            height=180,
            placeholder=(
                "Type your answer here..."
            )
        )


        if st.button(
            "Submit HR Answer",
            key=f"hr_submit_{current_hr_index}",
            use_container_width=True
        ):

            if not answer.strip():

                st.warning(
                    "Please enter an answer."
                )

                st.stop()


            with st.spinner(
                "🤖 Gemini is evaluating your HR answer..."
            ):

                result = evaluate_answer_with_ai(

                    question=current_question[
                        "question"
                    ],

                    answer=answer,

                    role=st.session_state.role,

                    expected_concepts=current_question[
                        "expected_concepts"
                    ]
                )


            if not result.get("success"):

                st.error(
                    "AI evaluation failed."
                )

                st.error(
                    result.get(
                        "error",
                        "Unknown error"
                    )
                )

                st.stop()


            st.session_state.hr_answers.append(
                answer
            )

            st.session_state.hr_results.append(
                result
            )


            st.success(
                "HR answer evaluated successfully."
            )


            st.metric(
                "Score",
                f"{result['overall_score']}/10"
            )


            st.write(
                "**Feedback:**"
            )

            st.write(
                result.get(
                    "feedback",
                    ""
                )
            )


            st.session_state.hr_index += 1

            st.rerun()


# ============================================================
# HR COMPLETION
# ============================================================

if (
    st.session_state.hr_started
    and not st.session_state.hr_completed
    and st.session_state.hr_index
    >= len(st.session_state.hr_questions)
):

    st.session_state.hr_completed = True

    st.session_state.hr_started = False

    st.session_state.completed = True

    st.rerun()


# ============================================================
# FINAL REPORT
# ============================================================

if st.session_state.completed:

    st.success(
        "🏆 Interview Completed Successfully!"
    )


    # ========================================================
    # CALCULATE SCORES
    # ========================================================

    technical_results = (
        st.session_state.technical_results
    )

    hr_results = (
        st.session_state.hr_results
    )


    technical_total = sum(

        result["overall_score"]

        for result in technical_results

    )


    hr_total = sum(

        result["overall_score"]

        for result in hr_results

    )


    technical_average = (

        technical_total
        / len(technical_results)

        if technical_results

        else 0

    )


    hr_average = (

        hr_total
        / len(hr_results)

        if hr_results

        else 0

    )


    technical_score = round(
        technical_total
    )


    hr_score = round(
        hr_total
    )


    overall_score = (

        (
            technical_score
            + hr_score
        )
        / 50
    ) * 100


    overall_score = round(
        overall_score,
        1
    )


    # ========================================================
    # REPORT HEADER
    # ========================================================

    st.header(
        "📊 Final Interview Report"
    )


    st.write(
        f"**Candidate:** "
        f"{st.session_state.candidate_name}"
    )


    st.write(
        f"**Target Role:** "
        f"{st.session_state.role}"
    )


    st.write(
        f"**Experience Level:** "
        f"{st.session_state.experience}"
    )


    # ========================================================
    # SCORE OVERVIEW
    # ========================================================

    st.header(
        "🏆 Score Overview"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "Technical",
            f"{technical_score}/30"
        )


    with col2:

        st.metric(
            "HR",
            f"{hr_score}/20"
        )


    with col3:

        st.metric(
            "Overall",
            f"{overall_score}%"
        )


    # ========================================================
    # PERFORMANCE
    # ========================================================

    st.header(
        "📈 Performance"
    )


    st.write(
        f"**Technical Average:** "
        f"{technical_average:.1f}/10"
    )


    st.write(
        f"**HR Average:** "
        f"{hr_average:.1f}/10"
    )


    st.write(
        f"**Overall Score:** "
        f"{overall_score}%"
    )


    # ========================================================
    # STRENGTHS
    # ========================================================

    st.header(
        "💪 Strengths"
    )


    strengths = []


    if technical_average >= 7:

        strengths.append(
            "Strong technical performance"
        )

    elif technical_average >= 6:

        strengths.append(
            "Good understanding of technical concepts"
        )


    if hr_average >= 7:

        strengths.append(
            "Good HR and communication performance"
        )


    if overall_score >= 70:

        strengths.append(
            "Provides reasonably detailed answers"
        )


    if not strengths:

        strengths.append(
            "Shows willingness to learn"
        )


    for strength in strengths:

        st.write(
            f"✓ {strength}"
        )


    # ========================================================
    # AREAS TO IMPROVE
    # ========================================================

    st.header(
        "📚 Areas to Improve"
    )


    improvements = []


    if technical_average < 7:

        improvements.append(
            "Strengthen your technical fundamentals."
        )


    if hr_average < 7:

        improvements.append(
            "Improve HR communication and confidence."
        )


    if overall_score < 65:

        improvements.append(
            "Practice more interview questions."
        )


    # Collect AI improvements

    all_results = (
        technical_results
        + hr_results
    )


    ai_improvements = []


    for result in all_results:

        for improvement in result.get(
            "improvements",
            []
        ):

            if improvement not in ai_improvements:

                ai_improvements.append(
                    improvement
                )


    for improvement in ai_improvements[:5]:

        if improvement not in improvements:

            improvements.append(
                improvement
            )


    if not improvements:

        improvements.append(
            "Continue practicing and strengthening your interview skills."
        )


    for improvement in improvements:

        st.write(
            f"• {improvement}"
        )


    # ========================================================
    # FINAL DECISION
    # ========================================================

    st.header(
        "🎯 Final Interview Decision"
    )


    # --------------------------------------------------------
    # SELECTED
    # --------------------------------------------------------

    if (
        overall_score >= 80
        and technical_average >= 7
        and hr_average >= 7
    ):

        st.markdown(
            """
            <div class="selected-box">

            <h1>🟢 SELECTED</h1>

            <h3>Congratulations!</h3>

            <p>
            You have successfully met the interview
            selection requirements.
            </p>

            </div>
            """,
            unsafe_allow_html=True
        )


    # --------------------------------------------------------
    # SHORTLISTED
    # --------------------------------------------------------

    elif (
        overall_score >= 65
        and technical_average >= 6
        and hr_average >= 6
    ):

        st.markdown(
            """
            <div class="shortlisted-box">

            <h1>🟡 SHORTLISTED FOR FURTHER EVALUATION</h1>

            <p>
            You demonstrated good potential and have
            a solid foundation.
            </p>

            <p>
            Strengthen the recommended areas to improve
            your chances in the next stage.
            </p>

            </div>
            """,
            unsafe_allow_html=True
        )


    # --------------------------------------------------------
    # BETTER LUCK
    # --------------------------------------------------------

    else:

        st.markdown(
            """
            <div class="rejected-box">

            <h1>🔴 BETTER LUCK NEXT TIME</h1>

            <p>
            Your current performance needs improvement.
            </p>

            <p>
            Review the recommended topics, practice your
            answers, and try the interview again.
            </p>

            </div>
            """,
            unsafe_allow_html=True
        )


    # ========================================================
    # SELECTION REQUIREMENTS
    # ========================================================

    st.header(
        "📋 Selection Requirements"
    )


    st.write(
        "🟢 **Selected:** "
        "Overall ≥ 80%, Technical ≥ 7/10, HR ≥ 7/10"
    )


    st.write(
        "🟡 **Shortlisted:** "
        "Overall ≥ 65%, Technical ≥ 6/10, HR ≥ 6/10"
    )


    st.write(
        "🔴 **Better Luck Next Time:** "
        "Below the required thresholds"
    )


    # ========================================================
    # DETAILED PERFORMANCE
    # ========================================================

    st.header(
        "📝 Detailed Interview Performance"
    )


    # ========================================================
    # TECHNICAL DETAILS
    # ========================================================

    st.subheader(
        "💻 Technical Round"
    )


    for index, result in enumerate(
        technical_results
    ):

        with st.expander(
            f"Technical Question {index + 1} "
            f"— {result['overall_score']}/10"
        ):

            question = (
                st.session_state
                .technical_questions[index]
                ["question"]
            )


            st.write(
                f"**Question:** {question}"
            )


            st.write(
                "**Your Answer:**"
            )


            st.write(
                st.session_state
                .technical_answers[index]
            )


            st.write(
                f"**Score:** "
                f"{result['overall_score']}/10"
            )


            st.write(
                "**AI Feedback:**"
            )


            st.write(
                result.get(
                    "feedback",
                    ""
                )
            )


            if result.get(
                "improvements"
            ):

                st.write(
                    "**Areas to Improve:**"
                )


                for item in result[
                    "improvements"
                ]:

                    st.write(
                        f"• {item}"
                    )


            if result.get(
                "better_answer"
            ):

                st.write(
                    "**Better Answer:**"
                )


                st.write(
                    result[
                        "better_answer"
                    ]
                )


    # ========================================================
    # HR DETAILS
    # ========================================================

    st.subheader(
        "👔 HR Round"
    )


    for index, result in enumerate(
        hr_results
    ):

        with st.expander(
            f"HR Question {index + 1} "
            f"— {result['overall_score']}/10"
        ):

            question = (
                st.session_state
                .hr_questions[index]
                ["question"]
            )


            st.write(
                f"**Question:** {question}"
            )


            st.write(
                "**Your Answer:**"
            )


            st.write(
                st.session_state
                .hr_answers[index]
            )


            st.write(
                f"**Score:** "
                f"{result['overall_score']}/10"
            )


            st.write(
                "**AI Feedback:**"
            )


            st.write(
                result.get(
                    "feedback",
                    ""
                )
            )


            if result.get(
                "improvements"
            ):

                st.write(
                    "**Areas to Improve:**"
                )


                for item in result[
                    "improvements"
                ]:

                    st.write(
                        f"• {item}"
                    )


            if result.get(
                "better_answer"
            ):

                st.write(
                    "**Better Answer:**"
                )


                st.write(
                    result[
                        "better_answer"
                    ]
                )


    # ========================================================
    # RESTART
    # ========================================================

    st.divider()


    if st.button(
        "🔄 Start New Interview",
        use_container_width=True
    ):

        for key in defaults:

            if key in st.session_state:

                del st.session_state[key]


        st.rerun()