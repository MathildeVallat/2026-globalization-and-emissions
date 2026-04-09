*****************************************************************************
*************************** NMS ESS/CIP - Merge *********************************
*****************************************************************************



*------------------
*Merge CIP and main
*------------------

use "I:\Workdata\706651\users\August\Projects\TradeAndEmissions\Offshoring\Sample_selection\output\main.dta", clear

merge 1:1 CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP\8.NMSIP_it.dta", keepusing(NMSIP_it) keep(master match)

tab _merge
replace NMSIP_it = 0 if missing(NMSIP_it)
drop _merge

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/10.main_NMSIP_it.dta", replace

*------------------------
* Merge NMS_ES and NMS_IP_main
*------------------------

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/10.main_NMSIP_it.dta", clear

merge m:1 CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP\9.NMS_ESS_it.dta", keep(master match)
replace NMS_ESS_it = 0 if missing(NMS_ESS_it)
drop _merge

count
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/10.main_NMS_IP_ESS.dta", replace

gen is_zero_NMS_ESS = (NMS_ESS_it == 0)
summarize is_zero_NMS_ESS
gen is_zero_NMSIP = (NMSIP_it == 0)
summarize is_zero_NMSIP
drop is_zero_NMS_ESS is_zero_NMSIP