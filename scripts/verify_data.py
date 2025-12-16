import os

def verify_spider():
    base = "data/spider"
    required = [
        "train_spider.json",
        "dev.json",
        "tables.json",
        "database",
    ]
    print("\n--- Spider Dataset Check ---")
    for item in required:
        path = os.path.join(base, item)
        status = "OK" if os.path.exists(path) else "MISSING"
        print(f"{item:15s} : {status}")

def verify_bird():
    base = "data/bird"
    required_files = [
        "bird_train.json",
        "bird_dev.json",
        "bird_schema.json",
    ]
    required_dirs = [
        "databases",
    ]

    print("\n--- BIRD Dataset Check ---")
    for item in required_files:
        path = os.path.join(base, item)
        status = "OK" if os.path.isfile(path) else "MISSING"
        print(f"{item:15s} : {status}")

    for d in required_dirs:
        path = os.path.join(base, d)
        status = "OK" if os.path.isdir(path) else "MISSING"
        print(f"{d:15s} : {status}")

if __name__ == "__main__":
    verify_spider()
    verify_bird()

