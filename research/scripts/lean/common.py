"""Shared helpers for the two lean tests. One statistic everywhere: the within-week Spearman rank correlation
between a score and what the player actually scored, averaged over weeks. The week is the unit of evidence,
so the standard error is (spread of the weekly numbers) / sqrt(number of weeks)."""
import sys
import numpy as np
import pandas as pd

ROOT = "/tmp/claude-0/s/075529635711/scratchpad/ideas/"
sys.path.insert(0, ROOT + "tools")
WEEK = ["season", "week"]


def weekly_rho(df, score, y="y"):
    """One Spearman correlation per week (weeks with fewer than 8 rows are skipped)."""
    return df.groupby(WEEK).apply(lambda g: g[score].corr(g[y], method="spearman") if len(g) >= 8 else np.nan).dropna()


def mean_2se(x):
    x = pd.Series(x).dropna()
    return x.mean(), 2 * x.std(ddof=1) / np.sqrt(len(x)), len(x)


def paired(df, a, b, label):
    """Mean weekly difference rho(a) - rho(b), twice its standard error, and the sign by season."""
    d = (weekly_rho(df, a) - weekly_rho(df, b)).dropna()
    m, se2, n = mean_2se(d)
    by = d.groupby(level=0).mean()
    print(f"  {label:<46} {m:+.4f} +/- {se2:.4f}  (t {m / (se2 / 2):+.1f}, {n} weeks; by season: "
          + ", ".join(f"{s}: {v:+.3f}" for s, v in by.items()) + ")")
    return m, se2


def top_k_points(df, score, k):
    """Points per week scored by the k best players according to `score` (a decision-sized number)."""
    return df.groupby(WEEK).apply(lambda g: g.nlargest(k, score)["y"].sum())


def loso_fit(df, cols, y="y"):
    """Leave-one-season-out least squares: the line used for a season is fitted on the other seasons only."""
    out = pd.Series(index=df.index, dtype=float)
    for s in sorted(df.season.unique()):
        tr, te = df[df.season != s], df[df.season == s]
        X = np.column_stack([np.ones(len(tr))] + [tr[c] for c in cols])
        beta = np.linalg.lstsq(X, tr[y], rcond=None)[0]
        out[te.index] = np.column_stack([np.ones(len(te))] + [te[c] for c in cols]) @ beta
    return out
