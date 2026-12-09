# IMU co-collection analysis: new (wireless) vs old sensor system

Five trials were recorded on both systems at the same time and resampled to a shared 200 Hz timeline: kettlebell, stairs, step-over, walking 1.0, and running 2.5.

* `*_new` columns: the new system. The thigh and shank IMUs (**LT, RT, LS, RS**) are wireless. The pelvis IMU (**PL**) is wired.
* `*_old` columns: the reference system.

This README answers two questions:

1. **Fidelity.** How closely does the new system match the old one, both in raw sensor channels and in the downstream knee-load model?
2. **Dropout.** How often do the wireless IMUs drop frames?

---

## TL;DR

| | Result |
|---|---|
| **Model output** (knee JRF shear estimate) | R² **0.987–0.999** across all 5 trials. The new sensors are interchangeable for the model. |
| **Raw sensor channels** | Mean R² **0.905–0.981** per trial. Gyro agrees better than accel (≈0.97–0.99 vs ≈0.91–0.93). |
| **Hardest trial** | `running_2_5`: raw R² 0.905, model R² 0.987. Accel channels drop to R² ≈0.74–0.80 at high-impact peaks. |
| **Wireless dropout** | **1.7–2.8 %** of frames per sensor (mean across trials). The longest gap is **75 ms** (15 frames). The wired pelvis IMU shows 0 %. |
| **Dropout vs fidelity** | Not linked. Kettlebell has the highest dropout *and* the best R². Running has low dropout and the worst R². |

---

## 1. Wireless IMU dropout

**Definition.** A frame counts as dropped when all six channels of a sensor (acc x/y/z and gyro x/y/z) equal the previous frame exactly. The rate is dropped frames divided by (frames − 1), computed per sensor per trial on the `_new` columns.

![Dropout by sensor](results/dropout/dropout_rate_by_sensor.png)

| Sensor | Mean dropout | SD | Min–max across trials | Longest gap |
|---|---|---|---|---|
| LT (left thigh) | 1.69 % | 0.64 | 1.17–2.65 % | 25 ms |
| RT (right thigh) | 2.24 % | 1.16 | 1.32–3.69 % | 75 ms |
| LS (left shank) | 2.85 % | 1.29 | 1.56–4.71 % | 50 ms |
| RS (right shank) | 2.55 % | 1.29 | 1.56–4.50 % | 45 ms |
| PL (pelvis, wired; control) | 0.00 % | 0.00 | 0 % | none |

![Dropout by trial](results/dropout/dropout_rate_by_trial.png)

**Observations**
* Shank sensors drop more than thigh sensors, and left thigh is the most reliable.
* Kettlebell and step-over have about 2× the dropout of walking, running, and stairs.
* Dropouts are short. Most are 1–2 frames, and none exceeds 75 ms.
* The `_old` columns also contain repeated frames (≈1.5–7 %, pelvis included), so that system was probably upsampled with sample-and-hold. Those repeats are not radio dropouts and are not counted here.

Full tables: [`results/dropout/dropout_by_trial.csv`](results/dropout/dropout_by_trial.csv) and [`results/dropout/dropout_summary.csv`](results/dropout/dropout_summary.csv).

---

## 2. Signal fidelity (new vs old)

### Per trial

![R2 by trial](results/fidelity/r2_by_trial.png)

The model output agrees better than the raw channels. The model low-passes its output (4th-order Butterworth, 6 Hz), which removes most of the high-frequency mismatch.

| Trial | Raw-sensor mean R² | Model R² | Model RMSE |
|---|---|---|---|
| kettlebell | 0.981 | 0.9994 | 0.0088 |
| stairs | 0.961 | 0.9977 | 0.0138 |
| step_over | 0.955 | 0.9983 | 0.0093 |
| walking_1_0 | 0.954 | 0.9969 | 0.0070 |
| running_2_5 | 0.905 | 0.9866 | 0.0381 |

### Per channel

![Sensor R2 heatmap](results/fidelity/sensor_r2_heatmap.png)

