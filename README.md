# IMU co-collection analysis: new sensor system vs old reference

On two separate days, the new IMU system was recorded at the same time as the old reference system. Both were resampled to a shared 200 Hz timeline.

| Setup | New-system IMUs | Tasks |
|---|---|---|
| **Wired** | all wired | 19: stairs, slow/fast/backward/incline/decline walk, level/hill cart, step over, knee/stoop squat, shovel, sit-to-stand, push L/R, cutting, lateral jumps, sprint, run 3.0 |
| **Wireless** | thigh and shank (**LT, RT, LS, RS**) wireless, pelvis (**PL**) wired | 5: kettlebell, stairs, step over, walking 1.0, running 2.5 |

This README answers three questions:

1. **Fidelity.** How closely does the new system match the old one, both in raw channels and in the downstream knee-load model?
2. **Wired vs wireless.** Does going wireless change that agreement?
3. **Dropout.** How often do the wireless IMUs drop frames?

---

## TL;DR

| | Wired | Wireless |
|---|---|---|
| **Model output R²** (knee JRF shear estimate) | **0.987–0.9998** | **0.987–0.999** |
| **Raw sensors, mean R² per trial** | 0.907–0.981 | 0.905–0.981 |
| **Mean R² over all 30 channels** | 0.954 | 0.951 |
| **Hardest tasks** | run 3.0, sprint, lateral jumps | running 2.5 |
| **Dropped frames** (wireless IMUs) | none | **1.7–2.8 %** per sensor, longest gap 75 ms |

* **The model doesn't care which system it gets.** Model-output R² stays at or above 0.987 on every task in both setups.
* **Wireless agreement matches wired.** Mean channel R² is 0.951 vs 0.954. On the two tasks both days share, wireless trails wired slightly on raw R² but matches on model R² (table below).
* **Weak spots are the same in both setups.** Accelerometers agree less than gyros, especially at the **right shank** and during high-impact tasks (running, sprinting, jumping). Because this shows up on both days, the cause is most likely mounting or impact, not the wireless link.
* **Dropout is small and short.** It doesn't track agreement either: kettlebell has the most dropout and still the best R².

---

## 1. Wireless IMU dropout

**Definition.** A frame counts as dropped when all six channels of a sensor (acc x/y/z and gyro x/y/z) equal the previous frame exactly. The rate is dropped frames divided by (frames − 1), computed per sensor per trial on the new-system (`_new`) columns of the wireless-day data.

![Dropout by sensor](results/wireless/dropout/dropout_rate_by_sensor.png)

| Sensor | Mean dropout | SD | Min–max across trials | Longest gap |
|---|---|---|---|---|
| LT (left thigh) | 1.69 % | 0.64 | 1.17–2.65 % | 25 ms |
| RT (right thigh) | 2.24 % | 1.16 | 1.32–3.69 % | 75 ms |
| LS (left shank) | 2.85 % | 1.29 | 1.56–4.71 % | 50 ms |
| RS (right shank) | 2.55 % | 1.29 | 1.56–4.50 % | 45 ms |
| PL (pelvis, wired; control) | 0.00 % | 0.00 | 0 % | none |

![Dropout by trial](results/wireless/dropout/dropout_rate_by_trial.png)

* Shank sensors drop more than thigh sensors, and left thigh is the most reliable.
* Kettlebell and step-over have about 2× the dropout of walking, running, and stairs.
* The old-system (`_old`) columns also repeat frames 1.5–7 % of the time, pelvis included. That points to sample-and-hold upsampling in the reference system, not radio loss, so those repeats are not counted.

Tables: [`dropout_by_trial.csv`](results/wireless/dropout/dropout_by_trial.csv) and [`dropout_summary.csv`](results/wireless/dropout/dropout_summary.csv).

---

## 2. Wired vs wireless agreement

![Channel R2 wired vs wireless](results/channel_r2_wired_vs_wireless.png)

The two days used different tasks, and the wired day includes harder ones such as sprinting, cutting, and jumps. Compare the *pattern* across channels, not the exact values. Both days show the same ranking: gyro z and y channels on top, right-shank accelerometer at the bottom.

