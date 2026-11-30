# Evaluatie van de verversingsruns

Gemaakt op 2026-11-30 07:09. Archief: 18 hoofdruns, 53 verversingen, 19 inhaalruns. Meetplan en beslisregel: PLAN.md, sectie "Evaluatie van de verversingsruns" (besluit 33).

## 1. Fout per verversingsslot en doeldag

Gepaard per doeluur met de hoofdrun van hetzelfde voorspelmoment; alleen uren waarvan de prijs inmiddels bekend is. `verschil` = MAE verversing min MAE hoofdrun (negatief = verversing beter). Diebold-Mariano eenzijdig (verversing beter), Newey-West-correctie, vanaf 10 dagen.

| slot | dag | n_dagen | n_uren | mae_hoofd | mae_verversing | verschil | verschil_pct | pinball_hoofd | pinball_verversing | dekking_hoofd | dekking_verversing | dm | p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 01:00 | 2 | 11 | 264 | 24.63 | 24.76 | 0.13 | +0.5 | 7.94 | 7.89 | 0.898 | 0.879 | 0.22 | 0.587 |
| 01:00 | 3 | 10 | 240 | 28.49 | 30.10 | 1.61 | +5.7 | 10.57 | 10.42 | 0.908 | 0.917 | 1.84 | 0.967 |
| 01:00 | 4 | 9 | 216 | 30.23 | 30.08 | -0.15 | -0.5 | 11.15 | 10.97 | 0.884 | 0.898 |  |  |
| 01:00 | 5 | 8 | 192 | 32.43 | 32.38 | -0.05 | -0.2 | 12.18 | 12.00 | 0.958 | 0.979 |  |  |
| 01:00 | 6 | 7 | 168 | 38.38 | 32.22 | -6.16 | -16.0 | 13.83 | 12.68 | 0.917 | 0.964 |  |  |
| 01:00 | 7 | 6 | 144 | 45.17 | 44.05 | -1.13 | -2.5 | 14.21 | 14.01 | 0.972 | 0.986 |  |  |
| 07:00 | 2 | 10 | 240 | 26.07 | 26.20 | 0.12 | +0.5 | 8.13 | 7.91 | 0.887 | 0.863 | 0.14 | 0.557 |
| 07:00 | 3 | 9 | 216 | 29.65 | 33.31 | 3.66 | +12.3 | 10.56 | 10.49 | 0.898 | 0.917 |  |  |
| 07:00 | 4 | 8 | 192 | 33.59 | 32.43 | -1.16 | -3.5 | 11.19 | 10.74 | 0.870 | 0.891 |  |  |
| 07:00 | 5 | 7 | 168 | 32.48 | 30.24 | -2.24 | -6.9 | 11.88 | 11.62 | 0.952 | 0.988 |  |  |
| 07:00 | 6 | 6 | 144 | 25.77 | 24.61 | -1.16 | -4.5 | 12.06 | 11.97 | 1.000 | 1.000 |  |  |
| 07:00 | 7 | 5 | 120 | 32.77 | 28.89 | -3.88 | -11.8 | 13.40 | 13.57 | 1.000 | 1.000 |  |  |
| 19:00 | 2 | 12 | 288 | 23.55 | 24.30 | 0.75 | +3.2 | 7.70 | 7.75 | 0.906 | 0.889 | 1.50 | 0.933 |
| 19:00 | 3 | 11 | 264 | 27.68 | 28.95 | 1.27 | +4.6 | 10.80 | 10.77 | 0.917 | 0.924 | 1.45 | 0.927 |
| 19:00 | 4 | 10 | 240 | 32.42 | 31.06 | -1.36 | -4.2 | 11.30 | 11.01 | 0.896 | 0.917 | -2.66 | 0.004 |
| 19:00 | 5 | 9 | 216 | 39.07 | 36.90 | -2.18 | -5.6 | 12.81 | 12.81 | 0.931 | 0.935 |  |  |
| 19:00 | 6 | 8 | 192 | 45.66 | 41.59 | -4.07 | -8.9 | 14.40 | 14.14 | 0.870 | 0.875 |  |  |
| 19:00 | 7 | 7 | 168 | 46.99 | 48.31 | 1.32 | +2.8 | 14.14 | 14.33 | 0.976 | 0.976 |  |  |

## 2. Verschuift het advies?

Per doeldag: verschoof het goedkoopste laadblok (3 uur, P50) door de verversing, en was het nieuwe blok achteraf echt goedkoper? `winst_gem` in EUR/MWh (positief = verversing koos beter).

| slot | dag | n_dagen | verschoven | verschoven_en_goedkoper | winst_gem | meerkosten_hoofd | meerkosten_verversing |
|---|---|---|---|---|---|---|---|
| 01:00 | 2 | 11 | 27% | 9% | -2.39 | 6.41 | 8.80 |
| 01:00 | 3 | 10 | 50% | 10% | -0.85 | 6.65 | 7.50 |
| 01:00 | 4 | 9 | 44% | 33% | 0.27 | 3.91 | 3.64 |
| 01:00 | 5 | 8 | 12% | 0% | -0.18 | 7.42 | 7.60 |
| 01:00 | 6 | 7 | 57% | 29% | -1.73 | 2.01 | 3.74 |
| 01:00 | 7 | 6 | 67% | 0% | -5.94 | 5.69 | 11.63 |
| 07:00 | 2 | 10 | 30% | 10% | -2.39 | 6.73 | 9.13 |
| 07:00 | 3 | 9 | 56% | 33% | -1.83 | 6.82 | 8.64 |
| 07:00 | 4 | 8 | 25% | 12% | -0.05 | 4.05 | 4.09 |
| 07:00 | 5 | 7 | 29% | 14% | 1.05 | 6.58 | 5.53 |
| 07:00 | 6 | 6 | 67% | 17% | -4.38 | 3.04 | 7.42 |
| 07:00 | 7 | 5 | 20% | 0% | -6.12 | 0.99 | 7.11 |
| 19:00 | 2 | 12 | 33% | 8% | 0.13 | 6.34 | 6.20 |
| 19:00 | 3 | 11 | 27% | 9% | 0.22 | 5.86 | 5.64 |
| 19:00 | 4 | 10 | 10% | 0% | -2.25 | 5.44 | 7.70 |
| 19:00 | 5 | 9 | 11% | 0% | -0.16 | 7.94 | 8.10 |
| 19:00 | 6 | 8 | 25% | 12% | 0.16 | 2.42 | 2.26 |
| 19:00 | 7 | 7 | 14% | 0% | -0.33 | 9.10 | 9.42 |

## 3. Betrouwbaarheid van de runs

| slot | runs | gelukt | duur_gem_s |
|---|---|---|---|
| 01:00 | 25 | 25 | 215 |
| 07:00 | 11 | 11 | 406 |
| 19:00 | 17 | 17 | 126 |
| hoofd | 18 | 18 | 273 |
| inhaal | 19 | 19 | 0 |
| middag overgeslagen | 1 | 1 | 0 |

## 4. Oordeel volgens de beslisregel

- 01:00: nog 29 dagen te gaan voor de beslisregel (11 van 40); tussenstand MAE +0.5% op dag 2.
- 07:00: nog 30 dagen te gaan voor de beslisregel (10 van 40); tussenstand MAE +0.5% op dag 2.
- 19:00: nog 28 dagen te gaan voor de beslisregel (12 van 40); tussenstand MAE +3.2% op dag 2.

Nog niet gemeten: de verandering in de weersverwachting tussen de uitgiften (punt 5 van het meetplan). Dat komt zodra er genoeg verversingen zijn om een verband te kunnen zien.
