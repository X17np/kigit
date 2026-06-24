import argparse
import sys
import glob

from kigit.Schema_Parser import Compare_Schema as cs
from kigit.FileFinder import findfile

def main():
    parser = argparse.ArgumentParser(description="A tool to get the diff of KiCad files.")
    parser.add_argument("c1", type=str, help="Optional. Identifier of the first commit. Will use HEAD if not specified", default=None, nargs="?")
    parser.add_argument("c2", type=str, help="Optional. Identifier of the second commit.", default=None, nargs="?")
    parser.add_argument("--file", type=str, help="Optional, will choose file in working directory if not specified. Name of the file to compare without extension. (example.kicad_sch -> example)")
    args = parser.parse_args()

    file = args.file

    if args.file == None:
        files = glob.glob("**/*.kicad_sch", recursive=True)
        print(files)
        if len(files) == 1:
            file = files[0]
        else:
            file = findfile()

    if file == None:
        print("Error: No file specified and no valid KiCad Project found for automatic selection.")
        sch_files = glob.glob("**/*.kicad_sch", recursive=True)
        
        if sch_files:
            print("List of valid KiCad schematic files in current directory:")
            for i, sch in enumerate(sch_files, start=1):
                print(f"{i} - {sch}")
                
            sch_num = input("Enter number of file to select or anything else to exit: ")
            
            if sch_num.isdigit() and 1 <= int(sch_num) <= len(sch_files):
                selected_file = sch_files[int(sch_num) - 1].replace(".kicad_sch", "")
                print(cs.main(args.c1, args.c2, selected_file), end="")
            else:
                print("Exiting.")
        else:
            print("Error: No valid KiCad Schematic found for manual selection.")

    else:
        file = file.replace(".kicad_sch", "")
        print(cs.main(args.c1, args.c2, file), end="")

if __name__ == "__main__":
    sys.exit(main())