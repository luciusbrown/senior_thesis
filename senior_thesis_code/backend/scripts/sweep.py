
import argparse
import json
import sys
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
DATA_DIR    = BACKEND_DIR / 'data'
SWEEP_WEIGHTS_DIR = BACKEND_DIR / 'models' / 'sweep_weights'

RESULTS_JSON = DATA_DIR / 'sweep_results.json'
RESULTS_PNG  = DATA_DIR / 'sweep_results.png'

sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(SCRIPT_DIR))
from train import run_training  # noqa: E402  (local import after path setup)

# ---------------------------------------------------------------------------
# Sweep configuration
# ---------------------------------------------------------------------------

# Baseline — all non-swept params stay fixed at these values
BASELINE = dict(
    epochs      = 30,
    lr          = 1e-3,
    lr_decay    = 1e-6,
    lr_period   = 0,       # 0 → same as epochs inside run_training
    batch_size  = 64,
    patience    = 5,
    workers     = 0,
    max_samples = 200,     # per-run sample cap for speed; set None for full dataset
    no_cuda     = False,
    model_out   = None,    # will be overridden per run
)

# One-at-a-time grid — vary each param independently
GRID = {
    'epochs':    [10, 15, 20],
    'lr':        [1e-4, 1e-3, 1e-2],
    'lr_decay':  [1e-6, 1e-4],
    'lr_period': [10, 30],
}

# Human-readable labels for the plot axes
PARAM_LABELS = {
    'epochs':    'Epochs',
    'lr':        'Learning Rate',
    'lr_decay':  'LR Decay (eta_min)',
    'lr_period': 'LR Period (T_max, epochs)',
}

# Use log scale on x-axis for these params
LOG_SCALE_PARAMS = {'lr', 'lr_decay'}


# ---------------------------------------------------------------------------
# Helper: build an argparse.Namespace from a dict
# ---------------------------------------------------------------------------

def _make_args(**kwargs) -> argparse.Namespace:
    """Build an argparse.Namespace from keyword arguments."""
    return argparse.Namespace(**kwargs)


# ---------------------------------------------------------------------------
# Run a single training job
# ---------------------------------------------------------------------------

