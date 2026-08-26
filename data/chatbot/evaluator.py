def evaluate_answer(answer, question_data):
    """
    Evaluates the candidate's answer using a simple
    rule-based scoring system.
    """

    answer = answer.lower().strip()

    score = 0
    feedback = []

    # Check answer length
    word_count = len(answer.split())

    if word_count < 10:
        score += 2
        feedback.append(
            "Your answer is too short. Try explaining your answer in more detail."
        )

    elif word_count < 30:
        score += 5
        feedback.append(
            "Good start, but adding more explanation or an example would improve your answer."
        )

    else:
        score += 8
        feedback.append(
            "Good level of explanation and detail."
        )

    # Basic quality check
    if word_count >= 50:
        score += 2
        feedback.append(
            "You provided a detailed answer."
        )

    # Prevent score from exceeding 10
    score = min(score, 10)

    return {
        "score": score,
        "feedback": feedback,
        "word_count": word_count
    }