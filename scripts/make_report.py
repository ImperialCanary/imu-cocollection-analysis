"""Build every table and figure in results/ from the raw co-collection CSVs
and the existing R^2 analysis outputs.

Usage:
    python scripts/make_report.py [--data DATA_DIR]

DATA_DIR defaults to ./data and must hold the cocollection_synced_*.csv files.
"""
import argparse
import glob
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results")
WIRELESS_DIR = os.path.join(RESULTS, "wireless")
WIRED_DIR = os.path.join(RESULTS, "wired")

WIRELESS = ["LT", "RT", "LS", "RS"]  # wireless IMUs on the new system
CONTROL = "PL"  # pelvis IMU, wired on the new system: expected 0 % dropout
SENSOR_NAMES = {"LT": "Left thigh", "RT": "Right thigh", "LS": "Left shank",
                "RS": "Right shank", "PL": "Pelvis (wired)"}
CHANNELS = [f"{m}_{a}" for m in ("acc", "gyro") for a in "xyz"]
FS_HZ = 200

BLUE, BLUE_DARK, GRAY, INK, INK2 = "#257de0", "#0e3d7e", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.titlecolor": INK, "figure.dpi": 150,
})


def trial_name(path):
    return (os.path.basename(path).replace("cocollection_synced_", "")
            .replace("wireless_", "").replace(".csv", ""))


def dropout_mask(df, sensor, suffix="new"):
    """True for each frame whose 6 acc+gyro values all equal the previous frame."""
    x = df[[f"{sensor}_{c}_{suffix}" for c in CHANNELS]].to_numpy()
    same = np.all(x[1:] == x[:-1], axis=1)
    return np.concatenate([[False], same])  # frame 0 has no predecessor


def runs(mask):
    """Lengths of consecutive True runs."""
    padded = np.concatenate([[0], mask.astype(int), [0]])
    d = np.diff(padded)
    return np.flatnonzero(d == -1) - np.flatnonzero(d == 1)


