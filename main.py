import random, time, threading
from timeit import default_timer as t
LOWER_NUM = 1
UPPER_NUM = 10000
BUFFER_SIZE = 100
MAX_COUNT = 10000
buffer = [0] * BUFFER_SIZE
index1 = index2 = count = total = 0 #index1 = in index, index2 = out index
mutex = threading.Lock()
is_available = threading.Condition(mutex) # ensures no overfill
has_items = threading.Condition(mutex) # ensures no use on empty buffer
running = True

#Initialize the 3 text files
with open("all.txt", "w") as initialize:
    initialize.write("")
with open("even.txt", "w") as initialize:
    initialize.write("")
with open("odd.txt", "w") as initialize:
    initialize.write("")

# Process P0 - Random number generator
def producer():
    global index1, index2, count, total, generated
    while True:
        generated = random.randint(LOWER_NUM, UPPER_NUM) # generates a random number
        with is_available:
            while count == BUFFER_SIZE:
                is_available.wait() # Waits as the buffer is full
                
            buffer[index1] = generated
            m = str(generated)
            with open("all.txt", "a") as f:
                f.write(m)
                f.write("\n")
            index1 = (index1 + 1) % BUFFER_SIZE
            count += 1
            total += 1
            
            has_items.notify() # Buffer has item
        if total >= 10000:
            print("Process 1 completed")
            break

# Process P1 - Odd
def odd_writer():
    global index1, index2, count, total, generated
    while True:
        with has_items:
            while count == 0:
                has_items.wait() # empty buffer
                
            item = buffer[-1]
            if item % 2 == 1:
                odd_number = buffer.pop()
                buffer.insert(0, generated)
                with open("odd.txt", "a") as f:
                    f.write(str(odd_number))
                    f.write("\n")
            else:
                buffer.pop()
                buffer.insert(0, generated)
            index2 = (index2 + 1) % BUFFER_SIZE
            count -= 1
                
            is_available.notify() # Buffer has space
        if total >= 10000:
            print("Process 2 completed")
            break
                  

# Process P2 - Even
def even_writer():
    global index1, index2, count, total, generated
    while True:
        with has_items:
            while count == 0:
                has_items.wait() # empty buffer
                    
            item = buffer[-1]
            if item % 2 == 0 and item > 0:
                even_number = buffer.pop()
                buffer.insert(0, generated)
                with open("even.txt", "a") as f:
                    f.write(str(even_number))
                    f.write("\n")
                index2 = (index2 + 1) % BUFFER_SIZE
                count -= 1
            else:
                buffer.pop()
                buffer.insert(0, generated)
                    
            is_available.notify() # Buffer has space
            if total >= 10000:
                print("Process 3 completed")
                break

start = time.time()

thread1 = threading.Thread(target=producer)
thread2 = threading.Thread(target=odd_writer)
thread3 = threading.Thread(target=even_writer)

thread1.start()
thread2.start()
thread3.start()
thread1.join()
thread2.join()
thread3.join()

end = time.time()
print(f"Runtime: {end - start} seconds")