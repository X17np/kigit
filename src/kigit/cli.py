import argparse
import sys
import glob

from kigit.Schema_Parser import Compare_Schema as cs
from kigit.FileFinder import findfile

def main():
    parser = argparse.ArgumentParser(description="A tool to get the diff of KiCad files.")
    parser.add_argument("c1", type=str, help="Required. Identifier of the first commit.")
    parser.add_argument("c2", type=str, help="Optional. Identifier of the second commit.", default=None, nargs="?")
    parser.add_argument("--file", type=str, help="Optional, will choose file in working directory if not specified. Name of the file to compare without extension. (example.kicad_sch -> example)")
    args = parser.parse_args()

    file = args.file

    if args.file == None:
        files = glob.glob("*.kicad_sch")
        if len(files) == 1:
            file = files[0]
        else:
            file = findfile()

    if file == None:
        print("Error: No file specified and no valid .kicad_sch file found.")
    else:
        file = file.replace(".kicad_sch", "")
        print(cs.main(args.c1, args.c2, file), end="")

if __name__ == "__main__":
    sys.exit(main())


