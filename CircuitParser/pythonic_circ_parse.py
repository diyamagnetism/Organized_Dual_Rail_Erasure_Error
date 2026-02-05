
# go over and see  if reasonable--asked ChatGPT to convert C to python

import sys

MAX_LENGTH = 1000
QUBIT_MAX = 500
STACK_MAX = 5000

# States as Enum for clarity
from enum import Enum, auto
class State(Enum):
    TOP = auto()
    QUBIT = auto()
    PAULI_DET = auto()
    TICK = auto()
    CX = auto()
    MEAS = auto()
    HERALD_EM = auto()
    HERALD_ME = auto()
    E_DET = auto()
    ERROR = auto()

# Stack class
class Stack:
    def __init__(self):
        self.arr = []
        self.top = -1
    
    def is_empty(self):
        return self.top == -1
    
    def is_full(self):
        return self.top == STACK_MAX - 1
    
    def push(self, value):
        if self.is_full():
            print("Stack Overflow")
            return
        self.arr.append(value)
        self.top += 1
        print(f"Pushed {value} onto the stack")
    
    def pop(self):
        if self.is_empty():
            print("Stack Underflow")
            return -1
        popped = self.arr.pop()
        self.top -= 1
        print(f"Popped {popped} from the stack")
        return popped
    
    def peek(self):
        if self.is_empty():
            print("Stack is empty")
            return -1
        return self.arr[self.top]

# Helper functions
def put_and_reset(file_out, newline):
    file_out.write(newline)
    # No need to reset string in Python

def create_herald_line(e_err, qubit_list):
    # Construct string like "HERALDED_ERASURE (e_err) q1 q2 ..."
    herald_line = f"HERALDED_ERASURE ({e_err})"
    for q in qubit_list:
        herald_line += f" {q}"
    herald_line += "\n"
    return herald_line

def create_edet_line(edet_stack, abs_meas):
    curr_rec = (abs_meas + 1) - edet_stack.pop()
    edet_line = f"DETECTOR rec[-{curr_rec}]\n"
    return edet_line

def contains(value, lst):
    return value in lst

def get_meas_count(line):
    # Assuming measurements are space-separated tokens in line
    return len(line.strip().split())

def get_new_pauli_det_str(old_pauli_det_str, meas_to_edet, edet_to_meas, meas_num):
    # This function rewrites rec[...] numbers in the string by adding offsets.
    import re
    # Extract all rec[...] values, increment them, and reconstruct string
    
    def repl(match):
        rec_num = int(match.group(1))
        # Apply logic similar to C code; simplified here:
        new_rec = rec_num + meas_to_edet
        return f"rec[-{new_rec}]"
    
    new_str = re.sub(r"rec\[-(\d+)\]", repl, old_pauli_det_str)
    return new_str

def create_erasure_file(e_err, filename_in, filename_out, e_det_list):
    curr = State.QUBIT

    qubit_list = []
    edet_stack = Stack()
    meas_to_edet = 0
    edet_to_meas = 0
    abs_meas = 0
    meas_num = 0
    cx_count = 0

    with open(filename_in, 'r') as file_in, open(filename_out, 'w') as file_out:
        for line in file_in:
            newline = line
            # Remove trailing newline for easier processing
            line_stripped = line.strip()
            
            if curr == State.TOP:
                if "QUBIT" in line_stripped:
                    curr = State.QUBIT
                    # extract qubit number (assuming last char or token)
                    try:
                        qubit_num = int(line_stripped.split()[-1])
                        qubit_list.append(qubit_num)
                    except Exception:
                        pass
                    newline = line
                
                elif "DETECTOR" in line_stripped:
                    curr = State.PAULI_DET
                    newline = get_new_pauli_det_str(line, meas_to_edet, edet_to_meas, meas_num)
                
                elif "TICK" in line_stripped:
                    curr = State.HERALD_EM
                    newline = line
                
                elif "CX" in line_stripped:
                    curr = State.CX
                    newline = line
                
                elif "M" in line_stripped:
                    meas_num = get_meas_count(line)
                    abs_meas += meas_num
                    if contains(5, e_det_list):  # You might want to clarify this condition
                        curr = State.HERALD_ME
                    else:
                        curr = State.TOP
                    newline = line
                
                else:
                    newline = line
                
                file_out.write(newline)

            elif curr == State.QUBIT:
                if "QUBIT" not in line_stripped:
                    curr = State.TOP
                    herald_line = create_herald_line(e_err, qubit_list)
                    file_out.write(herald_line)
                    file_out.write(line)
                    qubit_list = []
                else:
                    try:
                        qubit_num = int(line_stripped.split()[-1])
                        qubit_list.append(qubit_num)
                    except Exception:
                        pass
                    file_out.write(line)

            elif curr == State.PAULI_DET:
                if "DETECTOR" not in line_stripped:
                    curr = State.TOP
                    file_out.write(line)
                else:
                    newline = get_new_pauli_det_str(line, meas_to_edet, edet_to_meas, meas_num)
                    file_out.write(newline)

            elif curr == State.CX:
                cx_count = (cx_count + 1) % 4
                if contains(cx_count, e_det_list):
                    curr = State.HERALD_EM
                else:
                    curr = State.TOP
                file_out.write(line)

            elif curr == State.HERALD_EM:
                curr = State.TOP
                file_out.write(line)
                for i in range(len(qubit_list)):
                    edet_stack.push(abs_meas + i)
                edet_to_meas += len(qubit_list)
                abs_meas += len(qubit_list)

            elif curr == State.HERALD_ME:
                curr = State.TOP
                file_out.write(line)
                for i in range(len(qubit_list)):
                    edet_stack.push(abs_meas + i)
                edet_to_meas += len(qubit_list)
                abs_meas += len(qubit_list)

            elif curr == State.E_DET:
                while not edet_stack.is_empty():
                    edet_line = create_edet_line(edet_stack, abs_meas)
                    file_out.write(edet_line)
                curr = State.TOP

            elif curr == State.ERROR:
                print("Oh no! This file is invalid :(")
                break

# Example usage
if __name__ == "__main__":
    e_err = 0.01
    input_file = "rotated_memory_z.txt"
    output_file = "output_stim.txt"
    e_det_list = [1, 3, 5]  # Example erasure detector list
    
    create_erasure_file(e_err, input_file, output_file, e_det_list)
