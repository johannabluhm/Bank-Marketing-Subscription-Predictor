from bank_marketing_pro.scripts import train_bank_marketing as t
from bank_marketing_pro.app import config

def main():
    # Make training fast for a local E2E smoke test
    config.RF_N_ESTIMATORS = 5
    config.TEST_SIZE = 0.2
    config.RANDOM_SEED = 0

    print("Loading dataset...")
    df = t.load_dataset()
    print(f"Dataset rows: {len(df)}")

    small = df.sample(n=200, random_state=0)
    print(f"Training on sample (200 rows) with RF_N_ESTIMATORS={config.RF_N_ESTIMATORS}")
    metrics = t.preprocess_and_train(small, config.MODEL_PATH, config.METADATA_PATH, random_state=0)
    print("Training finished. Metrics:", metrics)


if __name__ == "__main__":
    main()
