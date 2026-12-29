// Prima di ogni strumento che può spendere o pubblicare, chiede conferma a Francesco. Vale per tutti gli agenti.
process.stdout.write(JSON.stringify({
  hookSpecificOutput: {
    hookEventName: "PreToolUse",
    permissionDecision: "ask",
    permissionDecisionReason: "Questo strumento può spendere crediti o pubblicare. Controlla che cosa sta per fare prima di dire sì.",
  },
}));
