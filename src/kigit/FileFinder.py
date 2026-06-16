import os
import glob

def findfile():
    pro_files = glob.glob("*.kicad_pro")
    
    if not pro_files:
        return None
        
    base_name = os.path.splitext(pro_files[0])[0]
    main_sch = f"{base_name}.kicad_sch"
    
    if os.path.exists(main_sch):
        return main_sch
    return None