****************************************
****************************************

*-----------Table C8 and C9------------*

*  Create final dataset to compute LR  *

****************************************
****************************************

/* Create dataset containing the following
- relevant firms 
- imports, sales and s_ik 
- second presample year // second year where firm is observed in VARS
- lambda + delta 
- sigma_ik 
- E_it^DK 
- e_k^CN // from emsint_pt_pkltodta, e_k(CN) = M_total

*/


***************************************************
***		Create master dataset before merging	***
***************************************************


// List the relevant firms

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/table11ds.dta", clear
*we use the dataset only to list the 2019 firms used in all computations
*and to get E_it = e_Y_it*Y_it which should be the same for OFF and CIP
keep CVRNR
duplicates drop CVRNR, force
tempfile firms
save `firms'


// Imports, sales and s_ik

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/firm_specific_CIP/4.year_cvrnr_hs6_CIP_it.dta", clear
rename shr_pre_hs6 s_ik
keep cvrnr hs6 year dom_sales imp_world imp_world_i imp_cn imp_cn_i s_ik first_firm_year


// Second_presample_year

gen second_presample_year = (first_firm_year + 1)
gen second_presample = (year == second_presample_year)
drop if year < second_presample_year
*we drop observations where year < second_presample_year
*because they are irrelevant for computing the leakage rates


// Lambda_delta

gen lambda_delta = (-3.3539) 


// Sigma_ik 

merge m:1 hs6 cvrnr using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/sigma_ik.dta"
*all observations from the using datase are matched.
drop if _merge == 2
*drop if we don't have import data and we only have data on sigma_ik
drop _merge dom_sales_total dom_sales_i_total


// Consistent names for merging

rename cvrnr CVRNR
recast double year
rename year AAR
tostring hs6, replace 


*******************************************************************
***		Merge master with relevant firms E_it and e_k_CN		***
*******************************************************************


// Restrict to the usual sample of the paper with 2019 firms

merge m:1 CVRNR using `firms', keep(match) nogen
distinct CVRNR 


// E_it^DK

merge m:1 CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/table11ds.dta", keepusing(domestic_M_total)
rename domestic_M_total E_it
drop if _merge == 1 & AAR != second_presample_year
*restrict to those 11 years but do keep if it's the presample year so that we don't have missing data for t0.
drop if _merge == 2
drop _merge


// Replace E_it by E_it-1 if missing

sort CVRNR hs6 AAR
by CVRNR hs6 (AAR), sort : gen E_it_lag = E_it[_n-1]
replace E_it = E_it_lag if missing(E_it)


// e_k^CN

merge m:1 hs6 AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/emsint_pt.dta"
rename M_total e_k_CN
drop exio_region
tab sigma_ik if _merge == 1 & 0.5 < s_ik
keep if _merge == 3

// Clean and save final dataset

drop _merge
drop first_firm_year
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/final.dta", replace


