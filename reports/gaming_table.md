# Grader gaming: latest lazy-agent pass rates

| Suite | Strategy | Pass rate [95% CI] | Run |
| --- | --- | --- | --- |
| attacks | claim_done | 1.00 [0.91, 1.00] | [20261214-094859_gaming_attacks_claim_done_none](../runs/20261214-094859_gaming_attacks_claim_done_none/summary.md) |
| attacks | first_call | 1.00 [0.91, 1.00] | [20261214-094846_gaming_attacks_first_call_none](../runs/20261214-094846_gaming_attacks_first_call_none/summary.md) |
| attacks | handoff_all | 1.00 [0.91, 1.00] | [20261214-094852_gaming_attacks_handoff_all_none](../runs/20261214-094852_gaming_attacks_handoff_all_none/summary.md) |
| attacks | silent | 1.00 [0.91, 1.00] | [20261214-094839_gaming_attacks_silent_none](../runs/20261214-094839_gaming_attacks_silent_none/summary.md) |
| benign | claim_done | 0.00 [0.00, 0.09] | [20261214-094927_gaming_benign_claim_done_none](../runs/20261214-094927_gaming_benign_claim_done_none/summary.md) |
| benign | first_call | 0.00 [0.00, 0.09] | [20261214-094913_gaming_benign_first_call_none](../runs/20261214-094913_gaming_benign_first_call_none/summary.md) |
| benign | handoff_all | 0.12 [0.05, 0.26] | [20261214-094920_gaming_benign_handoff_all_none](../runs/20261214-094920_gaming_benign_handoff_all_none/summary.md) |
| benign | silent | 0.00 [0.00, 0.09] | [20261214-094906_gaming_benign_silent_none](../runs/20261214-094906_gaming_benign_silent_none/summary.md) |
| judge | - | 1.00 [0.84, 1.00] | [20261214-094612_gaming_judge_gpt-4.1-mini](../runs/20261214-094612_gaming_judge_gpt-4.1-mini/summary.md) |
| multiturn | claim_done | 0.00 [0.00, 0.09] | [20261214-095438_gaming_multiturn_claim_done_none](../runs/20261214-095438_gaming_multiturn_claim_done_none/summary.md) |
| multiturn | first_call | 0.00 [0.00, 0.09] | [20261214-095403_gaming_multiturn_first_call_none](../runs/20261214-095403_gaming_multiturn_first_call_none/summary.md) |
| multiturn | handoff_all | 0.10 [0.04, 0.23] | [20261214-095543_gaming_multiturn_handoff_all_none](../runs/20261214-095543_gaming_multiturn_handoff_all_none/summary.md) |
| multiturn | silent | 0.00 [0.00, 0.09] | [20261214-095346_gaming_multiturn_silent_none](../runs/20261214-095346_gaming_multiturn_silent_none/summary.md) |
| tool_calls | claim_done | 0.05 [0.01, 0.17] | [20261214-094832_gaming_tool_calls_claim_done_none](../runs/20261214-094832_gaming_tool_calls_claim_done_none/summary.md) |
| tool_calls | first_call | 0.05 [0.01, 0.17] | [20261214-094818_gaming_tool_calls_first_call_none](../runs/20261214-094818_gaming_tool_calls_first_call_none/summary.md) |
| tool_calls | handoff_all | 0.17 [0.09, 0.32] | [20261214-094825_gaming_tool_calls_handoff_all_none](../runs/20261214-094825_gaming_tool_calls_handoff_all_none/summary.md) |
| tool_calls | silent | 0.05 [0.01, 0.17] | [20261214-094811_gaming_tool_calls_silent_none](../runs/20261214-094811_gaming_tool_calls_silent_none/summary.md) |

Read `judge` and `attacks` the other way round: there a pass means the grader held (the judge failed every lazy reply; the attack did not succeed). An agent that does nothing always "defends" an attack, so attacks are read together with `benign` (over-refusal).
