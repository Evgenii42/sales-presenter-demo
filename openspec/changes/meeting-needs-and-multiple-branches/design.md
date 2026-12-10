# Meeting state and traversal

The saved presentation stays separate from a private meeting. Needs, extra preferences and branch selections are stored in sessionStorage under workspace + meeting UUID. Reload restores the request while keeping the existing opening-slide behavior. New meetings/other workspaces do not inherit it. No needs or addresses are published to GitHub or the client state channel.

A pure DAG planner visits selected branches in choice order up to their nearest common convergence, then continues once. It blocks on an unanswered nested fork, filters invisible choice nodes and recalculates from saved choices, so Back does not consume a mutable queue. Authored graphs remain the authority for links; editing/reindexing graph nodes does not rebuild the website. Single selection and explicit diagram navigation continue to work. Previewing a specific answer while editing has an explicit single-answer preview path.

Visible manager copy is evaluated after editor overrides: whitespace-only guidance is hidden, the whole cue card collapses if both cue and action are blank. The editor keeps these fields available. Empty Needs retains its menu button; relevant branch controls remain available. Confirmed needs are chips on all stages, not repeated empty forms. Multiple transport modes can be saved through checkbox chips in the private modal.
