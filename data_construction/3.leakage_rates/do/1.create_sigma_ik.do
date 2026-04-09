****************************************
****************************************

*-----------Table C8 and C9------------*

* 	 Create sigma_ik to compute LR 	   *

****************************************
****************************************

/* Create dataset with CVRNR hs6 sigma_ik
- start with data on year-firm-product sales
- aggregate over the years to get firm-product sales
- generate sigma_ik = sales_ik / sales_k
*/


use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.cvrnr_hs6_year_domsales.dta", clear
rename dom_val_i dom_sales_i


/* Sanity check for the data
CHECK THAT SUM OF DOM_SALES_I OVER CVRNR EQUALS DOM_SALES : VALIDATED
bysort hs6 year : egen dom_sales_i_sum = total(dom_sales_i)
gen check = (dom_sales_i_sum == dom_sales)
tab check
*/


***************************************
***		Aggregate over the years	***
***************************************


// Save original sales data

tempfile orig hs6tot
save `orig', replace


// Product level domestic sales across all years

bysort hs6 year: assert dom_sales == dom_sales[1]
*check that for each hs6-year combination, dom_sales is constant
bysort hs6 year : gen byte tag_hs6yr = _n == 1
*create a tage to mark the first observation per hs6-year group
gen dom_sales_once = dom_sales if tag_hs6yr
*keep dom_sales only once per hs6-year group
collapse (sum) dom_sales_total = dom_sales_once, by(hs6)
*aggregate across all years for each hs6
save `hs6tot', replace


// Firm-product level domestic sales across all years

use `orig', clear
bysort cvrnr hs6 : egen dom_sales_i_total = total(dom_sales_i)
*aggregate across all years for each cvrnr-hs6 group
keep cvrnr hs6 dom_sales_i_total


// Merge both datasets and clean

merge m:1 hs6 using `hs6tot'
drop _merge
sort hs6 cvrnr 
bysort hs6 cvrnr : gen byte tag = _n == 1
drop if tag != 1
*keep only one observation per hs6-cvrnr pair

// Sanity check for the data, CHECK THAT THE AGGREGATION WENT WELL : VALIDATED
bysort hs6 : egen dom_sales_i_total_sum = total(dom_sales_i_total)
gen check = (dom_sales_i_total_sum == dom_sales_total)
tab check
gen diff = dom_sales_total - dom_sales_i_total_sum if check == 0
gen diff_pct = (diff/dom_sales_total) *100 if check == 0
sum diff_pct if check == 0, d


*******************************
***		Generate sigma_ik	***
*******************************

gen sigma_ik = dom_sales_i_total / dom_sales_total
bysort hs6 : egen sigma_ik_sum = total(sigma_ik)
tab sigma_ik_sum
*Verify that the sum equals to one


// Clean and save sigma_ik data

keep cvrnr hs6 dom_sales_total dom_sales_i_total sigma_ik
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data/sigma_ik.dta", replace


