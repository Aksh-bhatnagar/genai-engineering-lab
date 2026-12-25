import json


class ReflectionWorkflow:

    def __init__(self, agent, max_iterations=3):
        if max_iterations < 1:
            raise ValueError("max_iterations must be at least 1.")

        self.agent = agent
        self.max_iterations = max_iterations

    def generate(self, query):
        prompt = f"""
You are a travel recommendation expert.

Generate a practical, accurate and well-structured response.
Follow all the user's requirements.
Do not invent information.

User query:
{query}
"""
        return self.agent.run(prompt)

    def evaluate(self, query, answer):
        prompt = f"""
You are a strict travel response evaluator.

Evaluate the answer against the original user query.

Evaluation criteria:
- Relevance
- Completeness
- Practicality
- Adherence to user constraints
- Clarity
- Internal consistency

User query:
{query}

Generated answer:
{answer}

Return only valid JSON in this format:

{{
    "passed": false,
    "feedback": [
        "Specific issue that needs improvement"
    ]
}}

If the answer satisfies the criteria, set passed to true
and feedback to an empty list.

Do not include Markdown or additional explanations.
"""

        response = self.agent.run(prompt)

        try:
            evaluation = json.loads(response)
        except (json.JSONDecodeError, TypeError) as e:
            raise ValueError("Evaluator returned invalid JSON.") from e

        if not isinstance(evaluation, dict):
            raise ValueError("Evaluation must be a JSON object.")

        if not isinstance(evaluation.get("passed"), bool):
            raise ValueError("Invalid evaluation status.")

        feedback = evaluation.get("feedback")

        if not isinstance(feedback, list):
            raise ValueError("Feedback must be a list.")

        if not all(isinstance(item, str) for item in feedback):
            raise ValueError("Feedback items must be strings.")

        if not evaluation["passed"] and not feedback:
            raise ValueError("Failed evaluation requires feedback.")

        return evaluation

    def improve(self, query, answer, feedback):
        prompt = f"""
You are a travel recommendation expert.

Improve the previous answer using the evaluator's feedback.

Original user query:
{query}

Previous answer:
{answer}

Evaluator feedback:
{json.dumps(feedback, ensure_ascii=False)}

Instructions:
- Address all feedback.
- Preserve correct information.
- Follow the original user requirements.
- Do not introduce unsupported information.
- Return only the improved answer.
"""
        return self.agent.run(prompt)

    def run(self, query):
        answer = self.generate(query)

        for iteration in range(1, self.max_iterations + 1):

            print(f"\n[Reflection] Iteration {iteration}")

            evaluation = self.evaluate(query, answer)

            print(f"[Evaluator] Passed: {evaluation['passed']}")

            if evaluation["passed"]:
                return {
                    "answer": answer,
                    "passed": True,
                    "iterations": iteration,
                    "feedback": []
                }

            feedback = evaluation["feedback"]

            print(f"[Evaluator] Feedback: {feedback}")

            if iteration < self.max_iterations:
                answer = self.improve(query, answer, feedback)

        return {
            "answer": answer,
            "passed": False,
            "iterations": self.max_iterations,
            "feedback": feedback
        }