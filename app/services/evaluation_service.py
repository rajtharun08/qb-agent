from app.agents.evaluation_agent import run_evaluation_agent


class EvaluationService:
    """
    Service for evaluation requests.

    Calls the Evaluation Agent which routes to the correct tool
    based on evaluation type and returns results directly.
    No DB persistence — evaluations are one-time assessments.
    """

    async def execute_evaluation(self, evaluation_type: str, **kwargs):
        """
        Execute evaluation using the Evaluation Agent.

        Args:
            evaluation_type : "grammar" | "pronunciation" | "reading" |
                              "vocabulary" | "structure"
            **kwargs:
                - grammar/pronunciation/vocabulary/structure:
                    passage (str)
                - reading:
                    passage (str)
                    transcribed_text (str)
                    audio_duration_seconds (float)

        Returns:
            dict with: message, evaluation_type, status, data
        """
        print(f"EVALUATION_SERVICE: execute_evaluation(type={evaluation_type})")

        result = await run_evaluation_agent(evaluation_type, **kwargs)

        return {
            "message": "Evaluation completed successfully",
            "evaluation_type": evaluation_type,
            "status": "success",
            "data": result.get("structured_response") or result.get("evaluation"),
        }