def run_one(param_name: str, param_value, run_idx: int) -> dict:
    cfg = dict(BASELINE)
    cfg[param_name] = param_value

    # Save sweep weights to a dedicated subdirectory so they don't overwrite
    # the production model weights
    SWEEP_WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    safe_val = str(param_value).replace('.', 'p').replace('-', 'n')
    weights_path = SWEEP_WEIGHTS_DIR / f"{param_name}_{safe_val}.pt"
    cfg['model_out'] = str(weights_path)

    args = _make_args(**cfg)

    print(f"\n{'='*62}")
    print(f"[Sweep run {run_idx}] {param_name} = {param_value}")
    print(f"{'='*62}")

    result = run_training(args)
    result['sweep_param']  = param_name
    result['sweep_value']  = param_value
    result['sweep_run_idx'] = run_idx
    return result


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def plot_results(all_results: list[dict]) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))
    fig.suptitle('Hyperparameter Sensitivity — GerrymanderingCNN', fontsize=14, fontweight='bold')

    param_order = ['epochs', 'lr', 'lr_decay', 'lr_period']

    for ax, param in zip(axes.flat, param_order):
        runs = [r for r in all_results if r['sweep_param'] == param]
        runs.sort(key=lambda r: r['sweep_value'])

        xs        = [r['sweep_value']  for r in runs]
        val_accs  = [r['best_val_acc'] for r in runs]
        test_accs = [r['test_acc']     for r in runs]

        has_test = any(t >= 0 for t in test_accs)

        ax.plot(xs, val_accs,  marker='o', label='Val Acc',  color='steelblue',  linewidth=2)
        if has_test:
            clean_test = [t if t >= 0 else float('nan') for t in test_accs]
            ax.plot(xs, clean_test, marker='s', label='Test Acc', color='darkorange', linewidth=2)

        # Mark baseline
        baseline_val = BASELINE[param]
        # lr_period 0 means "same as epochs" — mark 30 visually
        if param == 'lr_period' and baseline_val == 0:
            baseline_val = BASELINE['epochs']
        ax.axvline(x=baseline_val, color='gray', linestyle='--', linewidth=1,
                   label=f'Baseline ({baseline_val})')

        ax.set_xlabel(PARAM_LABELS[param])
        ax.set_ylabel('Accuracy')
        ax.set_ylim(0, 1.05)
        ax.set_title(PARAM_LABELS[param])
        ax.legend(fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.yaxis.set_major_formatter(ticker.PercentFormatter(xmax=1, decimals=0))

        if param in LOG_SCALE_PARAMS:
            ax.set_xscale('log')

    plt.tight_layout()
    plt.savefig(RESULTS_PNG, dpi=150, bbox_inches='tight')
    print(f"\nPlot saved to: {RESULTS_PNG}")
    plt.show()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def save_results(all_results: list[dict]) -> None:
    """Write collected results to JSON (called after every run)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_JSON, 'w') as f:
        json.dump(all_results, f, indent=2)


def print_summary(all_results: list[dict]) -> None:
    print(f"\n{'Param':<12}  {'Value':>10}  {'Val Acc':>8}  {'Test Acc':>9}  {'Best Ep':>8}  {'Early?':>6}")
    print("-" * 60)
    for r in all_results:
        test_str = f"{r['test_acc']:.3f}" if r['test_acc'] >= 0 else "  n/a"
        print(f"{r['sweep_param']:<12}  {str(r['sweep_value']):>10}  "
              f"{r['best_val_acc']:>8.3f}  {test_str:>9}  "
              f"{r['best_epoch']:>8}  {'yes' if r['stopped_early'] else 'no':>6}")


def main():
    import argparse as _ap
    parser = _ap.ArgumentParser(description="Hyperparameter sweep for GerrymanderingCNN")
    parser.add_argument('--resume', action='store_true',
                        help='Skip param/value combos already in sweep_results.json.')
    cli = parser.parse_args()

    total_runs = sum(len(v) for v in GRID.values())
    print(f"Starting hyperparameter sweep: {total_runs} training runs")
    print(f"Baseline config: {BASELINE}\n")
    print("Tip: press Ctrl+C at any time — completed runs are saved after each one.\n")

    # Load prior results if resuming
    all_results = []
    done_keys = set()
    if cli.resume and RESULTS_JSON.exists():
        with open(RESULTS_JSON) as f:
            all_results = json.load(f)
        done_keys = {(r['sweep_param'], r['sweep_value']) for r in all_results}
        print(f"Resuming — {len(done_keys)} runs already complete, skipping them.\n")

    run_idx = len(all_results) + 1

    try:
        for param_name, values in GRID.items():
            for value in values:
                if (param_name, value) in done_keys:
                    print(f"[Skipping {param_name}={value} — already done]")
                    continue
                result = run_one(param_name, value, run_idx)
                all_results.append(result)
                save_results(all_results)
                print(f"[Saved {len(all_results)}/{total_runs} runs to {RESULTS_JSON}]")
                run_idx += 1
    except KeyboardInterrupt:
        print(f"\n\nInterrupted after {len(all_results)} / {total_runs} runs.")
        if all_results:
            save_results(all_results)
            print(f"Results saved to: {RESULTS_JSON}")

    if not all_results:
        print("No completed runs to report.")
        return

    print(f"\nResults saved to: {RESULTS_JSON}")
    print_summary(all_results)

    # Only plot params that have at least 2 data points
    plottable = {p for r in all_results for p in [r['sweep_param']]}
    if any(sum(1 for r in all_results if r['sweep_param'] == p) >= 2 for p in plottable):
        plot_results(all_results)
    else:
        print("Not enough data points to plot yet (need ≥ 2 runs per parameter).")


if __name__ == '__main__':
    main()
