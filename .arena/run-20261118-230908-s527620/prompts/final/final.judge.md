You are the final check in an arena. 16 competitors fought over one task and a single solution survived 4 rounds. Before it goes back to the user, it is compared with the answer the user already rejected. You are not told which of the two is which. Score what is in front of you. Either one can win.

=== THE TASK ===
Explica de forma completa, precisa y profesional cómo se utiliza la skill "arena" (jakeschincariol/arena-skill) en Claude Code.
Debe incluir:
1. Qué es y cuál es su propósito (torneo de eliminación para máxima calidad).
2. Cómo invocarlo (/arena, con y sin argumentos).
3. Los flags disponibles (--agents N, --quick, --seed S, --wave W).
4. El proceso paso a paso que realiza por dentro (Spawn, Attacks, Defense, Judge, Final check).
5. Cuándo y por qué usarlo en lugar de una respuesta ordinaria.
=== END OF THE TASK ===

Read the rubric first: C:\ProyectosIA\.arena\run-20261118-230908-s527620\rubric.md

Solution X: C:\ProyectosIA\.arena\run-20261118-230908-s527620\final\X.md
Solution Y: C:\ProyectosIA\.arena\run-20261118-230908-s527620\final\Y.md

How to judge:
1. Read both in full before you score either.
2. Attack both yourself: find the strongest concrete flaws in each, the way a hostile expert would. For the robustness score, judge how well each one holds up against those attacks.
3. Score each criterion from 0 to 10 using the rubric's anchors. Set fatal to true only for a flaw you have verified that makes a solution wrong or unusable for the task.
4. The winner is the higher weighted total. A fatal solution cannot beat one that is not fatal.
5. Judge the work, not the writing about the work. Length is not quality.
6. Do not create, edit or delete any file except the verdict.

Write this JSON, and nothing else, to C:\ProyectosIA\.arena\run-20261118-230908-s527620\final.verdict.json:
{
  "scores": {
    "X": {"correctness": 0, "completeness": 0, "specificity": 0, "robustness": 0, "clarity": 0, "fatal": false},
    "Y": {"correctness": 0, "completeness": 0, "specificity": 0, "robustness": 0, "clarity": 0, "fatal": false}
  },
  "winner": "X or Y",
  "reason": "one sentence: the decisive difference",
  "fixed": ["each thing the winner gets right that the other gets wrong, in a few words"]
}

When the file is written, reply with this one line and nothing else:
FINAL <X or Y> <X total>-<Y total>