**Tasks recorded on both days:**

| Task | Raw R² wired | Raw R² wireless | Model R² wired | Model R² wireless |
|---|---|---|---|---|
| stairs | 0.981 | 0.961 | 0.9981 | 0.9977 |
| step_over | 0.970 | 0.955 | 0.9976 | 0.9983 |

**Mean channel R² by location and modality:**

| Location | Acc (wired) | Acc (wireless) | Gyro (wired) | Gyro (wireless) |
|---|---|---|---|---|
| left thigh | 0.939 | 0.934 | 0.983 | 0.986 |
| right thigh | 0.932 | 0.927 | 0.984 | 0.982 |
| left shank | 0.944 | 0.925 | 0.988 | 0.980 |
| right shank | **0.878** | 0.908 | 0.969 | 0.972 |
| pelvis | 0.942 | 0.932 | 0.980 | 0.967 |

Data: [`channel_r2_wired_vs_wireless.csv`](results/channel_r2_wired_vs_wireless.csv).

---

## 3. Wired co-collection: fidelity (19 tasks)

![Wired R2 by trial](results/wired/fidelity/r2_by_trial.png)

![Wired heatmap](results/wired/fidelity/sensor_r2_heatmap.png)

* **Best channel:** `left_shank_gyro_z`, mean R² 0.997.
* **Worst channel:** `right_shank_acc_z`, mean R² 0.832.
* **Lowest single cell:** `right_thigh_acc_z` during run 3.0, R² 0.64.
* **Tasks by agreement:** steady gait and slow tasks (stairs, walking, carts, squats) reach raw R² ≥ 0.96. Ballistic tasks (run, sprint, lateral jumps, pushes) fall to 0.91–0.94.
* **Model output:** R² ≥ 0.987 on every task.

**Example traces** (original plots):

| | Best trial | Median trial | Worst trial |
|---|---|---|---|
| **Model output** | [knee_squat](results/wired/fidelity/examples/model_output/model_best_cocollection_synced_knee_squat.png) | [step_over](results/wired/fidelity/examples/model_output/model_median_cocollection_synced_step_over.png) | [run_3_0](results/wired/fidelity/examples/model_output/model_worst_cocollection_synced_run_3_0.png) |
| **Best channel** (L shank gyro z) | [shovel](results/wired/fidelity/examples/sensor_to_sensor/s2s_best_channel_best_trial__left_shank_gyro_z__cocollection_synced_shovel.png) | [sit_to_stand](results/wired/fidelity/examples/sensor_to_sensor/s2s_best_channel_median_trial__left_shank_gyro_z__cocollection_synced_sit_to_stand.png) | [lateral_jumps](results/wired/fidelity/examples/sensor_to_sensor/s2s_best_channel_worst_trial__left_shank_gyro_z__cocollection_synced_lateral_jumps.png) |
| **Median channel** (pelvis acc z) | [stoop_squat](results/wired/fidelity/examples/sensor_to_sensor/s2s_median_channel_best_trial__pelvis_acc_z__cocollection_synced_stoop_squat.png) | [slow_walk_1_0](results/wired/fidelity/examples/sensor_to_sensor/s2s_median_channel_median_trial__pelvis_acc_z__cocollection_synced_slow_walk_1_0.png) | [sprint](results/wired/fidelity/examples/sensor_to_sensor/s2s_median_channel_worst_trial__pelvis_acc_z__cocollection_synced_sprint.png) |
| **Worst channel** (R shank acc z) | [slow_walk_1_0](results/wired/fidelity/examples/sensor_to_sensor/s2s_worst_channel_best_trial__right_shank_acc_z__cocollection_synced_slow_walk_1_0.png) | [level_cart](results/wired/fidelity/examples/sensor_to_sensor/s2s_worst_channel_median_trial__right_shank_acc_z__cocollection_synced_level_cart.png) | [hill_cart](results/wired/fidelity/examples/sensor_to_sensor/s2s_worst_channel_worst_trial__right_shank_acc_z__cocollection_synced_hill_cart.png) |

