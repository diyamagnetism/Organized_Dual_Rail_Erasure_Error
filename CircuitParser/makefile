CC = gcc
CFLAGS = -std=c17 -pedantic -Wall -g3

ifeq ($(OS),Windows_NT)
	SHARED_LIB = libparse_circ.dll
	SHARED_FLAGS = -shared
	LDFLAGS = -L. -Wl,--enable-auto-import
	CLEAN = del /Q *.o *.dll ParseCirc.exe 2>nul || exit 0
else
	SHARED_LIB = libparse_circ.so
	SHARED_FLAGS = -shared -fPIC
	LDFLAGS = -L. -Wl,-rpath=.
	CLEAN = rm -f *.o *.so ParseCirc
endif

.PHONY: all clean

all: ParseCirc

parse_circ.o: parse_circ.c parse_circ.h
	$(CC) $(CFLAGS) -c parse_circ.c -o parse_circ.o

$(SHARED_LIB): parse_circ.o
	$(CC) $(CFLAGS) $(SHARED_FLAGS) -o $(SHARED_LIB) parse_circ.o

ParseCirc: erase_runner.c $(SHARED_LIB)
	$(CC) $(CFLAGS) erase_runner.c $(LDFLAGS) -lparse_circ -o ParseCirc

clean:
	$(CLEAN)