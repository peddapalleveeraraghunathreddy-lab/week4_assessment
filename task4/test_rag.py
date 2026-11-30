
from task4.rag import answer_question


# Six questions whose answers are in the manual
answerable_questions = [
    "How can I reset my password?",
    "How many unsuccessful password attempts lock an account?",
    "What is the maximum file upload size?",
    "What does error code SDP-403 mean?",
    "How can an Account Owner download an invoice?",
    "How can I cancel my subscription?"
]


# Four questions whose answers are not in the manual
unanswerable_questions = [
    "Does HelpDesk Pro support cryptocurrency trading?",
    "Can I use HelpDesk Pro without an internet connection?",
    "Does HelpDesk Pro provide free lifetime subscriptions?",
    "Which programming language was used to develop HelpDesk Pro?"
]


if __name__ == "__main__":

    print("\n========== ANSWERABLE QUESTIONS ==========")

    for index, question in enumerate(answerable_questions, start=1):

        print(f"\nTest {index}: {question}")

        result = answer_question(question)

        print("Answer:", result["answer"])
        print("Sources:", result["sources"])

    print("\n========== UNANSWERABLE QUESTIONS ==========")

    for index, question in enumerate(unanswerable_questions, start=1):

        print(f"\nTest {index}: {question}")

        result = answer_question(question)

        print("Answer:", result["answer"])
        print("Sources:", result["sources"])

        if "i don't know" in result["answer"].lower():
            print("Status: PASS")
        else:
            print("Status: FAIL")
