
import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SCRIPT_DIR  = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
DATA_DIR    = BACKEND_DIR / 'data'
WEIGHTS_DIR = BACKEND_DIR / 'models' / 'weights'

HISTORY_PATH = DATA_DIR / 'best_history.json'
PLOT_PATH    = DATA_DIR / 'best_training_curves.png'

sys.path.insert(0, str(BACKEND_DIR))
sys.path.insert(0, str(SCRIPT_DIR))

from train import run_training

BEST_CONFIG = dict(
    epochs      = 50,
    lr          = 0.01,
    lr_decay    = 1e-6,
    lr_period   = 0,
    batch_size  = 64,
    patience    = 5,
    workers     = 0,
    max_samples = 1000,
    no_cuda     = False,
    model_out   = str(WEIGHTS_DIR / 'cnn_best.pt'),
)


def plot_history(record: dict) -> None:
    history = record['history']
    epochs  = [h['epoch']      for h in history]
    t_loss  = [h['train_loss'] for h in history]
    v_loss  = [h['val_loss']   for h in history]
    t_acc   = [h['train_acc']  for h in history]
    v_acc   = [h['val_acc']    for h in history]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    fig.suptitle(f"Best Model Training — lr=0.01, batch=64, samples=1000",
                 fontsize=13, fontweight='bold')

    best_train_epoch = history[t_loss.index(min(t_loss))]['epoch']

    # Loss
    ax1.plot(epochs, t_loss, label='Train Loss', color='steelblue',  linewidth=2)
    ax1.plot(epochs, v_loss, label='Val Loss',   color='darkorange', linewidth=2, linestyle='--')
    ax1.axvline(x=best_train_epoch, color='gray', linestyle=':', linewidth=1,
                label=f"Min train loss ({min(t_loss):.4f})")
    ax1.set_title('Loss')
    ax1.set_xlabel('Epoch')
    ax1.set_ylabel('Loss')
    ax1.legend(fontsize=9)
    ax1.grid(True, alpha=0.3)

    # Accuracy
    ax2.plot(epochs, t_acc, label='Train Acc', color='steelblue',  linewidth=2)
    ax2.plot(epochs, v_acc, label='Val Acc',   color='darkorange', linewidth=2, linestyle='--')
    ax2.axvline(x=best_train_epoch, color='gray', linestyle=':', linewidth=1,
                    label=f"Test Acc: {record['test_acc']*100:.1f}%")
    ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f'{y*100:.0f}%'))
    ax2.set_title('Accuracy')
    ax2.set_xlabel('Epoch')
    ax2.set_ylabel('Accuracy')
    # ax2.plot([], [], ' ', label=f"Test Acc: {record['test_acc']*100:.1f}%")
    ax2.legend(fontsize=9, loc='upper left')
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(PLOT_PATH, dpi=150, bbox_inches='tight')
    print(f"Plot saved to: {PLOT_PATH}")


def main():
    args = argparse.Namespace(**BEST_CONFIG)

    print("Best configuration training run")
    print(f"  lr={BEST_CONFIG['lr']}, batch_size={BEST_CONFIG['batch_size']}, "
          f"max_samples={BEST_CONFIG['max_samples']}, epochs={BEST_CONFIG['epochs']}, "
          f"patience={BEST_CONFIG['patience']}")
    print(f"  Weights → {BEST_CONFIG['model_out']}\n")

    result = run_training(args)

    record = {
        'config':        BEST_CONFIG,
        'best_val_acc':  result['best_val_acc'],
        'test_acc':      result['test_acc'],
        'best_epoch':    result['best_epoch'],
        'stopped_early': result['stopped_early'],
        'history':       result['history'],
    }

    with open(HISTORY_PATH, 'w') as f:
        json.dump(record, f, indent=2)
    print(f"History saved to: {HISTORY_PATH}")

    plot_history(record)
    print(f"\nDone. Open: open backend/data/best_training_curves.png")


if __name__ == '__main__':
    main()
