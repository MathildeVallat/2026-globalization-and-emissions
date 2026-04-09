*****************************************************************************
******************** CES - CREATE CES dataset  ******************************
*****************************************************************************


*-------------------
*BASELINE DATASET
*-------------------


use "I:\Workdata\706651\users\Mathilde\3_CESS\CIP_firm_specific/output/4.year_cvrnr_hs6_CIP_it.dta", clear

keep year cvrnr hs6 shr_pre_hs6

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.keys_shares.dta", replace


*-----------------------------
* Create WES_kt and world_ES
*----------------------------

* Clean
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.Chinese_WES.dta", clear
drop if destination == "DK"
keep AAR hs6 shift 

*Gen WES
sort AAR hs6
egen double WES_kt = total(shift), by (AAR hs6)
duplicates drop AAR hs6, force
drop shift
destring hs6, replace
recast double hs6
recast int AAR

*Save result
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.WES_kt.dta", replace


*Clean and save world_ES
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/0.World_ES.dta", clear
destring hs6, replace
recast double hs6
recast int AAR
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.World_ES_kt.dta", replace


*--------------
* Merge
*--------------

*clean
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.keys_shares.dta", clear
rename year AAR
merge m:1 AAR hs6 using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.WES_kt.dta", keep(master match)
merge m:1 AAR hs6 using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.World_ES_kt.dta", keep(master match) nogen
replace WES_kt = 0 if missing(WES_kt)
replace world_ES = 0 if missing(WES_kt)
drop _merge

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.merged.dta", replace

*--------------
* Create CES
*--------------

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.merged.dta", clear
// If world_ES == 0, then replace CESS with a missing value
gen CESS = WES_kt/world_ES if world_ES != 0
replace CESS =0 if world==0
gen share_x_CESS = shr_pre_hs6 * CESS
bysort AAR cvrnr: egen CESS_it = sum(share_x_CESS)
recast double share_x_CESS
recast double CESS_it
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.merged_with_CESS.dta", replace

duplicates drop AAR cvrnr, force
keep AAR cvrnr CESS_it
rename cvrnr CVRNR

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/5.CESS_it.dta", replace