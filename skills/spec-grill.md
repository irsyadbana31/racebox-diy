# Skill: Spec Grill (`spec-grill`) [Stub]

Load before starting a new board revision, subsystem, or feature.

## Protocol (Grill -> Spec -> Tickets)
1. **Grill:** Ask up to 5 sharp questions covering power budget, mechanical envelope, connector/antenna constraints, and firmware interface. Do not assume unstated limits.
2. **Spec:** Freeze decisions in `docs/<YYYY-MM-DD>-<topic>-spec.md` and update `hardware/interface-contract.json` (mark unmeasured values `TBD`).
3. **Tickets:** Split into atomic, verifiable tickets (1 ticket = 1 bay or 1 subsystem + explicit pass gate).
4. **Handoff:** Do not open EasyEDA write tools until the spec and contract diff are approved by owner.
