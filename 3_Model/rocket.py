"""Shared code for Kaggle card K07: smooth model, trees, Gaussian process and neural network.

Every model sees only sales from before the year it forecasts. What it may know about the forecast
year: the calendar, school holidays, Kiel Week, the list of open days (on Kaggle: test.csv) and the
weather of the day before (team rule). `same_day=True` adds the observed weather of the day itself.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from dateutil.easter import easter

URL = "https://raw.githubusercontent.com/opencampus-sh/intro-to-data-science-and-ml/main/data/bakery/"
PREP = Path(__file__).resolve().parents[1] / "0_DataPreparation"
GROUPS = {1: "Bread", 2: "Rolls", 3: "Croissants", 4: "Confectionery", 5: "Cakes", 6: "Seasonal bread"}
# Days with a known occasion (fixed dates, and days counted from Easter Sunday), chosen from the calendar
FIXED = {"12-22", "12-23", "12-24", "12-27", "12-28", "12-29", "12-30", "12-31", "01-02", "01-03",
         "04-30", "05-02", "10-02", "10-03", "10-04", "10-31"}
EASTER = {-48, -47, -4, -3, -1, 0, 1, 2, 38, 39, 40, 48, 49, 50, 51}


def load_sales():
    s = pd.read_csv(URL + "umsatzdaten_gekuerzt.csv", parse_dates=["Datum"])
    assert len(s) == 9334 and not s.duplicated(["Datum", "Warengruppe"]).any()
    return s.sort_values(["Datum", "Warengruppe"]).reset_index(drop=True)


def special(d):
    """Name of a special day ('12-31', 'E-2'), '' for a normal day."""
    e = (d - pd.to_datetime([easter(y) for y in d.dt.year])).dt.days
    k = d.dt.strftime("%m-%d")
    return e.map(lambda v: f"E{v:+d}").where(e.isin(EASTER), k.where(k.isin(FIXED), ""))


def features(rows, cutoff):
    """One table of features for all models. `cutoff` = last day with known sales."""
    d, day = rows.Datum, pd.Timedelta(days=1)
    f = pd.DataFrame({"g": rows.Warengruppe, "wd": d.dt.dayofweek, "doy": d.dt.dayofyear, "special": special(d)}, index=rows.index)
    f["ago"] = ((cutoff - d).dt.days // 365).clip(lower=0)  # 0 = last 12 months and the forecast year
    f["kiwo"] = d.isin(pd.read_csv(URL + "kiwo.csv", parse_dates=["Datum"]).Datum).astype(float)
    open_days = set(d)
    f["closed_before"] = (~(d - day).isin(open_days) & (d > d.min())).astype(float)
    f["closed_after"] = (~(d + day).isin(open_days) & (d < d.max())).astype(float)
    sh = pd.read_csv(PREP / "school-holidays-sh.csv", parse_dates=["start", "end"])
    for n in ("summer", "autumn", "easter", "christmas"):
        f["school_" + n] = 0.0
        for _, h in sh[sh.name == n].iterrows():
            f.loc[d.between(h.start, h.end), "school_" + n] = 1.0
    f["xmas"] = (pd.to_datetime(d.dt.year.where(d.dt.month > 6, d.dt.year - 1).astype(str) + "-12-24") - d).dt.days.clip(-15, 70)
    w = pd.read_csv(PREP / "weather_features_imputed.csv", parse_dates=["Datum"]).set_index("Datum").reindex(d)
    for new, old in {"temp": "temp_prev_day", "anom": "temp_anomaly_prev_day", "cloud": "cloud_prev_day", "wind": "wind_prev_day"}.items():
        f[new] = w[old].to_numpy(float)
    f["wet"] = (1 - w["wx_dry"]).to_numpy(float)
    o = pd.read_csv(PREP / "dwd_kiel_holtenau_daily.csv", parse_dates=["Datum"]).set_index("Datum")
    o = o.interpolate(limit_direction="both").reindex(d)
    f["temp0"], f["sun0"], f["rain0"] = o.TMK.to_numpy(float), o.SDK.to_numpy(float), np.log1p(o.RSK.to_numpy(float))
    normal = 9.5 - 8.3 * np.cos(2 * np.pi * (f.doy - 25) / 365.25)  # rough yearly temperature curve, no sales used
    f["anom0"] = f.temp0 - normal
    assert f.notna().all().all()
    return f


WEATHER, SAME_DAY = ["anom", "cloud", "wind", "wet"], ["anom0", "sun0", "rain0"]
EXTRA = ["kiwo", "closed_before", "closed_after", "school_summer", "school_autumn", "school_easter", "school_christmas"]


def waves(doy, n):
    t = 2 * np.pi * doy / 365.25
    return np.column_stack([f(k * t) for k in range(1, n + 1) for f in (np.sin, np.cos)])


# ---------------------------------------------------------------- 1. smooth model (ridge regression)
def smooth(F, y, G, extra=EXTRA, weather=(), n_waves=6, shrink=0.3):
    """Per group: log turnover = level + weekday + smooth season + special days. Returns the forecast for G,
    the fit for F and the level of every training row relative to the last 12 months (all in logs)."""
    out, fit, level = pd.Series(0.0, G.index), pd.Series(0.0, F.index), pd.Series(0.0, F.index)
    for g in sorted(F.g.unique()):
        a, b, t = F[F.g == g], G[G.g == g], np.log(y[F.g == g].to_numpy())
        days, cols = sorted(set(a.special) - {""}), list(extra) + list(weather)
        mu, sd = a[cols].mean(), a[cols].std().replace(0, 1).fillna(1)

        def X(q):
            x = [np.ones(len(q))] + [q.wd == i for i in range(1, 7)] + [q.ago == k for k in range(1, 6)]
            return np.column_stack(x + [waves(q.doy, n_waves), (q[cols] - mu) / sd] + [q.special == v for v in days]).astype(float)

        A, P = X(a), np.diag([0.0] + [shrink] * (X(a[:1]).shape[1] - 1))
        normal, w = (a.special == "").to_numpy(), np.ones(len(a))
        for _ in range(12):  # robust: unexplained one-off outliers lose weight, known occasions do not
            beta = np.linalg.solve(A.T @ (A * w[:, None]) + P, A.T @ (w * t))
            w = np.where(normal, np.minimum(1, 0.3 / np.maximum(np.abs(t - A @ beta), 1e-6)), 1.0)
        out[b.index], fit[a.index] = X(b) @ beta, A @ beta
        level[a.index] = A[:, 7:12] @ beta[7:12]
    return out, fit, level


# ---------------------------------------------------------------- 2. trees
def table(F, same_day=False):
    cols = ["g", "wd", "doy", "xmas", "temp"] + EXTRA + WEATHER + (SAME_DAY if same_day else [])
    return F[cols].assign(is_special=F.special != "", fixed=F.special.str[:2].isin(["12", "01"])).astype(float)


def trees(F, z, G, kind="boost", seeds=5, same_day=False):
    from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor
    A, B, p = table(F, same_day), table(G, same_day), []
    for s in range(seeds):
        m = (HistGradientBoostingRegressor(loss="absolute_error", max_iter=300, learning_rate=0.04, min_samples_leaf=25, max_features=0.5,
                                           l2_regularization=5, random_state=s) if kind == "boost"
             else ExtraTreesRegressor(300, min_samples_leaf=4, max_features=0.5, n_jobs=-1, random_state=s))
        p.append(m.fit(A, z).predict(B))
    return pd.Series(np.mean(p, axis=0), G.index)


# ---------------------------------------------------------------- 3. Gaussian process (smooth, per group)
def gauss(F, z, G, same_day=False):
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
    out, cols = pd.Series(0.0, G.index), EXTRA + WEATHER + (SAME_DAY if same_day else [])
    for g in sorted(F.g.unique()):
        a, b = F[F.g == g], G[G.g == g]
        mu, sd = a[cols].mean(), a[cols].std().replace(0, 1).fillna(1)
        X = lambda q: np.column_stack([waves(q.doy, 1) * 3, np.eye(7)[q.wd], (q[cols] - mu) / sd])
        n = X(a[:1]).shape[1]
        k = ConstantKernel(0.1) * RBF(np.r_[np.ones(2), np.ones(7) * 2, np.ones(n - 9) * 8], (0.2, 200)) + WhiteKernel(0.03)
        mid = z[a.index].median()
        r, A = (z[a.index] - mid).clip(-1, 1.5).to_numpy(), X(a)
        some = np.random.default_rng(0).choice(len(a), min(500, len(a)), replace=False)  # kernel settings from a sample
        k = GaussianProcessRegressor(k, normalize_y=True, random_state=0).fit(A[some], r[some]).kernel_
        out[b.index] = GaussianProcessRegressor(k, normalize_y=True, optimizer=None).fit(A, r).predict(X(b)) + mid
    return out


# ---------------------------------------------------------------- 4. neural network (all groups together)
def net(n_numeric, n_special, width=32, drop=0.1, lr=2e-3):
    import keras
    from keras import layers as L, ops
    num, g, wd, sp = L.Input((n_numeric,)), L.Input((1,)), L.Input((1,)), L.Input((1,))
    eg, ew, es = L.Embedding(6, 4)(g), L.Embedding(7, 3)(wd), L.Embedding(n_special, 4)(sp)
    x = L.Concatenate()([num] + [L.Flatten()(e) for e in (eg, ew, es)])
    for _ in range(2):
        x = L.Dropout(drop)(L.Dense(width, "swish", kernel_regularizer=keras.regularizers.l2(1e-5))(x))
    m = keras.Model([num, g, wd, sp], L.Dense(1)(x))

    def mape(t, p):  # t, p are logs; this is the competition metric, with huge errors capped
        return ops.mean(ops.minimum(ops.abs(ops.exp(p - t) - 1), 1.5))
    m.compile(keras.optimizers.Adam(lr), loss=mape)
    return m


def nn(F, z, G, seeds=5, same_day=False, epochs=120, history=None, **kw):
    """Epochs are chosen on the last known year (never the forecast year), then trained again on all known data."""
    import keras
    cols = EXTRA + WEATHER + ["temp"] + (SAME_DAY if same_day else [])
    mu, sd = F[cols].mean(), F[cols].std().replace(0, 1)
    names = {v: i + 1 for i, v in enumerate(sorted(set(F.special) - {""}))}
    base = z.groupby(F.g).median()

    def X(q):
        x6 = (q.xmas.to_numpy() / 40 * (q.g == 6).to_numpy())[:, None]
        return [np.column_stack([waves(q.doy, 4), (q[cols] - mu) / sd, x6, x6**2]).astype("float32"),
                (q.g - 1).to_numpy()[:, None], q.wd.to_numpy()[:, None], q.special.map(names).fillna(0).astype(int).to_numpy()[:, None]]

    t, old, p = (z - F.g.map(base)).to_numpy("float32"), (F.ago > 0).to_numpy(), []
    A, B = X(F), X(G)
    for s in range(seeds):
        keras.utils.set_random_seed(s)
        m = net(A[0].shape[1], len(names) + 1, **kw)
        h = m.fit([a[old] for a in A], t[old], validation_data=([a[~old] for a in A], t[~old]), epochs=epochs, batch_size=128, verbose=0,
                  callbacks=[keras.callbacks.EarlyStopping(patience=15)])
        n = int(np.argmin(h.history["val_loss"])) + 1
        if history is not None:
            history.append({"seed": s, "epochs": n, **h.history})
        keras.utils.set_random_seed(s)
        m = net(A[0].shape[1], len(names) + 1, **kw)
        m.fit(A, t, epochs=n, batch_size=128, verbose=0)
        p.append(m.predict(B, verbose=0)[:, 0])
    return pd.Series(np.mean(p, axis=0), G.index) + G.g.map(base)


# ---------------------------------------------------------------- 5. everything together
def correction(F, y, fit, G, window=180):
    """Two small shifts per group, both learned from the training rows only:
    recent = how far the last 180 days lie above or below the fitted 12-month level (not for seasonal bread),
    mape   = the shift that minimises the MAPE on the training rows (MAPE punishes forecasts that are too high)."""
    r, grid = np.log(y) - fit, np.linspace(-0.12, 0.02, 57)
    last = F["day"] > F["day"].max() - pd.Timedelta(days=window)
    recent = {g: r[(F.g == g) & last].median() if g != 6 else 0.0 for g in range(1, 7)}
    best = {g: grid[np.argmin([np.abs(np.exp(k - r[F.g == g]) - 1).mean() for k in grid])] for g in range(1, 7)}
    return G.g.map(recent).fillna(0) + G.g.map(best), {"recent": recent, "mape": best}


def forecast(train, test, seeds=5, same_day=False, history=None):
    """All forecasts (in logs) for `test`, using only the sales in `train`."""
    F, G = features(train, train.Datum.max()), features(test, train.Datum.max())
    F["day"] = train.Datum
    base, fit, level = smooth(F, train.Umsatz, G, extra=["kiwo"], weather=SAME_DAY if same_day else ())
    z = np.log(train.Umsatz) - level  # turnover moved to the level of the last 12 months
    shift, parts = correction(F, train.Umsatz, fit, G)
    out = pd.DataFrame({"smooth": base + shift, "trees": trees(F, z, G, "extra", 2, same_day) + shift,
                        "network": nn(F, z, G, seeds, same_day, history=history) + shift})
    out["ensemble"] = out[["smooth", "trees", "network"]].mean(axis=1)  # equal weights, nothing tuned
    # New Year's Eve (cakes sell about five times as much) is too rare for trees and network: use the smooth model
    out["ensemble"] = out["ensemble"].where(G.special != "12-31", out["smooth"])
    out.attrs["shift"] = parts
    return out


def folds(sales, years=(2015, 2016, 2017)):
    """Backtest like Kaggle: forecast 1 August to 31 July using only earlier sales."""
    for y in years:
        a, b = pd.Timestamp(f"{y}-08-01"), pd.Timestamp(f"{y + 1}-07-31")
        yield y, sales[sales.Datum < a], sales[sales.Datum.between(a, b)]


def mape(actual, log_forecast):
    return float((np.exp(log_forecast - np.log(actual)) - 1).abs().mean() * 100)