Mean channel R² by location and modality ([csv](results/fidelity/sensor_r2_by_location_modality.csv)):

| Location | Accel | Gyro |
|---|---|---|
| left thigh | 0.934 | 0.986 |
| right thigh | 0.927 | 0.982 |
| left shank | 0.925 | 0.980 |
| right shank | 0.908 | 0.972 |
| pelvis | 0.932 | 0.967 |

* **Best channel:** `left_shank_gyro_z` (sagittal-plane shank rotation), mean R² 0.995.
* **Worst channel:** `right_shank_acc_z`, mean R² 0.885.
* The weakest cells are thigh and pelvis accelerometers during running (R² ≈0.74–0.80). The traces still overlap, but impact spikes differ in amplitude (see the example below).

### Example traces

Original plots from the analysis, sorted by best, median, and worst:

| | Best trial | Median trial | Worst trial |
|---|---|---|---|
| **Model output** | [kettlebell](results/fidelity/examples/model_output/model_best_cocollection_synced_wireless_kettlebell.png) | [stairs](results/fidelity/examples/model_output/model_median_cocollection_synced_wireless_stairs.png) | [running_2_5](results/fidelity/examples/model_output/model_worst_cocollection_synced_wireless_running_2_5.png) |
| **Best channel** (L shank gyro z) | [kettlebell](results/fidelity/examples/sensor_to_sensor/s2s_best_channel_best_trial__left_shank_gyro_z__cocollection_synced_wireless_kettlebell.png) | [step_over](results/fidelity/examples/sensor_to_sensor/s2s_best_channel_median_trial__left_shank_gyro_z__cocollection_synced_wireless_step_over.png) | [stairs](results/fidelity/examples/sensor_to_sensor/s2s_best_channel_worst_trial__left_shank_gyro_z__cocollection_synced_wireless_stairs.png) |
| **Median channel** (R shank gyro y) | [kettlebell](results/fidelity/examples/sensor_to_sensor/s2s_median_channel_best_trial__right_shank_gyro_y__cocollection_synced_wireless_kettlebell.png) | [walking_1_0](results/fidelity/examples/sensor_to_sensor/s2s_median_channel_median_trial__right_shank_gyro_y__cocollection_synced_wireless_walking_1_0.png) | [running_2_5](results/fidelity/examples/sensor_to_sensor/s2s_median_channel_worst_trial__right_shank_gyro_y__cocollection_synced_wireless_running_2_5.png) |
| **Worst channel** (R shank acc z) | [kettlebell](results/fidelity/examples/sensor_to_sensor/s2s_worst_channel_best_trial__right_shank_acc_z__cocollection_synced_wireless_kettlebell.png) | [step_over](results/fidelity/examples/sensor_to_sensor/s2s_worst_channel_median_trial__right_shank_acc_z__cocollection_synced_wireless_step_over.png) | [running_2_5](results/fidelity/examples/sensor_to_sensor/s2s_worst_channel_worst_trial__right_shank_acc_z__cocollection_synced_wireless_running_2_5.png) |

The model output for the median trial (stairs):

![Model median](results/fidelity/examples/model_output/model_median_cocollection_synced_wireless_stairs.png)

---

## Repo layout

```
scripts/make_report.py          computes dropout and builds every summary figure
results/dropout/                dropout tables and figures
results/fidelity/               R² tables (original + summary) and figures
results/fidelity/examples/      original trace plots (model_output/, sensor_to_sensor/)
data/                           raw synced CSVs (not committed, see below)
```

## Reproduce

```bash
python -m venv .venv
.venv/Scripts/activate        # or: source .venv/bin/activate
pip install -r requirements.txt
# put cocollection_synced_wireless_*.csv into data/
python scripts/make_report.py
```

Raw data is excluded from version control through `.gitignore` (about 55 MB, 5 CSVs, 79 columns each: `time`, then `{PL,LT,RT,LS,RS}_{acc,gyro}_{x,y,z}_{new,old}`, then the old system's insole channels `{left,right}_foot_*_old`).
