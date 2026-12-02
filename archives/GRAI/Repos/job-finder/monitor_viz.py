# ponytail: stubs (same as original — pipeline not yet implemented)


def get_metrics(db_path: str = "offers.db") -> dict:
    raise NotImplementedError("Pipeline depends on earlier stages.")


def analyze_process(metrics: dict) -> str:
    raise NotImplementedError("KPI definitions needed first.")


def visualize(metrics: dict) -> None:
    raise NotImplementedError("Dashboard framework needed.")


if __name__ == "__main__":
    print("monitor_viz.py: ok (stubs only)")
