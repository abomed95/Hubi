"""Hybrid classifier: interpretable rules + TF-IDF (character n-grams) + logistic regression.

* ML part: char_wb 2-5 n-grams + word 1-2 n-grams + the binary rule features,
  multinomial logistic regression, probabilities calibrated (sigmoid) with
  folds grouped by template so calibration does not leak.
* Rule part: ``features.rule_score``.
* Final risk = blend of P(scam) and the rule score, with a few hard floors
  for patterns that are almost always scams (credential request + link...).

If scikit-learn is missing, Hubi falls back to rules only (degraded mode).
"""
from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .features import FEATURE_NAMES, Features, extract, rule_score
from .normalize import normalize

log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = Path(os.environ.get("HUBI_MODEL_PATH", ROOT / "models" / "hubi_model.joblib"))
MODEL_VERSION = 11  # bump whenever features change: forces a retrain

SCAM_CATEGORIES = ["mobile_money_fraud", "fake_prize", "fake_job", "impersonation", "pin_otp_theft",
                   "fake_delivery", "fake_charity"]
LEGIT = "legit"

THRESH_HIGH = 0.70
THRESH_MEDIUM = 0.40
ML_WEIGHT = 0.6
TRANSACTION_CAP = 0.30

try:  # optional heavy deps
    import joblib
    from scipy.sparse import csr_matrix, hstack
    from sklearn.calibration import CalibratedClassifierCV
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GroupKFold

    HAS_SKLEARN = True
except ImportError:  # pragma: no cover - exercised only without sklearn
    HAS_SKLEARN = False


@dataclass
class Prediction:
    risk: float
    level: str                     # high / medium / low
    category: str                  # best scam category, or "legit"
    p_scam_ml: float | None
    rule_score: float
    probs: dict = field(default_factory=dict)
    mode: str = "hybrid"           # hybrid / rules_only / ml_only


def level_from_risk(risk: float) -> str:
    if risk >= THRESH_HIGH:
        return "high"
    if risk >= THRESH_MEDIUM:
        return "medium"
    return "low"