def dropout(data_dir):
    rows = []
    for f in sorted(glob.glob(os.path.join(data_dir, "cocollection_synced_*.csv"))):
        df = pd.read_csv(f)
        for s in WIRELESS + [CONTROL]:
            m = dropout_mask(df, s)
            r = runs(m)
            rows.append({
                "trial": trial_name(f), "sensor": s, "frames": len(df) - 1,
                "dropped_frames": int(m.sum()),
                "dropout_pct": 100 * m.sum() / (len(df) - 1),
                "n_dropout_events": len(r),
                "longest_dropout_frames": int(r.max()) if len(r) else 0,
                "longest_dropout_ms": (int(r.max()) if len(r) else 0) * 1000 / FS_HZ,
            })
    per_trial = pd.DataFrame(rows)
    if per_trial.empty:
        raise SystemExit(f"No cocollection_synced_*.csv files found in {data_dir}")

    summary = (per_trial.groupby("sensor", sort=False)
               .agg(mean_dropout_pct=("dropout_pct", "mean"),
                    std_dropout_pct=("dropout_pct", "std"),
                    min_dropout_pct=("dropout_pct", "min"),
                    max_dropout_pct=("dropout_pct", "max"),
                    longest_dropout_ms=("longest_dropout_ms", "max"),
                    n_trials=("trial", "count"))
               .reset_index())

    out = os.path.join(WIRELESS_DIR, "dropout")
    os.makedirs(out, exist_ok=True)
    per_trial.round(4).to_csv(os.path.join(out, "dropout_by_trial.csv"), index=False)
    summary.round(4).to_csv(os.path.join(out, "dropout_summary.csv"), index=False)

    # Bar = mean across trials, error bar = 1 SD, dots = individual trials.
    fig, ax = plt.subplots(figsize=(7, 4.2))
    order = WIRELESS + [CONTROL]
    xs = np.arange(len(order))
    for i, s in enumerate(order):
        row = summary.set_index("sensor").loc[s]
        color = GRAY if s == CONTROL else BLUE
        ax.bar(i, row.mean_dropout_pct, width=0.6, color=color, zorder=2)
        ax.errorbar(i, row.mean_dropout_pct, yerr=row.std_dropout_pct, color=INK,
                    capsize=6, lw=1.4, zorder=3)
        pts = per_trial[per_trial.sensor == s].dropout_pct.to_numpy()
        jitter = np.linspace(-0.15, 0.15, len(pts))
        ax.scatter(i + jitter, pts, s=18, color="white", edgecolor=BLUE_DARK if s != CONTROL else INK2,
                   linewidth=1, zorder=4)
    ax.set_xticks(xs, [f"{s}\n{SENSOR_NAMES[s]}\n{summary.set_index('sensor').loc[s, 'mean_dropout_pct']:.2f} ± "
                       f"{summary.set_index('sensor').loc[s, 'std_dropout_pct']:.2f}%" for s in order])
    ax.set_ylabel("Dropped frames (% of trial)")
    ax.set_ylim(0, max(per_trial.dropout_pct.max(), (summary.mean_dropout_pct + summary.std_dropout_pct).max()) * 1.2)
    ax.yaxis.grid(True, color="#e6e6e6", zorder=0)
    ax.set_title(f"Wireless IMU dropout rate, mean ± SD across {per_trial.trial.nunique()} trials\n"
                 "dropped frame = all 6 acc+gyro channels identical to previous frame",
                 fontsize=10)
    ax.text(0.99, 0.97, "dots = individual trials", transform=ax.transAxes,
            ha="right", va="top", fontsize=8, color=INK2)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "dropout_rate_by_sensor.png"))
    plt.close(fig)

    # Per-trial breakdown (small multiples would be overkill: one grouped bar).
    piv = per_trial[per_trial.sensor.isin(WIRELESS)].pivot(index="trial", columns="sensor",
                                                           values="dropout_pct")[WIRELESS]
    fig, ax = plt.subplots(figsize=(8, 4))
    colors = ["#257de0", "#f47230", "#00b894", "#f2a600"]
    w = 0.2
    for j, s in enumerate(WIRELESS):
        ax.bar(np.arange(len(piv)) + (j - 1.5) * w, piv[s], width=w - 0.02,
               color=colors[j], label=f"{s} ({SENSOR_NAMES[s]})", zorder=2)
    ax.set_xticks(np.arange(len(piv)), piv.index)
    ax.set_ylabel("Dropped frames (% of trial)")
    ax.yaxis.grid(True, color="#e6e6e6", zorder=0)
    ax.legend(frameon=False, fontsize=8, ncol=2)
    ax.set_title("Wireless IMU dropout rate by trial", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "dropout_rate_by_trial.png"))
    plt.close(fig)
    return per_trial, summary


