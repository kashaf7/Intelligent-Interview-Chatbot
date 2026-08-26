from ai_evaluator import evaluate_answer_with_ai


question = "What is overfitting and how can you prevent it?"

answer = """
Overfitting happens when a machine learning model learns the
training data too closely, including noise, and performs poorly
on unseen data. We can prevent overfitting using techniques
such as regularization, dropout, cross-validation, and by
using more training data.
"""

role = "Data Scientist"

expected_concepts = [
    "overfitting",
    "training data",
    "unseen data",
    "generalization",
    "regularization",
    "dropout",
    "cross validation"
]


print("=" * 60)
print("AI INTERVIEW EVALUATOR TEST")
print("=" * 60)

print("\nQuestion:")
print(question)

print("\nCandidate Answer:")
print(answer)

print("\nSending answer to Gemini...")

result = evaluate_answer_with_ai(
    question=question,
    answer=answer,
    role=role,
    expected_concepts=expected_concepts
)


print("\n" + "=" * 60)


if result.get("success"):

    print("✅ AI EVALUATION SUCCESSFUL")

    print("=" * 60)

    print(
        f"\nCorrectness: "
        f"{result['correctness']}/10"
    )

    print(
        f"Relevance: "
        f"{result['relevance']}/10"
    )

    print(
        f"Completeness: "
        f"{result['completeness']}/10"
    )

    print(
        f"Technical Understanding: "
        f"{result['technical_understanding']}/10"
    )

    print(
        f"Clarity: "
        f"{result['clarity']}/10"
    )

    print(
        f"\n⭐ Overall Score: "
        f"{result['overall_score']}/10"
    )

    print("\n💪 Strengths:")

    for strength in result.get(
        "strengths",
        []
    ):

        print(
            f"  ✓ {strength}"
        )

    print("\n📚 Improvements:")

    for improvement in result.get(
        "improvements",
        []
    ):

        print(
            f"  • {improvement}"
        )

    print("\n💡 Better Answer:")

    print(
        result.get(
            "better_answer",
            ""
        )
    )

    print("\n💬 AI Feedback:")

    print(
        result.get(
            "feedback",
            ""
        )
    )


else:

    print(
        "❌ AI EVALUATION FAILED"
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

    if "raw_response" in result:

        print(
            "\nGemini Raw Response:"
        )

        print(
            result["raw_response"]
        )