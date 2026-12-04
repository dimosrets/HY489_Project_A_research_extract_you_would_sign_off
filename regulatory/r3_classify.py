#!/usr/bin/env python3
"""R3 · Classify what this project produces with the course's own decision trees.

    python regulatory/r3_classify.py

Runs MDR Annex VIII Rule 11 and AI Act Article 6 exactly as they are written in
lectures/week12/classify.py (imported, not copied) over three things:

  1. the release itself (R-k10), a dataset
  2. the researchers' analysis on it, a population-level logistic regression
  3. a model the researchers might train on the release to flag individual
     patients whose blood pressure is likely to be uncontrolled, so that a
     nurse calls them first (what would follow if they trained a model)

The answers to the tree's questions are our judgements, written out below so
that anybody can disagree with an answer rather than only with the result.

Writes outputs/r3_classification.md. Teaching artefact, not a regulatory
classification: a real one is made by the manufacturer and defended to a
notified body.
"""

from __future__ import annotations

import importlib.util
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common as C  # noqa: E402


def load_week12():
    path = os.path.join(C.course_repo(), "lectures", "week12", "classify.py")
    spec = importlib.util.spec_from_file_location("week12_classify", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# The same keys as the SYSTEMS of lectures/week12/classify.py.
OURS = [
    dict(name="R-k10 release (the dataset)",
         blurb="188 rows: age band, sex, town group, controlled yes/no",
         medical_purpose=False, informs_decision=False, diagnostic_or_therapeutic=False,
         harm="none", monitors_physiology=False, vital_params=False, immediate_danger=False,
         annex1_product=False, annex3_use=None, in_house=False, safety_component=False,
         why={
             "medical_purpose": "a table of past measurements is not software or an instrument "
                                "intended for a medical purpose for an individual patient (MDR Art. 2(1))",
             "annex1_product": "a dataset is not a product covered by the MDR, so Art. 6(1) cannot apply",
             "annex3_use": "a research dataset is not one of the Annex III uses",
         }),
    dict(name="Researchers' analysis",
         blurb="logistic regression: odds ratio of control, small vs large towns",
         medical_purpose=False, informs_decision=False, diagnostic_or_therapeutic=False,
         harm="none", monitors_physiology=False, vital_params=False, immediate_danger=False,
         annex1_product=False, annex3_use=None, in_house=False, safety_component=False,
         why={
             "medical_purpose": "it answers a question about populations (towns, age bands), "
                                "no output concerns an individual patient; epidemiological "
                                "research is not a medical purpose under Art. 2(1)",
             "annex1_product": "not a device, so not an Annex I product",
             "annex3_use": "not an Annex III use; and AI Act Art. 2(6) excludes systems put "
                           "into service for the sole purpose of scientific research",
         }),
    dict(name="Model trained on the release",
         blurb="scores each hypertensive patient, nurse calls the highest first",
         medical_purpose=True, informs_decision=True, diagnostic_or_therapeutic=False,
         harm="none", monitors_physiology=False, vital_params=False, immediate_danger=False,
         annex1_product=True, annex3_use=None, in_house=False, safety_component=False,
         why={
             "medical_purpose": "it produces an output about an individual patient, to manage "
                                "their hypertension: that is a medical purpose",
             "diagnostic_or_therapeutic": "our judgement, as for the course's readmission model: "
                                          "ordering follow-up calls is not itself a diagnostic or "
                                          "therapeutic decision. Arguable: if the intended purpose "
                                          "said 'to decide who needs treatment intensified', the "
                                          "answer is yes, class IIa, notified body, high risk",
             "harm": "a missed call delays follow-up; it does not by itself cause serious deterioration",
             "annex1_product": "software with a medical purpose is a device, an Annex I product",
         }),
    dict(name="Same model, purpose reworded",
         blurb="scores each patient 'to decide whose treatment should be intensified'",
         medical_purpose=True, informs_decision=True, diagnostic_or_therapeutic=True,
         harm="none", monitors_physiology=False, vital_params=False, immediate_danger=False,
         annex1_product=True, annex3_use=None, in_house=False, safety_component=False,
         why={
             "diagnostic_or_therapeutic": "the same code, but the intended purpose now names a "
                                          "therapeutic decision: Rule 11 sends it to class IIa",
             "harm": "a wrong score delays a change of treatment; not death or irreversible "
                     "deterioration, so IIa and not IIb or III",
         }),
]


# ----------------------------------------------------------------------
# how good would that model be? (Annex IV element 5, measured on R-k10)
# ----------------------------------------------------------------------
def auc(scores, y):
    pos = [s for s, t in zip(scores, y) if t == 1]
    neg = [s for s, t in zip(scores, y) if t == 0]
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def model_on_release():
    import numpy as np
    import pandas as pd
    sys.path.insert(0, os.path.join(C.ROOT, "analysis"))
    from yardstick import logistic
    path = os.path.join(C.ROOT, "release", "R-k10.csv")
    if not os.path.exists(path):
        return None
    d = pd.read_csv(path, dtype=str)
    y = d["controlled"].astype(int).to_numpy()
    X = pd.get_dummies(d[["age_band", "sex", "town_group"]], drop_first=True).astype(float)
    X.insert(0, "intercept", 1.0)
    names = list(X.columns)
    Xn = X.to_numpy()
    fit = logistic(y.astype(float), Xn, names)
    beta = np.array([fit[n][0] for n in names])
    in_sample = auc(list(Xn @ beta), list(y))
    # 5-fold cross-validation, fixed seed
    rng = np.random.default_rng(489)
    folds = np.array_split(rng.permutation(len(y)), 5)
    scores = np.zeros(len(y))
    for f in folds:
        tr = np.setdiff1d(np.arange(len(y)), f)
        ft = logistic(y[tr].astype(float), Xn[tr], names)
        scores[f] = Xn[f] @ np.array([ft[n][0] for n in names])
    return {"n": len(y), "features": names[1:], "auc_in_sample": in_sample,
            "auc_cv": auc(list(scores), list(y)), "distinct_scores": len(set(np.round(Xn @ beta, 9)))}


def main():
    W = load_week12()
    out = ["# R3 · Classification with the Week 12 decision trees", "",
           "Generated by `regulatory/r3_classify.py` using `lectures/week12/classify.py` (Rule 11 "
           "and AI Act Art. 6 as written there). The answers to each question are our judgements; "
           "the reasons are printed under each one. Teaching artefact, not a regulatory classification.", "",
           "| system | MDR class | notified body | AI Act | route | applies from |",
           "|---|---|---|---|---|---|"]
    details = []
    for s in OURS:
        trace = []
        cls = W.rule11(s, trace)
        tier, route, date = W.ai_act(s, cls, trace)
        out.append("| %s | %s | %s | %s | %s | %s |"
                   % (s["name"], cls, W.yn(W.notified_body(cls)), tier, route, date))
        details += ["", "## %s" % s["name"], "", "_%s_" % s["blurb"], ""]
        details += ["- %s **%s**" % (q, a) if a else "- %s" % q for q, a in trace]
        details += ["", "Why we answered as we did:", ""]
        details += ["- `%s`: %s" % kv for kv in s["why"].items()]
    m = model_on_release()
    if m:
        details += ["", "## If a model were trained on R-k10 (Annex IV element 5, measured)", "",
                    "Logistic regression on the release's own columns (%s), n = %d."
                    % (", ".join(m["features"]), m["n"]), "",
                    "| measure | value |", "|---|---|",
                    "| AUC, in sample | %.3f |" % m["auc_in_sample"],
                    "| AUC, 5-fold cross-validated | %.3f |" % m["auc_cv"],
                    "| distinct scores it can give | %d |" % m["distinct_scores"], "",
                    "The release can only tell apart %d kinds of patient (age band x sex x town "
                    "group), so the model gives every patient one of %d scores. Its discrimination is "
                    "modest, and it comes only from age, sex and town, which the nurse already knows "
                    "without any model. Nothing clinical is left in the release to learn from: no "
                    "readings, no treatment, no history. As a training set for a clinical model it is "
                    "close to useless, and that is a consequence of the protection, not a flaw in it."
                    % (m["distinct_scores"], m["distinct_scores"])]
    text = "\n".join(out + details) + "\n"
    os.makedirs(C.OUTPUTS, exist_ok=True)
    with open(os.path.join(C.OUTPUTS, "r3_classification.md"), "w", encoding="utf-8") as fh:
        fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
