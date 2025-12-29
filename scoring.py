from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Dict, List, Tuple
from .config import settings

TRUTH_PENALTY = {
    "incorrect": 1.0,
    "misleading": 0.6,
    "outdated": 0.4,
    "unverifiable": 0.2,
    "correct": 0.0,
}

def clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))

def compute_influence(views: int, followers: int = 0, likes: int = 0, shares: int = 0, comments: int = 0) -> float:
    views = max(0, views)
    followers = max(0, followers)
    engagement = (likes + shares + comments) / max(1, views)
    return math.log10(views + 1) + 0.35 * math.log10(followers + 1) + 2.5 * engagement

def time_bucket(epoch_seconds: int) -> int:
    b = settings.time_bucket_seconds
    return epoch_seconds - (epoch_seconds % b)

@dataclass
class GapComponents:
    truth_penalty: float
    harm_weight: float
    belief_mass: float
    growth_rate: float
    reach_factor: float

def gap_score(components: GapComponents) -> float:
    # defensive clamps
    tp = clamp(components.truth_penalty, 0.0, 1.5)
    hw = clamp(components.harm_weight, 0.0, 3.0)
    bm = max(0.0, components.belief_mass)
    gr = clamp(components.growth_rate, -0.9, 20.0)
    rf = clamp(components.reach_factor, 0.5, 5.0)
    return tp * hw * bm * (1.0 + gr) * rf
