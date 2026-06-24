import os
import glob

def findfile():
    sch_files = glob.glob("**/*.kicad_sch", recursive=True)
    
    if len(sch_files) == 1:
        return sch_files[0]
        
    pro_files = glob.glob("**/*.kicad_pro", recursive=True)
    if pro_files:
        for pro in pro_files:
            base_name = os.path.splitext(pro)[0]
            main_sch = f"{base_name}.kicad_sch"
            
            if os.path.exists(main_sch):
                return main_sch
                
    if not sch_files:
        print("Error: No file specified and no valid KiCad Schematic found for manual selection.")
        return None

    print("Error: No file specified and no valid KiCad Project found for automatic selection.")
    print("List of valid KiCad schematic files in current directory:")
    
    for i, sch in enumerate(sch_files, start=1):
        print(f"{i} - {sch}")
        
    sch_num = input("Enter number of file to select or anything else to exit: ")
    
    if sch_num.isdigit() and 1 <= int(sch_num) <= len(sch_files):
        return sch_files[int(sch_num) - 1]
    else:
        print("Exiting.")
        return None