# ============================================================
#  GREEDY ALGORITHM — Selection Sort
#  Topic: Apply Greedy Algorithms in Programming (Python)
#
#  GREEDY STRATEGY:
#  In each pass, greedily SELECT the minimum element from
#  the remaining unsorted portion and place it in position.
# ============================================================

def selection_sort(arr):
    n = len(arr)
    for i in range(n):
        # GREEDY CHOICE: find the minimum in unsorted portion
        min_index = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_index]:
                min_index = j
        arr[i], arr[min_index] = arr[min_index], arr[i]
        print(f"  Pass {i+1}: {arr}  <- placed {arr[i]} at index {i}")
    return arr

if __name__ == "__main__":
    data = [64, 25, 12, 22, 11]
    print(f"Original : {data}\n")
    sorted_data = selection_sort(data)
    print(f"\nSorted   : {sorted_data}")

# OUTPUT:
# Original : [64, 25, 12, 22, 11]
#   Pass 1: [11, 25, 12, 22, 64]  <- placed 11 at index 0
#   Pass 2: [11, 12, 25, 22, 64]  <- placed 12 at index 1
#   Pass 3: [11, 12, 22, 25, 64]  <- placed 22 at index 2
#   Pass 4: [11, 12, 22, 25, 64]  <- placed 25 at index 3
#   Pass 5: [11, 12, 22, 25, 64]  <- placed 64 at index 4
# Sorted   : [11, 12, 22, 25, 64]
