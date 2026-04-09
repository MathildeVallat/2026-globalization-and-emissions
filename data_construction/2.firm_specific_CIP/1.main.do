************************************************************
************************** MAIN ****************************
************************************************************

// This program executes all STATA code within the do/ folder.
// The program should be run after 0.pkl_to_dta.py

clear all

global path "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\codes\data_construction\2.firm_specific_CIP"
cd "$path"

capture log close
log using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP.log", replace text

disp "Starting master do-file execution"



// Get list of do files from subfolder /do

local dofiles : dir "do" files "*.do"



// Loop over each file

foreach file of local dofiles {
	
	disp "Running `file'"
	quietly capture do "do/`file'"
	cd "$path"
	if _rc != 0 {
	disp "ERROR in do/`file' (return code `_rc')"
	log close
	exit _rc
	}
}

disp "All do files completed without errors"

log close