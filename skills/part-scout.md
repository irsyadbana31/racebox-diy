# Skill: Part Scout (`part-scout`) [Stub]

Load when selecting or substituting components (LCSC / JLCPCB PCBA).

## Cheap-First Filtering Protocol
1. **Filter deterministically first:** Screen candidates by package, voltage/current/SRF rating, Basic vs Extended JLCPCB fee, and live stock (`>= 100` pcs) before deep reasoning.
2. **Shortlist to 2–3 finalists** in a compact table with: MPN, LCSC code, JLCPCB tier, stock, key electrical margin, and datasheet URL/page.
3. **Hard rules:** Never invent LCSC codes, stock, or prices. Never silently substitute a DNP/hand-solder part with a wrong-value stocked part.
4. **Verify pinout** against the manufacturer datasheet before touching EasyEDA.
