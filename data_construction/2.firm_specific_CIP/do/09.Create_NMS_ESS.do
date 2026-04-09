*****************************************************************************
******************** NMS - CREATE NMSES dataset  ****************************
*****************************************************************************



*-------------------
*BASELINE DATASET
*-------------------


use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/8.year_cvrnr_hs6_NMSIP_it.dta", clear

keep year cvrnr hs6 shr_pre_hs6

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.keys_shares.dta", replace


*-----------------------------
* Create WES_kt and world_ES
*----------------------------

* Clean
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.NMS_WES.dta", clear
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
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.WES_kt.dta", replace


*Clean and save world_ES
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/0.World_ES.dta", clear
destring hs6, replace
recast double hs6
recast int AAR
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.World_ES_kt.dta", replace


*--------------
* Merge
*--------------

*clean
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.keys_shares.dta", clear
rename year AAR
merge m:1 AAR hs6 using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.WES_kt.dta", keep(master match)
merge m:1 AAR hs6 using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.World_ES_kt.dta", keep(master match) nogen
replace WES_kt = 0 if missing(WES_kt)
replace world_ES = 0 if missing(WES_kt)
drop _merge

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.merged.dta", replace

*--------------
* Create NMS ES
*--------------

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.merged.dta", clear
// If world_ES == 0, then replace CESS with a missing value
gen NMS_ESS = WES_kt/world_ES if world_ES != 0
replace NMS_ESS =0 if world==0
gen share_x_NMS_ESS = shr_pre_hs6 * NMS_ESS
bysort AAR cvrnr: egen NMS_ESS_it = sum(share_x_NMS_ESS)
recast double share_x_NMS_ESS
recast double NMS_ESS_it
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.merged_with_NMS_ESS.dta", replace

duplicates drop AAR cvrnr, force
keep AAR cvrnr NMS_ESS_it
rename cvrnr CVRNR

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/9.NMS_ESS_it.dta", replace