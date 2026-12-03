# Analysis plan (written before the final runs)

Date written: 2026-12-02. This file is committed before any test-set run, so the commit date proves it was fixed in advance.

## Data
- Benchmark v2: 45 tasks, frozen after the fixes to t31, t12, t29, t32, t43.
- Dev set: 15 tasks (3 per type). Test set: 30 tasks. Split in analysis/audit/tasks_audit.csv, fixed seed.
- Prompts and the answer extractor are built on the dev set only. The test set is never used for tuning.

## Systems
- Arm A (same model, framework effect): LangGraph, CrewAI, AutoGen, same model, same prompt.
- Arm B (vendor-native, if run): reported separately, never ranked against Arm A.
- Conditions: baseline, ARW; old prompt and prompt v2 (PROMPT_VERSION=v2).
- 10 repeats per task, fresh state every repeat.

## Primary outcome
- Pass rate per task, scored by the frozen checker (Eq. 1).
- Unit of analysis: the task, not the run.

## Primary comparisons (fixed in advance)
1. ARW vs baseline, per framework, test set only.
2. Prompt v2 vs old prompt, per framework, test set only.

## Method
- Paired difference in per-task pass rate.
- Bootstrap 95% CI (10,000 resamples) and sign-flip test, seed 12345.
- Holm correction across frameworks within each comparison.
- Effect sizes in percentage points with intervals. No claim of "best" unless the CI of the difference excludes 0.

## Secondary (labelled exploratory)
- Old scoring rule vs Eq. 1.
- Per task type results.
- Yes/no tasks (t06, t07, t27) reported separately because chance is 50%.
- Tasks that state the answer in the instruction (t13, t39, t41, t43 to t47) reported separately.
- Retry attribution: runs with arw_retries > 0, how many then passed, how many used fallback.

## Power
- With 45 tasks, power to detect a true +5 pp effect is about 40 to 50%, and +10 pp about 80 to 90%. With 30 test tasks it is lower. Non-significant results are reported as inconclusive, not as "no effect".

## Rules
- No run is dropped after seeing its result. Crashes and timeouts count as failures.
- All variants tried are reported, not only the best one.
- Any change to this plan after the first test run is listed with its date and reason.

## Logging rules (added 2026-12-02, before any test run)
- Logs for each prompt version go in separate folders (old / v2).
- Every repeat starts from fresh state. Each log records session ID, repeat number, full trace (all tool calls and outputs), model name, and package versions.
- Runs made with the August environment are not mixed with runs made with the current requirements.txt.

## Amendment (2026-12-02, before any test run)
- Compute: one run takes about 2.5 min on the local laptop, so 10 repeats per task is not feasible. Final test runs use 3 repeats per task; the dev set uses 2.
- Timeout: 180 s per run, identical for every system and prompt. A timeout counts as a failure and is also reported separately (status: timeout in the log).
- Dev runs are stored outside logs/ and are never pooled with baseline or test runs.
- Dev results are used only to find broken behaviour in prompt v2, not for significance tests.

## Amendment 2 (2026-12-04, before any test run)
- Benchmark v2 is the git tag benchmark-v2. It changes t31 (expected PK05X9), t12, t13, t29, t32, t39, t40, t41, t42, t43, t44, t45, t46, t47. t40 and t42 use the word_count_keyword checker. The old scoring stays available as mode legacy.
- Run order: conditions are interleaved task by task (not all baseline, then all ARW), on one machine with other apps closed. time_taken is logged for every run, and timeouts are written as stub logs with status timeout.
- Logs also store temperature and seed.
- The analysis of tasks that state the answer in the instruction applies only to benchmark v1 logs, because v2 removed those answers.
- Exploration disclosure: the benchmark-v1 log analyses (retry attribution, multiverse, aggregation check) used all 45 tasks, including tasks that are in the test set. No prompt or extractor was tuned on them, and none of these analyses uses benchmark-v2 test runs.
- Still to be added in a further amendment before any test run: number of repeats and the temperature decision, which prompts run on the test set, the pre-registered comparison of the technique, and the power figures for 30 test tasks.
