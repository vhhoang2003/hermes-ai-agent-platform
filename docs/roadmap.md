# Roadmap (planned - none of this exists yet)
1. Structured failure reports from tools so the router can drive automatic fallback.
2. Fuzz/property tests for the gateway policy and a live-backend integration test on a throwaway profile.
3. Close the hash TOCTOU (execute from a hash-verified private copy); authenticated, rotated audit log.
4. Gate `uia-bridge.ps1 invoke` behind the same policy.
5. Replace the title allowlist with a stronger window/process binding.
6. Run the 12 un-executed hardware skills once Yosys/OpenSTA/SymbiYosys are installed; run the cocotb test.
7. Controlled benchmark of OmniRoute fallback latency and cost per task.
