from pathlib import Path
import yaml

def main():
    root = Path(__file__).resolve().parents[1]
    cfg_path = root / "configs" / "shared" / "mc_base.yaml"

    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    print("Sorora Lab MC runner")
    print("Loaded config:")
    for k, v in cfg.items():
        print(f"{k}: {v}")

if __name__ == "__main__":
    main()
