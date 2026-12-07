"""FP-Growth frequent itemsets and association rules for job skill baskets."""

from __future__ import annotations

import math

import pandas as pd
from mlxtend.frequent_patterns import association_rules, fpgrowth
from mlxtend.preprocessing import TransactionEncoder


def mine_associations(pairs: pd.DataFrame, min_support: float = 0.02, max_len: int = 3, min_confidence: float = 0.5, min_lift: float = 1.0) -> dict[str, pd.DataFrame | dict]:
    if not (0 < min_support <= 1 and 0 <= min_confidence <= 1 and min_lift >= 0 and max_len >= 2):
        raise ValueError("Invalid FP-Growth or rule thresholds.")
    transactions = pairs.groupby("job_id")["normalized_skill"].agg(lambda values: sorted(set(values))).tolist()
    n_jobs = len(transactions)
    if not n_jobs:
        raise ValueError("No non-empty job skill transactions are available.")
    encoder = TransactionEncoder()
    matrix = encoder.fit(transactions).transform(transactions)
    basket = pd.DataFrame(matrix, columns=encoder.columns_)
    itemsets = fpgrowth(basket, min_support=min_support, use_colnames=True, max_len=max_len)
    if itemsets.empty:
        itemsets = pd.DataFrame(columns=["support", "itemsets", "support_count"])
        rules = pd.DataFrame(columns=["antecedents", "consequents", "support", "support_count", "confidence", "lift", "leverage", "conviction"])
        pairs_out = pd.DataFrame(columns=["skill_a", "skill_b", "support_count", "support", "lift"])
    else:
        raw_itemsets = itemsets.copy()
        itemsets["support_count"] = (itemsets["support"] * n_jobs).round().astype(int)
        itemsets["itemset"] = itemsets["itemsets"].map(lambda values: " | ".join(sorted(values)))
        itemsets["length"] = itemsets["itemsets"].map(len)
        itemsets = itemsets[["itemset", "length", "support", "support_count"]].sort_values(["length", "support_count", "itemset"], ascending=[True, False, True]).reset_index(drop=True)
        raw_rules = association_rules(raw_itemsets, metric="confidence", min_threshold=min_confidence)
        raw_rules = raw_rules.loc[raw_rules["lift"].ge(min_lift)].copy()
        def count_items(values: frozenset[str]) -> int:
            return sum(1 for txn in transactions if values.issubset(txn))
        if raw_rules.empty:
            rules = pd.DataFrame(columns=["antecedents", "consequents", "support", "support_count", "confidence", "lift", "leverage", "conviction"])
        else:
            raw_rules["antecedent_items"] = raw_rules["antecedents"].map(lambda values: " | ".join(sorted(values)))
            raw_rules["consequent_items"] = raw_rules["consequents"].map(lambda values: " | ".join(sorted(values)))
            raw_rules["support_count"] = raw_rules.apply(lambda row: count_items(row["antecedents"] | row["consequents"]), axis=1)
            rules = raw_rules[["antecedent_items", "consequent_items", "support", "support_count", "confidence", "lift", "leverage", "conviction"]].rename(columns={"antecedent_items": "antecedents", "consequent_items": "consequents"})
            rules = rules.sort_values(["lift", "support_count", "confidence"], ascending=[False, False, False]).reset_index(drop=True)
        itemset_support = {frozenset(v): float(s) for v, s in zip(raw_itemsets["itemsets"], raw_itemsets["support"])}
        singleton_support = {next(iter(k)): v for k, v in itemset_support.items() if len(k) == 1}
        pairs_rows = []
        for values, support in zip(raw_itemsets["itemsets"], raw_itemsets["support"]):
            if len(values) == 2:
                a, b = sorted(values)
                lift = float(support / (singleton_support[a] * singleton_support[b])) if singleton_support[a] and singleton_support[b] else float("nan")
                pairs_rows.append({"skill_a": a, "skill_b": b, "support_count": int(round(float(support) * n_jobs)), "support": float(support), "lift": lift})
        pairs_out = pd.DataFrame(pairs_rows).sort_values(["support_count", "lift"], ascending=[False, False]).reset_index(drop=True) if pairs_rows else pd.DataFrame(columns=["skill_a", "skill_b", "support_count", "support", "lift"])
    config = {"eligible_transactions": n_jobs, "min_support": min_support, "min_support_count": int(math.ceil(min_support * n_jobs)), "max_len": max_len, "min_confidence": min_confidence, "min_lift": min_lift, "frequent_itemset_count": int(len(itemsets)), "association_rule_count": int(len(rules))}
    return {"itemsets": itemsets, "rules": rules, "cooccurrence_pairs": pairs_out, "config": config}

