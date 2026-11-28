import argparse
import csv
import math
from dataclasses import dataclass
from typing import List


@dataclass
class WarehouseScenario:
    site_name: str
    target_pallets_per_hour: float
    avg_round_trip_meters: float
    robot_speed_mps: float = 1.2
    pick_drop_dwell_sec: float = 45.0
    congestion_factor: float = 1.15
    charging_availability: float = 0.85
    operating_hours_per_day: float = 16.0
    operating_days_per_year: int = 260
    capex_per_amr_gbp: float = 42000.0
    integration_and_infra_gbp: float = 65000.0
    annual_labour_saving_per_shift_gbp: float = 38000.0
    shifts_displaced_per_day: float = 2.0


def evaluate_fleet(scenario: WarehouseScenario) -> dict:
    """Calculates required AMR fleet size, utilization, CAPEX, and simple payback."""
    # 1. Pure travel + pick/drop cycle time (seconds)
    travel_time_sec = scenario.avg_round_trip_meters / scenario.robot_speed_mps
    base_cycle_sec = travel_time_sec + scenario.pick_drop_dwell_sec

    # 2. Apply real-world aisle congestion & handshake delay
    effective_cycle_sec = base_cycle_sec * scenario.congestion_factor

    # 3. Effective missions per hour per robot (accounting for charging/uptime)
    theoretical_missions_per_hr = 3600.0 / effective_cycle_sec
    net_missions_per_hr = theoretical_missions_per_hr * scenario.charging_availability

    # 4. Required fleet size (rounded up to whole physical units)
    raw_robots_needed = scenario.target_pallets_per_hour / net_missions_per_hr
    recommended_fleet = math.ceil(raw_robots_needed)

    # 5. Fleet utilization (%)
    fleet_utilization_pct = (raw_robots_needed / recommended_fleet) * 100.0

    # 6. Financial screening (CAPEX & simple payback)
    total_capex_gbp = (
        recommended_fleet * scenario.capex_per_amr_gbp
    ) + scenario.integration_and_infra_gbp
    annual_gross_savings_gbp = (
        scenario.annual_labour_saving_per_shift_gbp * scenario.shifts_displaced_per_day
    )
    simple_payback_years = (
        total_capex_gbp / annual_gross_savings_gbp
        if annual_gross_savings_gbp > 0
        else float("inf")
    )

    return {
        "site_name": scenario.site_name,
        "target_pph": scenario.target_pallets_per_hour,
        "effective_cycle_sec": round(effective_cycle_sec, 1),
        "net_pph_per_amr": round(net_missions_per_hr, 2),
        "raw_fleet": round(raw_robots_needed, 2),
        "recommended_fleet": recommended_fleet,
        "utilization_pct": round(fleet_utilization_pct, 1),
        "total_capex_gbp": round(total_capex_gbp, 0),
        "annual_savings_gbp": round(annual_gross_savings_gbp, 0),
        "payback_years": round(simple_payback_years, 2),
    }


def print_report(results: List[dict]) -> None:
    print("\n" + "=" * 92)
    print("INTRALOGICAI | VENDOR-NEUTRAL AMR / AGV FLEET SIZING & CAPEX SCREENING REPORT")
    print("=" * 92)
    header = (
        f"{'Site / Scenario':<28} {'Target':>7} {'Cycle':>7} {'Net/AMR':>8} "
        f"{'Fleet':>6} {'Util%':>7} {'Est. CAPEX':>12} {'Payback':>8}"
    )
    print(header)
    print("-" * 92)
    for r in results:
        print(
            f"{r['site_name']:<28} "
            f"{r['target_pph']:>5.0f}/h "
            f"{r['effective_cycle_sec']:>6.1f}s "
            f"{r['net_pph_per_amr']:>6.2f}/h "
            f"{r['recommended_fleet']:>6d} "
            f"{r['utilization_pct']:>6.1f}% "
            f"£{r['total_capex_gbp']:>10,.0f} "
            f"{r['payback_years']:>6.2f}y"
        )
    print("=" * 92 + "\n")


def load_from_csv(filepath: str) -> List[WarehouseScenario]:
    scenarios = []
    with open(filepath, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            scenarios.append(
                WarehouseScenario(
                    site_name=row["site_name"],
                    target_pallets_per_hour=float(row["target_pallets_per_hour"]),
                    avg_round_trip_meters=float(row["avg_round_trip_meters"]),
                    robot_speed_mps=float(row.get("robot_speed_mps", 1.2)),
                    pick_drop_dwell_sec=float(row.get("pick_drop_dwell_sec", 45.0)),
                    congestion_factor=float(row.get("congestion_factor", 1.15)),
                    charging_availability=float(row.get("charging_availability", 0.85)),
                    capex_per_amr_gbp=float(row.get("capex_per_amr_gbp", 42000.0)),
                    integration_and_infra_gbp=float(
                        row.get("integration_and_infra_gbp", 65000.0)
                    ),
                    annual_labour_saving_per_shift_gbp=float(
                        row.get("annual_labour_saving_per_shift_gbp", 38000.0)
                    ),
                    shifts_displaced_per_day=float(
                        row.get("shifts_displaced_per_day", 2.0)
                    ),
                )
            )
    return scenarios


def main():
    parser = argparse.ArgumentParser(
        description="IntraLogicAI AMR Fleet Sizing & ROI Screening Tool"
    )
    parser.add_argument(
        "--csv", type=str, help="Path to CSV file containing warehouse scenarios"
    )
    args = parser.parse_args()

    if args.csv:
        scenarios = load_from_csv(args.csv)
    else:
        scenarios = [
            WarehouseScenario(
                site_name="Midlands 3PL - Baseline",
                target_pallets_per_hour=45,
                avg_round_trip_meters=140,
                congestion_factor=1.15,
                shifts_displaced_per_day=2.0,
            ),
            WarehouseScenario(
                site_name="Midlands 3PL - Peak (+25%)",
                target_pallets_per_hour=56,
                avg_round_trip_meters=140,
                congestion_factor=1.22,
                shifts_displaced_per_day=2.0,
            ),
            WarehouseScenario(
                site_name="Auto Plant Line-Side Feed",
                target_pallets_per_hour=32,
                avg_round_trip_meters=210,
                robot_speed_mps=1.4,
                pick_drop_dwell_sec=35.0,
                congestion_factor=1.18,
                shifts_displaced_per_day=3.0,
            ),
        ]

    results = [evaluate_fleet(s) for s in scenarios]
    print_report(results)


if __name__ == "__main__":
    main()
