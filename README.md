# IntraLogicAI — AMR & AGV Fleet Sizing & ROI Engine

A vendor-neutral engineering model for calculating Automated Mobile Robot (AMR) / AGV fleet requirements, cycle-time bottlenecks, and indicative CAPEX payback from warehouse operating parameters.

Built by **[IntraLogicAI](https://www.intralogicai.com)** to give logistics directors and supply chain teams transparent, physics-based feasibility data prior to equipment supplier tendering.

---

## What It Models
1. **Deterministic Cycle Time:** Travel distance (loaded & empty), robot speed, pick/drop dwell times, and aisle congestion penalties.
2. **Fleet Sizing with Availability Factors:** Accounts for battery opportunity charging overhead, maintenance availability, and peak surge factors.
3. **3-Scenario Sensitivity Output:** Compares **Baseline**, **Peak Season (+25% volume)**, and **High-Congestion** operating states.
4. **CAPEX & Payback Screening:** Estimates total system CAPEX (robots, chargers, WMS/WCS integration) against manual MHE labour displacement.

---

## Quick Start

### 1. Run with Built-In Warehouse Scenarios (No external dependencies required)
```bash
python fleet_sizer.py
```

### 2. Run Batch Scenarios from CSV
```bash
python fleet_sizer.py --csv sample_scenarios.csv
```

---

## Engineering Methodology & Assumptions
* **Congestion Factor (`1.10 – 1.35`):** Derates theoretical fleet throughput to reflect cross-aisle traffic, pedestrian interfaces, and transfer-point handshakes.
* **Net Effective Availability (`~82% – 88%`):** Reflects opportunity charging cycles and scheduled preventive maintenance.
* **Disclaimer:** Indicative screening tool only. Final fleet sizing requires verified CAD travel paths, floor flatness (FM2), Wi-Fi coverage audit, and WMS/WCS interface validation.

---

## About the Author
**Vamsi Manchiraju** — Principal Technical Solutions Manager & Founder at [IntraLogicAI](https://www.intralogicai.com) (Coventry, UK).  
16+ years delivering ASRS, AGV/AMR, shuttle, and automotive plant logistics systems across the UK and Middle East.
