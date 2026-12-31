# Phase 5.5 sourcing screen

Measured JLCPCB part-detail responses on 2026-12-31 UTC in [candidate-stock.csv](candidate-stock.csv). Dates and links per row. Quantities use the Phase 5.4 SMT list with F1 replaced and one C86295 added. C7472904 quantity retains the existing two until placement is confirmed. All 57 MPNs matched with positive stock and available quantity for five boards, including headroom for ten additional C7472904 per board. U8 catalog stock 3,720, available 2,322. Catalog minimum placement and owner SMT API MOQ are distinct fields. No checkout or assembly quote. Manual RT1 excluded.

Estimated USD per board from Phase 5.4 prices with owner F1 and U8 prices and one more capacitor, before additional ESD devices:

    28.0096 - 0.1953 + 0.0867 - 0.2945 + 0.3731 + 0.0176 = 27.9972

At ten extra C7472904 devices × 0.0263, estimate 28.2602 per board or 141.3010 for five. Excludes manual parts, PCB, POFV, assembly, minimums, loss, tax and delivery. Refresh against released placements.

## Superseding review

The initial sourcing scenario above is historical. See [current status](STATUS.md) and [actual placement refresh](reopened-stock.csv). The new ESD positions use C461221.
