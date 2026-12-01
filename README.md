# HY489 Team Project — Track 2: A research extract you would sign off

Ομαδικό project για το μάθημα **ΗΥ489 Health Data Management** (Τμήμα Επιστήμης Υπολογιστών, Πανεπιστήμιο Κρήτης), ακαδημαϊκό έτος 2026-27.

## Ομάδα

| Μέλος | ΑΜ | Ρόλος |
|---|---|---|
| Δημοσθένης Ρετσίδης | csd5000 | WP1 · Request & yardstick |
| Οδυσσέας Περδικάκης | csd4989 | WP2 · Release |
| Βασίλης Μπέλλος | csd4961 | WP3 · Attacks & output rule |

## Περίληψη

Μια ερευνητική ομάδα πανεπιστημίου ζητά από το νοσοκομείο δεδομένα σε επίπεδο ασθενή για να απαντήσει την ερώτηση:

> **Είναι ο έλεγχος της αρτηριακής πίεσης στους υπερτασικούς ασθενείς χειρότερος στις μικρότερες πόλεις της Κρήτης (Ρέθυμνο, Άγιος Νικόλαος, Σητεία, Ιεράπετρα) από ό,τι στις δύο μεγάλες (Ηράκλειο, Χανιά), ανά ηλικιακή ομάδα και φύλο;**

Η ομάδα μας παίζει τον ρόλο των data custodians του νοσοκομείου. Τα βήματα είναι:

1. Γράφουμε και βαθμολογούμε το αίτημα με τα **Five Safes** και κρατάμε μόνο τις στήλες που χρειάζεται η ανάλυση.
2. Τρέχουμε την ανάλυση των ερευνητών στα αρχικά δεδομένα. Αυτό είναι το *yardstick*, το μέτρο σύγκρισης.
3. Φτιάχνουμε τουλάχιστον τρεις υποψήφιες εκδόσεις των δεδομένων με γενίκευση και suppression (k-anonymity, l-diversity).
4. Επιτιθέμεθα σε κάθε έκδοση με linkage, homogeneity και differencing attacks.
5. Για κάθε έκδοση μετράμε **κίνδυνο** (τι μαθαίνει ένας επιτιθέμενος) και **χρησιμότητα** (πόσο αλλάζει η απάντηση των ερευνητών).
6. Προτείνουμε μια έκδοση και συνοδεύουμε την απόφαση με το ρυθμιστικό πακέτο R1–R4 (GDPR, EHDS, MDR / AI Act).

Όλη η δουλειά γίνεται στα **συνθετικά** δεδομένα του Lab 1 (1.174 ασθενείς, Synthea) από το [repository του μαθήματος](https://github.com/kon0925/hy489). Δεν χρησιμοποιούνται πραγματικά δεδομένα ασθενών.

## Περιεχόμενα του repository

| Αρχείο / φάκελος | Περιεχόμενο | Κατάσταση |
|---|---|---|
| `PLAN.md` | Πλάνο μίας σελίδας: ερώτηση, ρόλοι, υποψήφιες εκδόσεις, χρονοδιάγραμμα | ✅ |
| `README.md` | Αυτό το αρχείο | ✅ |
| `common.py` | Κοινοί ορισμοί για όλη την ομάδα: πού βρίσκονται τα δεδομένα, πληθυσμός, έκβαση, ομάδες πόλεων, ηλικιακές ομάδες, keyed ψευδώνυμο | ✅ |
| `request.md` | Το αίτημα των ερευνητών, η βαθμολόγηση με τα Five Safes, οι όροι και η ελαχιστοποίηση στηλών (WP1) | ✅ |
| `request/score_request.py` | Βαθμολογεί το αίτημα με το rubric του Week 10, πριν και μετά τους όρους (WP1) | ✅ |
| `analysis/build_extract.py` | Φτιάχνει το ελαχιστοποιημένο αρχείο ανάλυσης από τα αρχικά δεδομένα (WP1) | ✅ |
| `analysis/yardstick.py` | Η ανάλυση των ερευνητών, που τρέχει σε οποιοδήποτε αρχείο ή release (WP1) | ✅ |
| `analysis/utility.py` | Πίνακας utility: πόσο μετακινεί κάθε release την απάντηση (WP1) | ✅ |
| `requirements.txt` | Οι βιβλιοθήκες Python που χρειάζονται | ✅ |
| `release/` | Οι υποψήφιες εκδόσεις και το log μετασχηματισμών κάθε μίας (WP2) | ✅ |
| `attacks/` | Εξωτερικό μητρώο, επιθέσεις, output rule και cumulative release register (WP3) | ⏳ |
| `outputs/` | Όλοι οι πίνακες και τα γραφήματα του report | ⏳ |
| `REPORT.md` | Η τελική αναφορά, με την απόφαση και το πακέτο R1–R4 | ⏳ |
| `CONTRIBUTIONS.md` | Ποιος έκανε τι και ποια εργαλεία χρησιμοποιήθηκαν, μαζί με AI assistants. Υπογράφεται από όλους | ⏳ |
| `slides.pdf` | Οι διαφάνειες της παρουσίασης | ⏳ |

## Αναπαραγωγή

Στόχος είναι κάθε αριθμός του report να αναπαράγεται σε λιγότερο από 10 λεπτά από καθαρό clone.

**1. Τα δεδομένα.** Τα δεδομένα δεν αντιγράφονται σε αυτό το repo. Κάνε clone το [repository του μαθήματος](https://github.com/kon0925/hy489) σε έναν φάκελο `hy489` που να βρίσκεται ένα, δύο ή τρία επίπεδα πάνω από αυτό το repo, π.χ.:

```
HY489/
├── hy489/                     ← clone του μαθήματος
└── project_2_teamD/
    └── HY489_Project_A_research_extract_you_would_sign_off/   ← αυτό το repo
```

Εναλλακτικά, όρισε τη μεταβλητή περιβάλλοντος `HY489_COURSE_REPO` στον φάκελο του clone.

**2. Βιβλιοθήκες.** Python 3.10 ή νεότερη και `pip install -r requirements.txt`.

**3. WP1, από τη ρίζα του repo:**

```
python analysis/build_extract.py     # → outputs/extract_minimised.csv, extract_custodian.csv, extract_flow.csv
python analysis/yardstick.py         # → outputs/yardstick_extract_minimised.md / .json
python request/score_request.py      # → outputs/request_score.md
python analysis/utility.py release/<αρχεία>.csv   # → outputs/utility_table.md / .csv
```

**4. WP2:**

```
python release/build_releases.py     # → release/R-*.csv, release/logs/, release/custodian/, outputs/wp2_*.md
python analysis/utility.py release/R-k5.csv release/R-k10.csv release/R-k5-l2.csv release/R-k5-town.csv
```

Λεπτομέρειες στο `release/README.md`.

**Όλα μαζί:** `python run_all.py` τρέχει όλα τα παραπάνω με τη σειρά, χωρίς ορίσματα (δουλεύει και με το κουμπί Run του VS Code). Το `analysis/utility.py` χωρίς ορίσματα παίρνει μόνο του όλα τα `release/R-*.csv`.

*Τα βήματα για το WP3 θα προστεθούν.*

## Προθεσμίες

- PLAN.md: 20/11/2026
- Παράδοση: 13/12/2026
- Παρουσίαση: 14 ή 16/12/2026
