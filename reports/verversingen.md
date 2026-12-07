# Evaluatie van de verversingsruns

Gemaakt op 2026-12-07 07:06. Archief: 25 hoofdruns, 70 verversingen, 19 inhaalruns. Meetplan en beslisregel: PLAN.md, sectie "Evaluatie van de verversingsruns" (besluit 33).

## 1. Fout per verversingsslot en doeldag

Gepaard per doeluur met de hoofdrun van hetzelfde voorspelmoment; alleen uren waarvan de prijs inmiddels bekend is. `verschil` = MAE verversing min MAE hoofdrun (negatief = verversing beter). Diebold-Mariano eenzijdig (verversing beter), Newey-West-correctie, vanaf 10 dagen.

| slot | dag | n_dagen | n_uren | mae_hoofd | mae_verversing | verschil | verschil_pct | pinball_hoofd | pinball_verversing | dekking_hoofd | dekking_verversing | dm | p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01:00 | 2 | 17 | 408 | 53.50 | 53.02 | -0.49 | -0.9 | 19.58 | 19.25 | 0.752 | 0.738 | -0.66 | 0.256 |
| 01:00 | 3 | 16 | 384 | 71.53 | 73.13 | 1.61 | +2.2 | 24.81 | 24.80 | 0.771 | 0.771 | 1.94 | 0.974 |
| 01:00 | 4 | 15 | 360 | 72.80 | 73.75 | 0.95 | +1.3 | 24.83 | 24.83 | 0.711 | 0.719 | 0.88 | 0.812 |
| 01:00 | 5 | 15 | 360 | 78.82 | 79.52 | 0.70 | +0.9 | 25.59 | 24.82 | 0.803 | 0.822 | 0.36 | 0.641 |
| 01:00 | 6 | 14 | 336 | 87.08 | 81.29 | -5.79 | -6.7 | 26.85 | 25.49 | 0.765 | 0.827 | -2.09 | 0.018 |
| 01:00 | 7 | 13 | 312 | 95.54 | 90.75 | -4.80 | -5.0 | 28.72 | 26.72 | 0.811 | 0.833 | -1.69 | 0.045 |
| 07:00 | 2 | 16 | 384 | 56.21 | 55.58 | -0.63 | -1.1 | 20.43 | 20.03 | 0.737 | 0.714 | -0.68 | 0.249 |
| 07:00 | 3 | 15 | 360 | 75.09 | 78.13 | 3.04 | +4.1 | 25.75 | 26.05 | 0.756 | 0.756 | 2.26 | 0.988 |
| 07:00 | 4 | 14 | 336 | 77.76 | 77.37 | -0.39 | -0.5 | 25.83 | 25.18 | 0.690 | 0.693 | -0.42 | 0.336 |
| 07:00 | 5 | 14 | 336 | 82.16 | 83.29 | 1.13 | +1.4 | 26.40 | 25.91 | 0.789 | 0.812 | 0.44 | 0.669 |
| 07:00 | 6 | 13 | 312 | 85.01 | 83.52 | -1.49 | -1.7 | 27.04 | 26.75 | 0.792 | 0.821 | -0.37 | 0.356 |
| 07:00 | 7 | 12 | 288 | 94.57 | 93.71 | -0.86 | -0.9 | 29.59 | 29.35 | 0.809 | 0.806 | -0.34 | 0.367 |
| 19:00 | 2 | 18 | 432 | 48.20 | 48.86 | 0.66 | +1.4 | 17.84 | 18.08 | 0.789 | 0.766 | 1.86 | 0.968 |
| 19:00 | 3 | 18 | 432 | 68.60 | 68.70 | 0.09 | +0.1 | 23.30 | 23.20 | 0.792 | 0.794 | 0.11 | 0.544 |
| 19:00 | 4 | 17 | 408 | 73.28 | 73.43 | 0.15 | +0.2 | 23.95 | 23.80 | 0.735 | 0.740 | 0.14 | 0.557 |
| 19:00 | 5 | 16 | 384 | 79.66 | 78.83 | -0.82 | -1.0 | 25.11 | 24.69 | 0.797 | 0.797 | -0.45 | 0.328 |
| 19:00 | 6 | 15 | 360 | 87.72 | 83.24 | -4.47 | -5.1 | 26.29 | 25.41 | 0.750 | 0.783 | -2.39 | 0.008 |
| 19:00 | 7 | 14 | 336 | 92.85 | 91.12 | -1.73 | -1.9 | 27.65 | 26.49 | 0.824 | 0.821 | -1.12 | 0.131 |

