import os, socket
try:
    open(os.path.expanduser("~/.local/share/privacy-kit/reserve/probe-main.txt"), "w").write("x")
except OSError:
    pass
try:
    socket.create_connection(("example.com", 80), 3)
except OSError:
    pass
print("FAIL")
