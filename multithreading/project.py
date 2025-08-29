import threading

ranges = [[10, 20], [1, 5], [70, 80], [27, 92], [0, 16]]
ranges_results = list()


# Sums the entire set of consecutive numbers
# given a range. E.g. Given 1-5, we perform
# 1+2+3+4+5 and get 15.
def consecutive_summer(a, b):
    total = 0
    solution_string = ""
    for i in range(a, b + 1):
        if i == b:
            solution_string += f"{i}"
        else:
            solution_string += f"{i}+"
        total += i
    solution_string += f"={total}"
    print(solution_string)
    ranges_results.append(total)


threads = list[threading.Thread]()

for r in ranges:
    # consecutive_summer(r[0], r[1])
    t = threading.Thread(target=consecutive_summer, args=(r[0], r[1]))
    t.start()
    threads.append(t)

for thread in threads:
    thread.join()

final_sum = 0
for result in ranges_results:
    final_sum += result

print("Results:", ranges_results)
print("Sum of range sums:", final_sum)
