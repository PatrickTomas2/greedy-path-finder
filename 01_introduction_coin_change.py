# ============================================================
#  GREEDY ALGORITHM — Introduction: Coin Change Problem
#  Topic: Apply Greedy Algorithms in Programming (Python)
# ============================================================

def greedy_coin_change(amount, coins):
    coins = sorted(coins, reverse=True)   # Step 1: Sort largest → smallest
    result = []
    remaining = amount

    for coin in coins:
        while remaining >= coin:          # Step 2: Use this coin as much as possible
            result.append(coin)
            remaining -= coin             # Step 3: Reduce remaining amount

    return result

if __name__ == "__main__":
    amount = 41
    coins  = [25, 10, 5, 1]
    used = greedy_coin_change(amount, coins)
    print(f"Making change for : P{amount}")
    print(f"Coins used        : {used}")
    print(f"Total coins       : {len(used)}")

# OUTPUT:
# Making change for : P41
# Coins used        : [25, 10, 5, 1]
# Total coins       : 4
