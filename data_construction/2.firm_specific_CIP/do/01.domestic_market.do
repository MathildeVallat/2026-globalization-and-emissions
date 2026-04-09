*****************************************************************************
************************** CIP - DOMESTIC MARKET ****************************
*****************************************************************************


*Creating a dataset containing all years

clear
tempfile master

save `master', emptyok

forvalues y = 1995/2016 {
	use "I:\Workdata\706651\data\sales/sales_hs6_`y'.dta", clear
	append using `master'
	save `master', replace
}

use `master', clear
rename jurnr cvrnr
recast double hs6
recast double vrd
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.sales_hs6_allyears.dta", replace

*------------------------------------------------
*Computing dataset with cvrnr-hs6-year-dom_sales
*------------------------------------------------

// Now we have a dataset which shows, for each unique combination of cvrnr-hs6-year, the domestic sales (vrd) of that firm, that product, that year. 
// We want a dataset with 5 columns: year-cvrnr-hs6-dom_sales-dom_val_i.
// Regarding the first 3 columns, we want that for each cvrnr, we have, for each hs6 ever associated with that firm, all unique combinations of that cvrnr with that hs6 and years (from 1995 to 2016).
// The forth column should be at the product-year level and be the sum of vrd across cvrnr and year. If there are no sales, dom_sales = 0, not missing.


*Save firm lvl sales for later merge
collapse (sum) vrd, by(year hs6 cvrnr)
rename vrd dom_val_i
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.firm_sales.dta", replace

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.sales_hs6_allyears.dta", clear

*Get all unique hs6 codes ever produced by each firm
preserve
keep cvrnr hs6
duplicates drop
tempfile firm_products
save `firm_products'
restore

*Create dataset with all years from 1995 to 2016
clear
set obs 22
gen year = 1994 + _n
tempfile years
recast int year
save `years'

*Create all combinations of (cvrnr, hs6, years)
use `firm_products', clear
cross using `years' //creates full set: cvrnr x hs6 x year
tempfile all_combinations
save `all_combinations'

*Collapse vrd to year-hs6 level for dom_sales
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.sales_hs6_allyears.dta", clear
collapse (sum) dom_sales=vrd, by (year hs6)
tempfile domsales
save `domsales'

*Merge dom_sales into full combination
use `all_combinations', clear
merge m:1 year hs6 using `domsales'
replace dom_sales = 0 if missing(dom_sales)

*Merge firm lvl sales
merge 1:1 year hs6 cvrnr using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.firm_sales.dta", nogen
replace dom_val_i = 0 if missing(dom_val_i)

*Clean and sort
sort cvrnr hs6 year
drop _merge

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.cvrnr_hs6_year_domsales.dta", replace