---

## 4. Wireless co-collection: fidelity (5 tasks)

![Wireless R2 by trial](results/wireless/fidelity/r2_by_trial.png)

![Wireless heatmap](results/wireless/fidelity/sensor_r2_heatmap.png)

* **Best channel:** `left_shank_gyro_z`, mean R² 0.995.
* **Worst channel:** `right_shank_acc_z`, mean R² 0.885.
* **Running 2.5:** thigh and pelvis accelerometers drop to R² ≈0.74–0.80 at impact peaks.
* **Model output:** R² ≥ 0.987 on every task.

**Example traces** (original plots):

| | Best trial | Median trial | Worst trial |
|---|---|---|---|
| **Model output** | [kettlebell](results/wireless/fidelity/examples/model_output/model_best_cocollection_synced_wireless_kettlebell.png) | [stairs](results/wireless/fidelity/examples/model_output/model_median_cocollection_synced_wireless_stairs.png) | [running_2_5](results/wireless/fidelity/examples/model_output/model_worst_cocollection_synced_wireless_running_2_5.png) |
| **Best channel** (L shank gyro z) | [kettlebell](results/wireless/fidelity/examples/sensor_to_sensor/s2s_best_channel_best_trial__left_shank_gyro_z__cocollection_synced_wireless_kettlebell.png) | [step_over](results/wireless/fidelity/examples/sensor_to_sensor/s2s_best_channel_median_trial__left_shank_gyro_z__cocollection_synced_wireless_step_over.png) | [stairs](results/wireless/fidelity/examples/sensor_to_sensor/s2s_best_channel_worst_trial__left_shank_gyro_z__cocollection_synced_wireless_stairs.png) |
| **Median channel** (R shank gyro y) | [kettlebell](results/wireless/fidelity/examples/sensor_to_sensor/s2s_median_channel_best_trial__right_shank_gyro_y__cocollection_synced_wireless_kettlebell.png) | [walking_1_0](results/wireless/fidelity/examples/sensor_to_sensor/s2s_median_channel_median_trial__right_shank_gyro_y__cocollection_synced_wireless_walking_1_0.png) | [running_2_5](results/wireless/fidelity/examples/sensor_to_sensor/s2s_median_channel_worst_trial__right_shank_gyro_y__cocollection_synced_wireless_running_2_5.png) |
| **Worst channel** (R shank acc z) | [kettlebell](results/wireless/fidelity/examples/sensor_to_sensor/s2s_worst_channel_best_trial__right_shank_acc_z__cocollection_synced_wireless_kettlebell.png) | [step_over](results/wireless/fidelity/examples/sensor_to_sensor/s2s_worst_channel_median_trial__right_shank_acc_z__cocollection_synced_wireless_step_over.png) | [running_2_5](results/wireless/fidelity/examples/sensor_to_sensor/s2s_worst_channel_worst_trial__right_shank_acc_z__cocollection_synced_wireless_running_2_5.png) |

---

## Repo layout

```
scripts/make_report.py              computes dropout and builds every summary figure and table
results/channel_r2_wired_vs_wireless.*
results/wired/fidelity/             R² tables, summary figures, examples/ (original trace plots)
results/wireless/fidelity/          same, for the wireless day
results/wireless/dropout/           dropout tables and figures
data/                               raw synced CSVs (not committed)
```

## Reproduce

```bash
python -m venv .venv
.venv/Scripts/activate        # or: source .venv/bin/activate
pip install -r requirements.txt
# put the wireless-day cocollection_synced_wireless_*.csv files into data/
python scripts/make_report.py
```

The R² tables under `results/*/fidelity/*.csv` (other than `sensor_r2_by_location_modality.csv`) and the trace plots in `examples/` come from the original analysis and are inputs to the script. Dropout is computed only for the wireless day, because only its raw data is in this repo.

**Raw data columns** (wireless day, 79 in total): `time`, then `{PL,LT,RT,LS,RS}_{acc,gyro}_{x,y,z}_{new,old}`, then the old system's insole channels `{left,right}_foot_*_old`.
