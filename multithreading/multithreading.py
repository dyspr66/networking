# This program spawns three threads
import threading
import time

threads = list[threading.Thread]()


def the_thread_target_function(thread_name, count):
    for i in range(3):
        print(f"{thread_name}: {i}")
        time.sleep(0.2)  # shows i in order, but thread_name out of order


# make main thread run the target func
the_thread_target_function("[main]", 0)

# make 3 child threads to run the target func
names = ["a", "b", "c"]
for i in range(3):
    # make thread name
    name = f"[thread-{names[i]}]"

    # spawn new thread: make thread
    t = threading.Thread(
        target=the_thread_target_function, args=(name, i + 3)
    )  # must use 2 args for some reason
    # spawn new thread: run thread target
    t.start()

    # keep track of this new thread
    threads.append(t)

# have main thread wait for all threads to return before exiting itself.
for thread in threads:
    # have main thread tell child thread "ok I'll wait for you to be done"
    thread.join()