def rule_category(f: Features) -> str:
    """Category guess from rule features alone."""
    fl = f.flags
    scores = {
        "pin_otp_theft": 2.0 * fl["credential_request"],
        "mobile_money_fraud": 1.5 * fl["mobile_money_error"] + 2.0 * fl["release_fee"],
        "fake_prize": 1.5 * fl["prize"] + 0.5 * fl["advance_fee"],
        "fake_job": 1.5 * fl["job_offer"],
        "impersonation": 1.5 * fl["institution_threat"] + 1.0 * fl["account_threat"] + 0.5 * fl["brand_lookalike"]
        + 0.5 * fl["institution_mention"],
        "fake_delivery": 1.5 * fl["delivery"],
        "fake_charity": 1.5 * fl["charity"],
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "impersonation"


def _feature_matrix(feats: list[Features]):
    arr = np.array([[f.flags[n] for n in FEATURE_NAMES] for f in feats], dtype=float)
    return csr_matrix(arr * 2.0)


class HubiClassifier:
    def __init__(self) -> None:
        self.char_vec = None
        self.word_vec = None
        self.model = None
        self.classes_: list[str] = []
        self.version = MODEL_VERSION

    # ----------------------------------------------------------------- training
    def _X(self, skeletons: list[str], feats: list[Features], fit: bool = False):
        if fit:
            self.char_vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2,
                                            sublinear_tf=True, max_features=60000)
            self.word_vec = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), min_df=2,
                                            sublinear_tf=True, token_pattern=r"(?u)\b\w+\b",
                                            max_features=30000)
            A = self.char_vec.fit_transform(skeletons)
            B = self.word_vec.fit_transform(skeletons)
        else:
            A = self.char_vec.transform(skeletons)
            B = self.word_vec.transform(skeletons)
        return hstack([A, B, _feature_matrix(feats)]).tocsr()

    def fit(self, texts: list[str], labels: list[str], groups: list[str]) -> "HubiClassifier":
        if not HAS_SKLEARN:
            raise RuntimeError("scikit-learn absent: mode règles uniquement")
        norms = [normalize(t) for t in texts]
        feats = [extract(n) for n in norms]
        X = self._X([n.skeleton for n in norms], feats, fit=True)
        y = np.array(labels)
        try:  # scikit-learn >= 1.10 renames C (inverse regularisation) to alpha = 1/C
            base = LogisticRegression(alpha=0.25, max_iter=3000, class_weight="balanced")
        except TypeError:
            base = LogisticRegression(C=4.0, max_iter=3000, class_weight="balanced")
        n_groups = len(set(groups))
        n_splits = max(2, min(3, n_groups // 10))
        cv = list(GroupKFold(n_splits=n_splits).split(X, y, groups))
        self.model = CalibratedClassifierCV(base, method="sigmoid", cv=cv)
        self.model.fit(X, y)
        self.classes_ = list(self.model.classes_)
        return self

    def predict_proba(self, texts: list[str]) -> list[dict]:
        norms = [normalize(t) for t in texts]
        feats = [extract(n) for n in norms]
        X = self._X([n.skeleton for n in norms], feats)
        P = self.model.predict_proba(X)
        return [dict(zip(self.classes_, map(float, row))) for row in P]

    def save(self, path: Path = MODEL_PATH) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(self, path)

    @staticmethod
    def load(path: Path = MODEL_PATH) -> "HubiClassifier | None":
        if not HAS_SKLEARN or not path.exists():
            return None
        try:
            obj = joblib.load(path)
            if getattr(obj, "version", None) != MODEL_VERSION:
                return None
            return obj
        except Exception as exc:  # corrupted / incompatible pickle -> retrain
            log.warning("modèle illisible (%s), ré-entraînement", exc)
            return None


def combine(p_scam: float | None, rscore: float, f: Features, mode: str = "hybrid") -> float:
    if mode == "rules_only" or p_scam is None:
        risk = rscore
    elif mode == "ml_only":
        return p_scam
    else:
        risk = ML_WEIGHT * p_scam + (1 - ML_WEIGHT) * rscore
        # strong agreement or very strong single signal
        risk = max(risk, min(p_scam, rscore) + 0.15 if min(p_scam, rscore) > 0.5 else risk)
    fl = f.flags
    floors = []
    if fl["credential_request"] and (fl["has_url"] or fl["phone_number"] or fl["urgency"]):
        floors.append(0.80)
    if fl["brand_lookalike"]:
        floors.append(0.72)
    if fl["credential_request"]:
        floors.append(0.60)
    if fl["obfuscation"] and (fl["has_url"] or fl["credential_mention"] or fl["prize"]):
        floors.append(0.70)
    if fl["prize"] and fl["advance_fee"]:
        floors.append(0.72)
    if fl["release_fee"]:
        floors.append(0.72)
    if floors:
        risk = max(risk, max(floors))
    # A plain transaction notice (amount + receipt/balance wording, no link, no request, no threat...)
    # is capped below the "medium" threshold: the ML part over-reacts to "phone number + amount".
    if fl["transaction_notice"] and not floors:
        risk = min(risk, TRANSACTION_CAP)
    return float(max(0.0, min(1.0, risk)))


class Engine:
    """Lazy-loaded singleton used by the pipeline."""

    _instance: "Engine | None" = None

    def __init__(self, clf: "HubiClassifier | None") -> None:
        self.clf = clf

    @classmethod
    def get(cls) -> "Engine":
        if cls._instance is None:
            cls._instance = cls(load_or_train())
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        cls._instance = None

    def predict(self, text: str, mode: str = "hybrid") -> tuple[Prediction, Features]:
        norm = normalize(text)
        f = extract(norm)
        rscore = rule_score(f)
        probs: dict = {}
        p_scam = None
        if self.clf is not None and mode != "rules_only":
            probs = self.clf.predict_proba([text])[0]
            p_scam = 1.0 - probs.get(LEGIT, 0.0)
        else:
            mode = "rules_only"
        risk = combine(p_scam, rscore, f, mode)
        level = level_from_risk(risk)
        if level == "low":
            category = LEGIT
        elif probs and p_scam is not None and p_scam >= 0.35:
            category = max(SCAM_CATEGORIES, key=lambda c: probs.get(c, 0.0))
        else:
            category = rule_category(f)
        return Prediction(risk=round(risk, 3), level=level, category=category,
                          p_scam_ml=None if p_scam is None else round(p_scam, 3),
                          rule_score=round(rscore, 3), probs=probs, mode=mode), f


def train_default() -> "HubiClassifier":
    from synthetic.build_corpus import load_corpus

    rows = load_corpus()
    clf = HubiClassifier().fit([r["text"] for r in rows], [r["label"] for r in rows],
                               [r["template_id"] for r in rows])
    return clf


def load_or_train() -> "HubiClassifier | None":
    if not HAS_SKLEARN:
        log.warning("scikit-learn absent : Hubi fonctionne en mode règles uniquement")
        return None
    clf = HubiClassifier.load()
    if clf is None:
        log.info("Entraînement du modèle sur le corpus SYNTHÉTIQUE (quelques secondes)...")
        clf = train_default()
        try:
            clf.save()
        except OSError as exc:  # read-only FS: keep in memory
            log.warning("impossible d'enregistrer le modèle : %s", exc)
    return clf
