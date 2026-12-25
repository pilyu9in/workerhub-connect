"""Compare WORKERHUB text rates. Only the public price list is requested."""
import argparse
import json
from decimal import Decimal
from urllib.request import urlopen

PRICES = "https://workerhub.cc/worker-api/v1/prices"


def estimate(model, input_tokens, output_tokens):
    high = model.get("highContextPrices")
    rates = high if high and input_tokens >= high["threshold"] else model
    factor = 1 - Decimal(model.get("discountPercent", 0)) / 100
    total = input_tokens * rates["input"] + output_tokens * rates["output"]
    return Decimal(total) * factor / 1_000_000


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_tokens", type=int, help="uncached input tokens")
    parser.add_argument("output_tokens", type=int, help="billable output tokens")
    args = parser.parse_args()
    if min(args.input_tokens, args.output_tokens) < 0:
        parser.error("Token counts cannot be negative")
    try:
        with urlopen(PRICES, timeout=10) as response:
            catalog = json.load(response, parse_float=Decimal)
        rows = sorted(
            (estimate(m, args.input_tokens, args.output_tokens), m["model"])
            for m in catalog if m["modelType"] == "TEXT_MODEL"
        )
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Could not read public rates: {error}\n")
    if not rows:
        parser.exit(1, "No text models available.\n")
    print("One request in RUB, excluding cache and personal discounts:")
    for cost, model in rows:
        print(f"{cost:12.6f}  {model}")
    print("An agent task can make several requests. Model token limits still apply.")


if __name__ == "__main__":
    main()
