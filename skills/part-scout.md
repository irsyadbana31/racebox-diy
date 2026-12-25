# Skill: Part Scout (`part-scout`)

Load when selecting or substituting components (LCSC / JLCPCB PCBA).

## Cheap-First Filtering Protocol (0-token pre-filter)
1. **Filter deterministically first:** Save candidate LCSC/JLCPCB CSV or JSON and run:
   `python3 hardware/part_scout.py <candidates.csv> --min-stock 100 --package <pkg> [--basic-only] --top 3`
2. **Pass only the top 2–3 finalists** to the reasoning model in a compact table with: MPN, LCSC code, JLCPCB tier, stock, unit price, key electrical margin (voltage/current/SRF), and datasheet URL/page.
3. **Hard rules:** Never invent LCSC codes, stock, or prices. Never silently substitute a DNP/hand-solder part with a wrong-value stocked part.
4. **Verify pinout** against the manufacturer datasheet before touching EasyEDA.
