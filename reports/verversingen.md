# Evaluatie van de verversingsruns

Gemaakt op 2026-12-14 23:04. Archief: 33 hoofdruns, 71 verversingen, 19 inhaalruns. Meetplan en beslisregel: PLAN.md, sectie "Evaluatie van de verversingsruns" (besluit 33).

## 1. Fout per verversingsslot en doeldag

Gepaard per doeluur met de hoofdrun van hetzelfde voorspelmoment; alleen uren waarvan de prijs inmiddels bekend is. `verschil` = MAE verversing min MAE hoofdrun (negatief = verversing beter). Diebold-Mariano eenzijdig (verversing beter), Newey-West-correctie, vanaf 10 dagen.

| slot | dag | n_dagen | n_uren | mae_hoofd | mae_verversing | verschil | verschil_pct | pinball_hoofd | pinball_verversing | dekking_hoofd | dekking_verversing | dm | p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01:00 | 2 | 18 | 432 | 52.96 | 52.05 | -0.91 | -1.7 | 18.92 | 18.61 | 0.766 | 0.752 | -1.12 | 0.132 |
| 01:00 | 3 | 18 | 432 | 67.92 | 69.83 | 1.92 | +2.8 | 23.19 | 23.27 | 0.789 | 0.782 | 2.02 | 0.978 |
| 01:00 | 4 | 18 | 432 | 65.60 | 66.10 | 0.50 | +0.8 | 22.41 | 22.43 | 0.755 | 0.766 | 0.50 | 0.690 |
| 01:00 | 5 | 18 | 432 | 68.08 | 68.12 | 0.04 | +0.1 | 23.27 | 22.56 | 0.836 | 0.852 | 0.03 | 0.512 |
| 01:00 | 6 | 18 | 432 | 73.78 | 71.42 | -2.36 | -3.2 | 23.68 | 22.75 | 0.808 | 0.850 | -0.82 | 0.206 |
| 01:00 | 7 | 18 | 432 | 77.10 | 74.60 | -2.51 | -3.2 | 23.97 | 22.48 | 0.856 | 0.880 | -0.95 | 0.172 |
| 07:00 | 2 | 17 | 408 | 55.47 | 53.72 | -1.75 | -3.2 | 19.68 | 19.37 | 0.752 | 0.730 | -1.29 | 0.098 |
| 07:00 | 3 | 17 | 408 | 70.85 | 74.07 | 3.22 | +4.5 | 23.93 | 24.27 | 0.777 | 0.770 | 2.56 | 0.995 |
| 07:00 | 4 | 17 | 408 | 69.26 | 68.32 | -0.94 | -1.4 | 23.09 | 22.61 | 0.740 | 0.745 | -1.10 | 0.137 |
| 07:00 | 5 | 17 | 408 | 70.20 | 71.08 | 0.89 | +1.3 | 23.80 | 23.35 | 0.826 | 0.846 | 0.44 | 0.670 |
| 07:00 | 6 | 17 | 408 | 71.42 | 70.84 | -0.58 | -0.8 | 23.64 | 23.43 | 0.831 | 0.846 | -0.20 | 0.421 |
| 07:00 | 7 | 17 | 408 | 75.33 | 74.82 | -0.51 | -0.7 | 24.31 | 24.14 | 0.858 | 0.855 | -0.25 | 0.402 |
| 19:00 | 2 | 18 | 432 | 48.20 | 48.86 | 0.66 | +1.4 | 17.84 | 18.08 | 0.789 | 0.766 | 1.86 | 0.968 |
| 19:00 | 3 | 18 | 432 | 68.60 | 68.70 | 0.09 | +0.1 | 23.30 | 23.20 | 0.792 | 0.794 | 0.11 | 0.544 |
| 19:00 | 4 | 18 | 432 | 72.94 | 73.08 | 0.14 | +0.2 | 23.21 | 23.07 | 0.745 | 0.750 | 0.14 | 0.557 |
| 19:00 | 5 | 18 | 432 | 75.44 | 74.74 | -0.70 | -0.9 | 23.67 | 23.29 | 0.808 | 0.810 | -0.42 | 0.339 |
| 19:00 | 6 | 18 | 432 | 77.77 | 75.34 | -2.43 | -3.1 | 23.93 | 23.40 | 0.782 | 0.794 | -1.25 | 0.106 |
| 19:00 | 7 | 18 | 432 | 80.26 | 77.45 | -2.82 | -3.5 | 24.20 | 23.19 | 0.856 | 0.861 | -1.82 | 0.034 |

