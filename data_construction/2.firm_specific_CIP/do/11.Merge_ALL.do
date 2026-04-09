*****************************************************************************
*************************** CESS/CIP - Merge *********************************
*****************************************************************************


*------------------
*Merge CIP and main
*------------------

use "I:\Workdata\706651\users\August\Projects\TradeAndEmissions\Offshoring\Sample_selection\output\main.dta", clear

merge 1:1 CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP\4.CIP_it.dta", keepusing(CIP_it) keep(master match)

tab _merge
replace CIP_it = 0 if missing(CIP_it)
drop _merge

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/11.main_CIP_it.dta", replace

*------------------------
* Merge CES and CIP_main
*------------------------

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/11.main_CIP_it.dta", clear

merge m:1 CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP\5.CESS_it.dta", keep(master match)
replace CESS_it = 0 if missing(CESS_it)
drop _merge


*-----------
* Merge NMS
*-----------
count
merge m:1 CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP\10.main_NMS_IP_ESS.dta", keep(master match)
drop _merge





count
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/11.main_CIP_CESS.dta", replace

gen is_zero_CESS = (CESS_it == 0)
summarize is_zero_CESS
gen is_zero_CIP = (CIP_it == 0)
summarize is_zero_CIP
drop is_zero_CESS is_zero_CIP