def fidelity_figures(setup_dir, label):
    FIDELITY = os.path.join(setup_dir, "fidelity")
    mat = pd.read_csv(os.path.join(FIDELITY, "sensor_r2_matrix.csv"))
    mat["trial"] = mat.file.map(trial_name)
    mat = mat.drop(columns="file").set_index("trial")
    by_channel = pd.read_csv(os.path.join(FIDELITY, "sensor_r2_by_channel.csv"))
    model = pd.read_csv(os.path.join(FIDELITY, "model_r2_by_file.csv"))
    by_file = pd.read_csv(os.path.join(FIDELITY, "sensor_r2_by_file.csv"))

    # Heatmap: channels (rows, best->worst) x trials (cols, best->worst).
    trial_order = by_file.file.map(trial_name).tolist()
    chan_order = by_channel.channel.tolist()
    m = mat.loc[trial_order, chan_order].T
    n = len(trial_order)
    fig, ax = plt.subplots(figsize=(3.5 + 0.75 * n, 9))
    im = ax.imshow(m.values, cmap="Blues", vmin=0.6, vmax=1.0, aspect="auto")
    ax.set_xticks(range(n), trial_order, rotation=40, ha="right")
    ax.set_yticks(range(len(chan_order)), chan_order, fontsize=8)
    fs = 7 if n <= 8 else 6
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m.values[i, j]
            ax.text(j, i, f"{v:.2f}" if n > 8 else f"{v:.3f}", ha="center", va="center",
                    fontsize=fs, color="white" if v > 0.88 else INK)
    ax.spines[:].set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("R² (new vs old sensor)")
    ax.set_title(f"{label}: sensor-to-sensor agreement, R² per channel × trial\n"
                 "rows sorted best→worst channel, columns best→worst trial", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIDELITY, "sensor_r2_heatmap.png"))
    plt.close(fig)

    # Per-trial: raw-sensor R2 vs model-output R2, two panels (different jobs).
    model["trial"] = model.file.map(trial_name)
    by_file["trial"] = by_file.file.map(trial_name)
    fig, axes = plt.subplots(1, 2, figsize=(10, 1.4 + 0.45 * n), sharey=True)
    fig.suptitle(label, fontsize=11, color=INK)
    for ax, df, col, title, lo, fmt in [
        (axes[0], by_file, "r2_mean", "Raw sensors: mean R² over 30 channels", 0.88, "{:.3f}"),
        (axes[1], model, "r2_mean", "Model output: knee JRF shear estimate R²", 0.88, "{:.4f}"),
    ]:
        df = df.set_index("trial").loc[trial_order]
        ax.scatter(df[col], range(len(df)), s=60, color=BLUE, zorder=2)
        for i, v in enumerate(df[col]):
            ax.text(v - 0.004, i, fmt.format(v), va="center", ha="right", fontsize=9, color=INK)
        ax.set_yticks(range(len(df)), df.index)
        ax.invert_yaxis()
        ax.set_xlim(lo, 1.02)
        ax.xaxis.grid(True, color="#e6e6e6", zorder=0)
        ax.set_title(title, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(FIDELITY, "r2_by_trial.png"))
    plt.close(fig)

    # Per sensor location / modality summary of channel R2.
    bc = by_channel.copy()
    bc["location"] = bc.channel.str.extract(r"^(left_shank|right_shank|left_thigh|right_thigh|pelvis)")[0]
    bc["modality"] = bc.channel.str.extract(r"_(acc|gyro)_")[0]
    loc_mod = bc.pivot_table(index="location", columns="modality", values="r2_mean").round(4)
    loc_mod.to_csv(os.path.join(FIDELITY, "sensor_r2_by_location_modality.csv"))
    return by_channel.set_index("channel").r2_mean, loc_mod


def compare(wireless_ch, wired_ch):
    """Per-channel mean R2, wired-day vs wireless-day (different tasks!)."""
    df = pd.DataFrame({"wired": wired_ch, "wireless": wireless_ch}).dropna()
    df = df.sort_values("wired", ascending=False)
    df.round(4).to_csv(os.path.join(RESULTS, "channel_r2_wired_vs_wireless.csv"))
    fig, ax = plt.subplots(figsize=(7, 8))
    y = np.arange(len(df))
    ax.hlines(y, df.min(axis=1), df.max(axis=1), color="#d0d0d0", lw=2, zorder=1)
    ax.scatter(df.wired, y, s=40, color=BLUE, label="Wired day (19 tasks)", zorder=2)
    ax.scatter(df.wireless, y, s=40, color="#f47230", label="Wireless day (5 tasks)", zorder=2)
    ax.set_yticks(y, df.index, fontsize=8)
    ax.invert_yaxis()
    ax.xaxis.grid(True, color="#e6e6e6", zorder=0)
    ax.set_xlabel("Mean R² across trials (new vs old sensor)")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.set_title("Per-channel agreement: wired vs wireless co-collection\n"
                 "(different days and task sets, so compare patterns, not exact values)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(RESULTS, "channel_r2_wired_vs_wireless.png"))
    plt.close(fig)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=os.path.join(ROOT, "data"),
                    help="folder with the wireless-day cocollection_synced_wireless_*.csv files")
    args = ap.parse_args()
    per_trial, summary = dropout(args.data)
    print(summary.round(3).to_string(index=False))
    print()
    print(per_trial.pivot(index="trial", columns="sensor", values="dropout_pct").round(3).to_string())
    wl_ch, wl_lm = fidelity_figures(WIRELESS_DIR, "Wireless co-collection")
    wd_ch, wd_lm = fidelity_figures(WIRED_DIR, "Wired co-collection")
    print("\nwireless\n", wl_lm.to_string(), "\nwired\n", wd_lm.to_string())
    d = compare(wl_ch, wd_ch)
    print("\nmean channel R2 wired", round(d.wired.mean(), 4), "wireless", round(d.wireless.mean(), 4))


if __name__ == "__main__":
    main()
