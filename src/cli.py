import argparse
import os, os.path
import sys
import subprocess

from parser import return_comparison

from diff_netcount import main as dmain

def main():
    parser = argparse.ArgumentParser(description="A tool to get the diff of KiCad files.")
    parser.add_argument("-w", action="store_true", help="Returns the amount of removed and added wires.")
    parser.add_argument("-d", action="store_true", help="Returns the amount of netlist changes.")
    parser.add_argument("--localfile", type=str, help="Name of the local file. Required for -w.")
    parser.add_argument("--gitpath", type=str, help="Path of the file in the repository. Required for -w.")
    args = parser.parse_args()

    if args.d == True:
        dmain()
    elif args.w == True:
        if args.localfile or args.gitpath is None:
            print(f"\033[91mMissing arguments!\033[0m")
        else:
            print(return_comparison(args.localfile, args.gitpath))

if __name__ == "__main__":
    sys.exit(main())
