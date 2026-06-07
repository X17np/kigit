import argparse
import sys

from kigit.Schema_Parser import Compare_Schema as cs

def main():
    parser = argparse.ArgumentParser(description="A tool to get the diff of KiCad files.")
    parser.add_argument("--h1", type=str, help="Required. Hash value of the first commit.", required=True)
    parser.add_argument("--h2", type=str, help="Optional. Hash value of the second commit.", default=None)
    parser.add_argument("--file", type=str, help="Required. Name of the file to compare without extension. (example.kicad_sch -> example)", required=True)
    args = parser.parse_args()

    print(cs.main(args.h1, args.h2, args.file), end="")

if __name__ == "__main__":
    sys.exit(main())


