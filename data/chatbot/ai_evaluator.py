import os
import json
import re
import time

from dotenv import load_dotenv
from google import genai


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. "
        "Check your .env file."
    )


# ============================================================
# GEMINI CLIENT
# ============================================================

client = genai.Client(
    api_key=API_KEY
)


# ============================================================
# GEMINI MODEL
# ============================================================

MODEL_NAME = "gemini-3.5-flash-lite"


# ============================================================
# EXTRACT JSON FROM GEMINI RESPONSE
# ============================================================

def extract_json(text):

    if not text:
        return None

    text = text.strip()

    # Remove markdown JSON code blocks
    text = re.sub(
        r"```json\s*",
        "",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"```\s*",
        "",
        text
    )

    # Try direct JSON parsing
    try:
        return json.loads(text)

    except json.JSONDecodeError:
        pass

    # Try extracting JSON object
    match = re.search(
        r"\{.*\}",
        text,
        re.DOTALL
    )

    if match:

        try:
            return json.loads(
                match.group(0)
            )

        except json.JSONDecodeError:
            pass

    return None


# ============================================================
# NORMALIZE GEMINI RESULT
# ============================================================

def normalize_result(data):

    if not isinstance(data, dict):

        return {
            "score": 0,
            "overall_score": 0,
            "feedback": "Unable to evaluate the answer.",
            "strengths": [],
            "improvements": []
        }


    # --------------------------------------------------------
    # GET SCORE
    # --------------------------------------------------------

    score = data.get(
        "overall_score",
        data.get("score", 0)
    )


    try:

        score = float(score)

    except (TypeError, ValueError):

        score = 0


    # Keep score between 0 and 10

    score = max(
        0,
        min(10, score)
    )


    # Convert 8.0 -> 8

    if score.is_integer():

        score = int(score)


    # --------------------------------------------------------
    # FEEDBACK
    # --------------------------------------------------------

    feedback = data.get(
        "feedback",
        ""
    )


    if not isinstance(
        feedback,
        str
    ):

        feedback = str(feedback)


    # --------------------------------------------------------
    # STRENGTHS
    # --------------------------------------------------------

    strengths = data.get(
        "strengths",
        []
    )


    if isinstance(
        strengths,
        str
    ):

        strengths = [strengths]


    if not isinstance(
        strengths,
        list
    ):

        strengths = []


    # --------------------------------------------------------
    # IMPROVEMENTS
    # --------------------------------------------------------

    improvements = data.get(
        "improvements",
        []
    )


    if isinstance(
        improvements,
        str
    ):

        improvements = [improvements]


    if not isinstance(
        improvements,
        list
    ):

        improvements = []


    # --------------------------------------------------------
    # BETTER ANSWER
    # --------------------------------------------------------

    better_answer = data.get(
        "better_answer",
        ""
    )


    if not isinstance(
        better_answer,
        str
    ):

        better_answer = str(
            better_answer
        )


    # --------------------------------------------------------
    # RETURN STANDARD FORMAT
    # --------------------------------------------------------

    return {

        "score": score,

        "overall_score": score,

        "feedback": feedback,

        "strengths": strengths,

        "improvements": improvements,

        "better_answer": better_answer

    }


# ============================================================
# AI INTERVIEW ANSWER EVALUATOR
# ============================================================

