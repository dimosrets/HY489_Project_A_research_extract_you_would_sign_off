# HY489 Team Project — Track 2: A research extract you would sign off

Ομαδικό project για το μάθημα **ΗΥ489 Health Data Management** (Τμήμα Επιστήμης Υπολογιστών, Πανεπιστήμιο Κρήτης), ακαδημαϊκό έτος 2026-27.
## Github Link

https://github.com/dimosrets/HY489_Project_A_research_extract_you_would_sign_off.git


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
| `attacks/` | Εξωτερικό μητρώο, επιθέσεις, output rule και cumulative release register (WP3) | ✅ |
| `outputs/` | Όλοι οι πίνακες του report: WP1 (`extract_*`, `yardstick_*`, `request_score`, `utility_table`), WP2 (`wp2_*`), WP3 (`wp3_*`) | ✅ |
| `run_all.py` | Τρέχει όλο το project με τη σωστή σειρά (WP1 → WP2 → WP3) | ✅ |
| `R1_governance.md` | R1: οι έξι παράγραφοι governance (WP3) | ✅ |
| `R2_ehds.md`, `regulatory/r2_label.py` | R2: περιγραφή κατά EHDS Άρθρο 77, label κατά Άρθρο 78 πριν και μετά την προστασία, permit κατά Άρθρο 53 (WP2). Οι αριθμοί βγαίνουν με το `catalogue.py` του Week 11 | ✅ |
| `R3_mdr_ai_act.md`, `regulatory/r3_classify.py` | R3: MDR Rule 11, AI Act Άρθρο 6, EHDS Άρθρο 53(1)(f), Annex IV (WP1). Η κατάταξη τρέχει με τα decision trees του Week 12 | ✅ |
| `R4_policy.md` | R4: αξιολόγηση μιας πραγματικής πολιτικής πρόσβασης, των Scientific Use Files της ΕΛΣΤΑΤ (κοινό) | ✅ |
| `REPORT.md` | Η τελική αναφορά: σχεδιασμός, υλοποίηση, αποτελέσματα και όρια, απόφαση, πακέτο R1–R4 | ✅ |
| `CONTRIBUTIONS.md` | Ποιος έκανε τι και ποια εργαλεία χρησιμοποιήθηκαν, μαζί με AI assistants. Υπογράφεται από όλους | 🟡 (θέλει υπογραφές) |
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

**3. Όλα μαζί (προτείνεται):**

```
python run_all.py
```

Τρέχει όλα τα βήματα παρακάτω με τη σειρά, σε περίπου 2 δευτερόλεπτα. Δουλεύει και με το κουμπί Run του VS Code. Σταματά στο πρώτο βήμα που αποτυγχάνει.

**4. Ή βήμα-βήμα, από τη ρίζα του repo:**

*WP1 · Αίτημα και yardstick*
```
python analysis/build_extract.py     # → outputs/extract_minimised.csv, extract_custodian.csv, extract_flow.csv
python request/score_request.py      # → outputs/request_score.md
python analysis/yardstick.py         # → outputs/yardstick_extract_minimised.md / .json
```

*WP2 · Υποψήφιες εκδόσεις* (λεπτομέρειες στο `release/README.md`)
```
python release/build_releases.py     # → release/R-*.csv, release/logs/, release/custodian/, outputs/wp2_*.md
python analysis/utility.py           # → outputs/utility_table.md / .csv (χωρίς ορίσματα παίρνει όλα τα release/R-*.csv)
```

*WP3 · Επιθέσεις, output rule, register* (λεπτομέρειες στο `attacks/README.md`)
```
python attacks/run_wp3.py            # όλα τα παρακάτω με τη σειρά
python attacks/external_register.py  # → attacks/data/, outputs/wp3_register_summary.md
python attacks/linkage.py            # → outputs/wp3_linkage.md / .csv
python attacks/homogeneity.py        # → outputs/wp3_homogeneity.md / .csv
python attacks/differencing.py       # → outputs/wp3_differencing.md
python attacks/output_rule.py        # → outputs/wp3_output_rule.md
python attacks/release_register.py   # → attacks/register/, outputs/wp3_release_register.md
python attacks/risk_table.py         # → outputs/wp3_risk_utility.md / .csv
```

*R3 · Κατάταξη MDR / AI Act*
```
python regulatory/r3_classify.py     # → outputs/r3_classification.md
python regulatory/r2_label.py        # → outputs/r2_entry.md, r2_label.md / .csv
```

## Απόφαση

Προτείνουμε την έκδοση **R-k10** (ηλικία 18–59 / 60+, φύλο, ομάδα πόλεων), με τους όρους της `request.md` (Β2), και κάθε μεταγενέστερη έξοδο μέσω του output rule και του cumulative register. Αν οι ερευνητές χρειάζονται τις τέσσερις ηλικιακές ομάδες, η ανάλυση γίνεται σε TRE του νοσοκομείου και όχι με νέο release. Η αιτιολόγηση είναι στο `outputs/wp3_risk_utility.md`.

## Σημείωση για τα αρχεία του custodian

Το repo περιέχει και αρχεία που σε πραγματικό σενάριο **δεν θα έβγαιναν ποτέ από το νοσοκομείο**:
- `outputs/extract_custodian.csv`
- `release/custodian/`
- `release/logs/`
- `attacks/data/register_truth.csv`
- `attacks/register/`
- `attacks/results/`

Είναι εδώ μόνο επειδή τα δεδομένα είναι συνθετικά και πρέπει να αναπαράγεται η βαθμολόγηση των επιθέσεων. Για τον ίδιο λόγο το κλειδί του ψευδωνύμου στο `common.py` είναι κλειδί ανάπτυξης.

## Προθεσμίες

- PLAN.md: 20/11/2026
- Παράδοση: 13/12/2026
- Παρουσίαση: 14 ή 16/12/2026
