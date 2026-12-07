from threading import *
from time import sleep


def display():
    for c in range(65, 91):
        print(chr(c))
        sleep(1)


## mutex
def string_display(value):
    l.acquire()
    for ch in value:
        print(ch)
        sleep(1)
    l.release()


if __name__ == "__main__":
    # t = Thread(target=display, name="print ascii")
    # t.start()
    #
    # for i in range(1, 20):
    #     print(i)
    #
    # t.join()

    l = Lock()
    t1 = Thread(target=string_display, args=("HELLO WORLD",))
    t2 = Thread(target=string_display, args=("you are welcome",))

    t1.start()
    t2.start()

    t1.join()
    t2.join()
