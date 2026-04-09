****************************************
****************************************

*-----------Table C8 and C9------------*

* 		 Compute  leakage rates  	   *

****************************************
****************************************


/* Compute the year-firm level leakage rates

- Start with the final LR dataset
- From this data, generate the variables at t0, the "baseline" 
- Compute year-firm level leakage rates

*/



use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/final.dta", clear

***************************************
***	 Generate "baseline" variables	***
***************************************


// Extract the value of the variables at t0

sort CVRNR hs6 AAR
preserve
keep if second_presample == 1
keep CVRNR hs6 AAR imp_world imp_world_i imp_cn imp_cn_i dom_sales
rename (imp_world imp_world_i imp_cn imp_cn_i dom_sales AAR) (imp_world_t0 imp_world_i_t0 imp_cn_t0 imp_cn_i_t0 dom_sales_t0 AAR_t0)
tempfile baseline
save `baseline'
restore

// Merge onto main dataset

merge m:1 CVRNR hs6 using `baseline', keep(match master) nogen 

***************************************
***		 Compute leakage rates		***
***************************************

gen d_M_CN = imp_cn - imp_cn_t0
gen d_M_CNi = imp_cn_i - imp_cn_i_t0
gen d_MW_D = (imp_world - imp_world_i + dom_sales) - (imp_world_t0 - imp_world_i_t0 + dom_sales_t0)


// Numerator

gen num_term = sigma_ik * e_k_CN * d_M_CN
preserve
collapse (sum) num_sum = num_term, by (CVRNR AAR)
tempfile numpart
save `numpart'
restore


// Denominator

gen denom_frac = ( (imp_cn-imp_cn_i) - (imp_cn_t0-imp_cn_i_t0) ) / d_MW_D
gen denom_term = s_ik * denom_frac
preserve
collapse (sum) denom_sum = denom_term, by (CVRNR AAR)
tempfile denompart
save `denompart'
restore


// Merge numerator, denominator and remaining necessary elements

use `numpart', clear
merge 1:1 CVRNR AAR using `denompart', nogen
count
merge 1:m CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/final.dta", keepusing(lambda_delta E_it second_presample_year)



// Generate L_it^CIP
count
gen L_it = num_sum/(-lambda_delta*E_it*denom_sum)


// Save to dataset with only year-firm observations
bysort CVRNR AAR : keep if _n== 1
isid CVRNR AAR

// drop if missing E_it (which is approx. every two years) and extreme values
drop if inlist(AAR, 1996, 1998, 2000, 2002, 2004, 2006, 2008, 2010, 2011, 2013, 2015)
sum L_it, d
scalar low = r(p1)
scalar high = r(p99)
display low
display high
drop if high < L_it 
drop if L_it < low

// Saving the final dataset
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/leakage_rates_final.dta", replace




