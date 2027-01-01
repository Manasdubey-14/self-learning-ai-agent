import unittest
from unittest.mock import Mock, patch

from app import agent, executor, response


class DocumentQuestionAnsweringTests(unittest.TestCase):
    def test_document_plan_short_circuits_without_calling_ollama(self):
        with patch("app.agent.client.chat") as chat:
            plan = agent.plan_task("What does the document say?", has_document=True)

        chat.assert_not_called()
        self.assertEqual(
            plan,
            {"action": "pdf_document", "input": "What does the document say?"},
        )

    def test_uploaded_document_bypasses_planner_and_uses_pdf_tool(self):
        document = {"filename": "resume.pdf", "content": b"%PDF-test"}
        tool_result = {
            "success": True,
            "excerpts": [{"page": 1, "text": "Python and FastAPI."}],
        }

        def pdf_tool(*, question, document):
            self.assertEqual(question, "Which technologies are listed?")
            self.assertEqual(document["filename"], "resume.pdf")
            return tool_result

        with (
            patch("app.executor.plan_task") as planner,
            patch("app.executor.get_tool", return_value=pdf_tool) as get_tool,
            patch(
                "app.executor.generate_document_answer",
                return_value="Python and FastAPI. [Page 1]",
            ) as generate_document_answer,
        ):
            result = executor.execute_task(
                "Which technologies are listed?",
                memory_text="This memory must not be used.",
                document=document,
            )

        planner.assert_not_called()
        get_tool.assert_called_once_with("pdf_document")
        generate_document_answer.assert_called_once_with(
            user_input="Which technologies are listed?",
            tool_result=tool_result,
        )
        self.assertEqual(result["action"], "pdf_document")
        self.assertEqual(result["tool_result"], tool_result)

    def test_document_extraction_failure_is_reported_clearly(self):
        failed_result = {
            "success": False,
            "error": "No readable text was found. This may be a scanned or image-only PDF.",
        }

        with (
            patch("app.executor.get_tool", return_value=lambda **_: failed_result),
            patch("app.executor.generate_document_answer") as generate_document_answer,
        ):
            result = executor.execute_task(
                "Summarize this document.",
                document={"filename": "scan.pdf", "content": b"%PDF-test"},
            )

        generate_document_answer.assert_not_called()
        self.assertFalse(result["success"])
        self.assertIn("No readable text was found", result["final_answer"])

    def test_document_answer_uses_only_excerpts_and_adds_evidence_pages(self):
        captured_prompt = {}

        def fake_chat(**kwargs):
            captured_prompt["text"] = kwargs["messages"][0]["content"]
            return {"message": {"content": "The project uses Python. [Page 2]"}}

        with patch("app.response.client.chat", side_effect=fake_chat):
            answer = response.generate_document_answer(
                "What language does the project use?",
                {"excerpts": [{"page": 2, "text": "The project uses Python."}]},
            )

        self.assertIn("[Page 2]", captured_prompt["text"])
        self.assertNotIn("long-term memory", captured_prompt["text"].lower())
        self.assertIn("Evidence pages: p. 2", answer)

    def test_empty_document_excerpts_do_not_call_the_model(self):
        with patch("app.response.client.chat") as chat:
            answer = response.generate_document_answer("What is this?", {"excerpts": []})

        chat.assert_not_called()
        self.assertIn("no readable excerpts", answer)

    def test_regular_chat_keeps_planner_selected_calculator_and_web_search(self):
        cases = (
            ("calculator", "6 * 7", {"success": True, "result": 42}),
            ("web_search", "current Python release", {"success": True, "results": []}),
        )

        for action, tool_input, tool_result in cases:
            with self.subTest(action=action):
                tool = Mock(return_value=tool_result)
                with (
                    patch(
                        "app.executor.plan_task",
                        return_value={"action": action, "input": tool_input},
                    ),
                    patch("app.executor.get_tool", return_value=tool),
                    patch(
                        "app.executor.generate_final_answer",
                        return_value="normal chat answer",
                    ) as generate_final_answer,
                ):
                    result = executor.execute_task("A regular question", memory_text="memory")

                tool.assert_called_once_with(tool_input)
                generate_final_answer.assert_called_once_with(
                    user_input="A regular question",
                    tool_result=tool_result,
                    memory_text="memory",
                )
                self.assertEqual(result["action"], action)


if __name__ == "__main__":
    unittest.main()
