# Levels and onboarding

## Greybox before production

Sketch the spawn, first goal, main route, alternate route, checkpoint, and recovery path. Place landmarks at decision points and check line of sight from the player's actual camera angle. Walk the path in both directions. Verify that a player who falls, leaves, or chooses the wrong path can recover without losing unrelated progress.

For each encounter or boss phase, specify the cue, choice, response window, outcome, and fallback. Define the purpose of the challenge, the expected input on target devices, and a fairness criterion. Keep transition and reward states explicit so engineering can test interruptions and repeated completion.

## Observe the first session

Define meaningful onboarding milestones such as noticing the route, making the first choice, and completing the first loop. Compare the number of players reaching each stage to find where observation or instrumentation should focus. Keep step completion and return retention as separate metrics. [Onboarding](https://create.roblox.com/docs/production/game-design/onboarding) · [Retention](https://create.roblox.com/docs/production/analytics/retention)

Give unfamiliar players a goal without explaining the solution. Record unaided completion, first wrong turn, retries, and where they ask for help. Use observation to test hypotheses about confusion or motivation. If a playtest exposes a route problem, revise the greybox and repeat the same task before approving decoration.