## 2. Verschuift het advies?

Per doeldag: verschoof het goedkoopste laadblok (3 uur, P50) door de verversing, en was het nieuwe blok achteraf echt goedkoper? `winst_gem` in EUR/MWh (positief = verversing koos beter).

| slot | dag | n_dagen | verschoven | verschoven_en_goedkoper | winst_gem | meerkosten_hoofd | meerkosten_verversing |
|---|---|---|---|---|---|---|---|
| 01:00 | 2 | 17 | 29% | 12% | -1.50 | 4.87 | 6.38 |
| 01:00 | 3 | 16 | 31% | 6% | -0.53 | 6.90 | 7.43 |
| 01:00 | 4 | 15 | 40% | 33% | 0.81 | 3.39 | 2.58 |
| 01:00 | 5 | 15 | 20% | 13% | 2.76 | 9.39 | 6.63 |
| 01:00 | 6 | 14 | 43% | 21% | -0.94 | 4.08 | 5.02 |
| 01:00 | 7 | 13 | 69% | 8% | -0.91 | 8.09 | 9.00 |
| 07:00 | 2 | 16 | 25% | 6% | -3.54 | 4.98 | 8.52 |
| 07:00 | 3 | 15 | 40% | 27% | 0.81 | 7.01 | 6.20 |
| 07:00 | 4 | 14 | 21% | 7% | -0.42 | 3.43 | 3.85 |
| 07:00 | 5 | 14 | 21% | 14% | 3.19 | 9.11 | 5.92 |
| 07:00 | 6 | 13 | 38% | 8% | -2.34 | 4.72 | 7.06 |
| 07:00 | 7 | 12 | 33% | 0% | -3.34 | 6.33 | 9.67 |
| 19:00 | 2 | 18 | 22% | 6% | 0.09 | 4.91 | 4.82 |
| 19:00 | 3 | 18 | 17% | 6% | 0.13 | 6.03 | 5.90 |
| 19:00 | 4 | 17 | 12% | 6% | -1.00 | 5.80 | 6.80 |
| 19:00 | 5 | 16 | 12% | 6% | 1.90 | 9.56 | 7.66 |
| 19:00 | 6 | 15 | 20% | 7% | -0.19 | 4.17 | 4.35 |
| 19:00 | 7 | 14 | 43% | 7% | -4.42 | 9.62 | 14.03 |

## 3. Betrouwbaarheid van de runs

| slot | runs | gelukt | duur_gem_s |
|---|---|---|---|
| 01:00 | 31 | 31 | 220 |
| 07:00 | 17 | 17 | 270 |
| 19:00 | 22 | 22 | 106 |
| hoofd | 25 | 25 | 330 |
| inhaal | 19 | 19 | 0 |
| middag overgeslagen | 1 | 1 | 0 |

## 4. Oordeel volgens de beslisregel

- 01:00: nog 23 dagen te gaan voor de beslisregel (17 van 40); tussenstand MAE -0.9% op dag 2.
- 07:00: nog 24 dagen te gaan voor de beslisregel (16 van 40); tussenstand MAE -1.1% op dag 2.
- 19:00: nog 22 dagen te gaan voor de beslisregel (18 van 40); tussenstand MAE +1.4% op dag 2.

Nog niet gemeten: de verandering in de weersverwachting tussen de uitgiften (punt 5 van het meetplan). Dat komt zodra er genoeg verversingen zijn om een verband te kunnen zien.
