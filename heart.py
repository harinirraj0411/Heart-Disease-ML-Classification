import time
import sys

message = [
    "💫 There’s magic in one name...",
    "💖 H  A  R  I  N  I 💖",
    "🌹 The code of my heart 💻❤️"
]

for line in message:
    for char in line:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(0.07)
    print()
    time.sleep(1)
