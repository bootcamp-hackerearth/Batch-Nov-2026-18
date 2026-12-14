
def read_file(filename):
    with open(filename, "r") as file:
        for line in file:
            yield line.strip()


# Create a sample file with 100 lines
with open("sample.txt", "w") as file:
    for number in range(1, 101):
        file.write(f"Python learning line {number}\n")


# Read the file using generator
print("Reading File:")

for line in read_file("sample.txt"):
    print(line)
