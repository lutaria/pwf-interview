# Conduct the interview

## Start from the decision

Identify the outcome, who benefits, and a concrete example of success. Read what is already available, including project constraints and earlier answers. Resolve factual questions from reliable evidence. Let the user decide priorities, tolerable losses, scope and material tradeoffs. Continue independent investigation while a choice is pending when the host supports it.

Start in **interview** mode unless the user requests **batch** or the current plan already records a preference. “Ask all the questions at once” switches to batch. “Ask me one question at a time” switches back. Recognize equivalent requests in the user's language. Carry answers, evidence, and open choices across the switch. Record the switch once in the PWF checkpoint. Never restart the task solely to change pace.

## Choose the next question

1. Find the unresolved choice with the greatest effect on the result or dependencies. Usually clarify the primary user and outcome before comparing solutions. Skip any question the evidence settles.
2. Explain the consequence in one or two sentences. Use an example that would come out differently under the competing interpretations. If there is no real difference, choose a sensible implementation detail and move on.
3. In interview mode ask **one** answerable question, then wait. Give two or three genuine options when useful. Put a justified recommendation first, explain its cost, and allow a different answer. Use free text for unknown facts or goals. Use the client's question UI if available and suitable, otherwise ask in chat.
4. In batch mode, finish available research first. Group independent decisions into one numbered message. Make it easy to answer by number. Postpone questions whose options depend on an earlier answer.
5. Reconcile each reply with every open choice. One answer can settle several. Follow up only on what still affects the plan. Keep a decision open when the answer is missing, skipped or unclear. Mark an item deferred only on the user's direction. When a decision changes, revise affected design, evidence checks and next step without discarding unrelated agreements.

For example, a user requests a report “by morning”. The job currently finishes at 07:45 on a normal day. If failures can delay it, ask “At 08:00, should readers get the last complete report with its date, or wait for today's data?” A dependable deadline and a freshness guarantee lead to different designs. A prompt about cron syntax would miss that decision.

## Know when to stop

When every consequential question is answered or explicitly deferred, check whether a person who missed the conversation could carry out and validate the work. If a gap remains, ask about that gap. Otherwise go straight to review, even on the first turn. If the user asks to pause, save the next decision and stop. Never invent extra questions to fill a quota.

At a planning checkpoint, keep the current phase open while waiting for input. A hook reminder to continue does not supply the missing answer. If a project has extra approval or attestation requirements, follow its existing PWF procedure and report blockers.
