
import json

from llm.model import llm
from prompts.answer_prompt import ANSWER_PROMPT


def generate_answer(question, sql, results):

    prompt = ANSWER_PROMPT.format(
        question=question,
        sql=sql,
        results=json.dumps(
            results,
            indent=2,
            default=str
        )
    )

    response = llm.invoke(prompt)

    content = response.content

    if isinstance(content, list):
        answer = "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
        )
    else:
        answer = str(content)

    return answer.strip()