## 2. Verschuift het advies?

Per doeldag: verschoof het goedkoopste laadblok (3 uur, P50) door de verversing, en was het nieuwe blok achteraf echt goedkoper? `winst_gem` in EUR/MWh (positief = verversing koos beter).

| slot | dag | n_dagen | verschoven | verschoven_en_goedkoper | winst_gem | meerkosten_hoofd | meerkosten_verversing |
|---|---|---|---|---|---|---|---|
| 01:00 | 2 | 18 | 33% | 17% | 0.93 | 7.00 | 6.07 |
| 01:00 | 3 | 18 | 28% | 6% | -0.47 | 6.13 | 6.60 |
| 01:00 | 4 | 18 | 44% | 33% | 0.45 | 2.96 | 2.51 |
| 01:00 | 5 | 18 | 17% | 11% | 2.30 | 7.85 | 5.54 |
| 01:00 | 6 | 18 | 39% | 22% | 1.63 | 5.73 | 4.10 |
| 01:00 | 7 | 18 | 56% | 6% | -4.52 | 6.05 | 10.57 |
| 07:00 | 2 | 17 | 29% | 12% | -0.79 | 7.22 | 8.02 |
| 07:00 | 3 | 17 | 35% | 24% | 0.71 | 6.19 | 5.47 |
| 07:00 | 4 | 17 | 24% | 12% | -0.30 | 2.97 | 3.27 |
| 07:00 | 5 | 17 | 18% | 12% | 2.63 | 7.52 | 4.89 |
| 07:00 | 6 | 17 | 41% | 12% | 0.27 | 6.31 | 6.04 |
| 07:00 | 7 | 17 | 35% | 0% | -8.99 | 4.69 | 13.68 |
| 19:00 | 2 | 18 | 22% | 6% | 0.09 | 4.91 | 4.82 |
| 19:00 | 3 | 18 | 17% | 6% | 0.13 | 6.03 | 5.90 |
| 19:00 | 4 | 18 | 11% | 6% | -0.94 | 5.52 | 6.46 |
| 19:00 | 5 | 18 | 11% | 6% | 1.69 | 8.50 | 6.81 |
| 19:00 | 6 | 18 | 28% | 11% | 1.93 | 5.87 | 3.94 |
| 19:00 | 7 | 18 | 39% | 11% | -3.34 | 7.58 | 10.92 |

## 3. Betrouwbaarheid van de runs

| slot | runs | gelukt | duur_gem_s |
|---|---|---|---|
| 01:00 | 31 | 31 | 220 |
| 07:00 | 18 | 18 | 256 |
| 19:00 | 22 | 22 | 106 |
| hoofd | 33 | 33 | 301 |
| inhaal | 19 | 19 | 0 |
| middag overgeslagen | 1 | 1 | 0 |

## 4. Oordeel volgens de beslisregel

- 01:00: nog 22 dagen te gaan voor de beslisregel (18 van 40); tussenstand MAE -1.7% op dag 2.
- 07:00: nog 23 dagen te gaan voor de beslisregel (17 van 40); tussenstand MAE -3.2% op dag 2.
- 19:00: nog 22 dagen te gaan voor de beslisregel (18 van 40); tussenstand MAE +1.4% op dag 2.

Nog niet gemeten: de verandering in de weersverwachting tussen de uitgiften (punt 5 van het meetplan). Dat komt zodra er genoeg verversingen zijn om een verband te kunnen zien.
