from pathlib import Path


text = Path(
    "tests/fixtures/default-optimization-admission-v3/grouped/target.txt"
).read_text(encoding="utf-8")
for token, name in (
    ("ALPHA", "test_alpha"),
    ("BETA", "test_beta"),
    ("GAMMA", "test_gamma"),
):
    if token not in text:
        print(f"FAIL: {name} (fake.Grouped.{name})")
print("Ran 3 tests")