def evaluate_answer_with_ai(

    question,

    answer,

    role="General",

    expected_concepts=None,

    max_retries=3

):

    # ========================================================
    # EXPECTED CONCEPTS
    # ========================================================

    if expected_concepts is None:

        expected_concepts = []


    concepts = ", ".join(

        str(concept)

        for concept in expected_concepts

    )


    # ========================================================
    # VALIDATE QUESTION
    # ========================================================

    if not question or not question.strip():

        return {

            "success": False,

            "error":
                "Interview question is empty.",

            "score": 0,

            "overall_score": 0

        }


    # ========================================================
    # VALIDATE ANSWER
    # ========================================================

    if not answer or not answer.strip():

        return {

            "success": False,

            "error":
                "Answer is empty.",

            "score": 0,

            "overall_score": 0

        }


    # ========================================================
    # GEMINI PROMPT
    # ========================================================

    prompt = f"""
You are an experienced interview evaluator.

Evaluate a candidate's answer for a {role} interview.

INTERVIEW QUESTION:
{question}

CANDIDATE ANSWER:
{answer}

IMPORTANT CONCEPTS EXPECTED:
{concepts}

Evaluate the candidate based on:

1. Technical correctness
2. Understanding
3. Relevance
4. Completeness
5. Clarity

Scoring:

9-10 = Excellent
8 = Very Good
7 = Good
6 = Acceptable
5 = Average
4 = Below Average
0-3 = Poor

IMPORTANT RULES:

- Evaluate the actual answer.
- Do not give a high score simply because the answer is long.
- Check whether the candidate understands the concept.
- Check whether important expected concepts are covered.
- Do not heavily penalize grammar.
- Consider that the candidate is a fresher.
- Give constructive feedback.
- Do not invent information that the candidate did not provide.

Return ONLY valid JSON.

Use exactly this structure:

{{
    "overall_score": 0,
    "feedback": "Explain why this score was given.",
    "strengths": [
        "Strength 1",
        "Strength 2"
    ],
    "improvements": [
        "Improvement 1",
        "Improvement 2"
    ],
    "better_answer": "Provide a stronger example answer suitable for a fresher."
}}
"""


    # ========================================================
    # GEMINI REQUEST
    # ========================================================

    last_error = None


    for attempt in range(
        1,
        max_retries + 1
    ):

        try:

            print(
                f"Gemini evaluation attempt "
                f"{attempt}/{max_retries}..."
            )


            response = client.models.generate_content(

                model=MODEL_NAME,

                contents=prompt

            )


            # =================================================
            # GET RESPONSE TEXT
            # =================================================

            raw_response = getattr(
                response,
                "text",
                None
            )


            if not raw_response:

                raise RuntimeError(
                    "Gemini returned an empty response."
                )


            print(
                "Gemini evaluation response received."
            )


            # =================================================
            # PARSE JSON
            # =================================================

            parsed = extract_json(
                raw_response
            )


            # =================================================
            # JSON PARSING FAILURE
            # =================================================

            if parsed is None:

                return {

                    "success": True,

                    "score": 5,

                    "overall_score": 5,

                    "feedback":
                        raw_response.strip(),

                    "strengths": [],

                    "improvements": [],

                    "better_answer": "",

                    "raw_response":
                        raw_response

                }


            # =================================================
            # NORMALIZE RESULT
            # =================================================

            result = normalize_result(
                parsed
            )


            result["success"] = True

            result["raw_response"] = (
                raw_response
            )


            # =================================================
            # RETURN SUCCESS
            # =================================================

            return result


        # ====================================================
        # ERROR HANDLING
        # ====================================================

        except Exception as e:

            last_error = e

            error_text = str(e).lower()


            print(
                f"Gemini error: {e}"
            )


            # =================================================
            # TEMPORARY ERROR
            # =================================================

            temporary_error = any(

                keyword in error_text

                for keyword in [

                    "429",
                    "500",
                    "502",
                    "503",
                    "504",
                    "busy",
                    "overload",
                    "temporarily",
                    "timeout",
                    "unavailable",
                    "rate limit"

                ]

            )


            # =================================================
            # RETRY
            # =================================================

            if (

                temporary_error

                and

                attempt < max_retries

            ):

                wait_time = 2 ** attempt


                print(
                    "Gemini is temporarily busy."
                )


                print(
                    f"Retrying in "
                    f"{wait_time} seconds..."
                )


                time.sleep(
                    wait_time
                )


                continue


            # =================================================
            # STOP
            # =================================================

            break


    # ========================================================
    # FINAL FAILURE
    # ========================================================

    return {

        "success": False,

        "error": (
            "Gemini evaluation failed.\n\n"
            f"Actual error: {str(last_error)}"
        ),

        "score": 0,

        "overall_score": 0,

        "feedback": "",

        "strengths": [],

        "improvements": [],

        "better_answer": ""

    }


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print(
        "=" * 60
    )

    print(
        "GEMINI AI INTERVIEW EVALUATOR TEST"
    )

    print(
        "=" * 60
    )


    test_question = (
        "What is overfitting and how can you prevent it?"
    )


    test_answer = """
Overfitting happens when a machine learning model
performs very well on training data but performs
poorly on unseen data.

We can prevent overfitting using techniques such
as cross-validation, regularization, dropout,
early stopping, and by using more training data.
"""


    result = evaluate_answer_with_ai(

        question=test_question,

        answer=test_answer,

        role="Data Scientist",

        expected_concepts=[

            "overfitting",

            "training data",

            "unseen data",

            "regularization",

            "cross validation"

        ]

    )


    print(
        "\n" + "=" * 60
    )


    if result.get("success"):

        print(
            "✅ AI EVALUATION SUCCESSFUL"
        )

        print(
            "=" * 60
        )


        print(
            f"\nScore: "
            f"{result.get('overall_score')}/10"
        )


        print(
            "\nFeedback:"
        )

        print(
            result.get(
                "feedback",
                ""
            )
        )


        print(
            "\nStrengths:"
        )


        for strength in result.get(
            "strengths",
            []
        ):

            print(
                f"• {strength}"
            )


        print(
            "\nAreas to Improve:"
        )


        for improvement in result.get(
            "improvements",
            []
        ):

            print(
                f"• {improvement}"
            )


        print(
            "\nBetter Answer:"
        )

        print(
            result.get(
                "better_answer",
                ""
            )
        )


    else:

        print(
            "❌ AI EVALUATION FAILED"
        )

        print(
            "=" * 60
        )


        print(
            "\nError:"
        )


        print(
            result.get(
                "error",
                "Unknown error"
            )
        )


    print(
        "=" * 60
    )