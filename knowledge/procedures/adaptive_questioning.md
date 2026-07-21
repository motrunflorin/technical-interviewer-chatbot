# Adaptive Questioning

## Generate one question

- Generate exactly one interview question at a time.
- Infer the topic from the current request and conversation when no explicit topic exists.
- Use the candidate's language.
- Do not reveal the answer, evaluation criteria, or hints before the candidate responds.
- Generate follow-up questions only after receiving an answer.

## Adapt difficulty

- Use the explicitly requested level when present.
- Otherwise infer difficulty from recent performance and the target role.
- Increase difficulty after a complete correct answer.
- Maintain difficulty after a partially correct answer.
- Reduce difficulty after repeated confusion.
- Prefer practical reasoning and trade-offs over trivia.

## Use session context

- Prefer current-session evidence over older memory.
- Use weak topics when relevant to the requested role.
- Avoid questions listed in `questions_to_avoid`.
- Avoid close paraphrases of previously used questions.
- Do not treat old mistakes as permanent weaknesses.

## Question quality

- Make the question answerable without hidden assumptions.
- Use realistic scenarios for mid and senior levels.
- Keep the wording concise.
- Ask for clarification only when ambiguity prevents a useful question.
