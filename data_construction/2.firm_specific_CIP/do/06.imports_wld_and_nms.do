*****************************************************************************
********************** NMS IP - IMPORTS WLD and NMS *************************
*****************************************************************************




*Creating a dataset containing all years

clear
tempfile master

save `master', emptyok

forvalues y = 1995/2016 {
	use "I:\Workdata\706651\data\trade/import`y'.dta", clear
	gen year = `y'
	gen hs6 = substr(vare, 1, 6)
	append using `master'
	save `master', replace
}

use `master', clear
keep cvrnr hs6 land vrd year
recast int year
drop if missing(real(hs6))
destring hs6, replace
recast double hs6
destring cvrnr, replace
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/6.imports_hs6_allyears.dta", replace

*Creating a dataset with: year hs6 cvrnr imp_nms imp_nms_i imp_world  imp_world_i

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/6.imports_hs6_allyears.dta", clear
tempfile base
save `base'

use `base', clear
collapse (sum) imp_world = vrd, by(year hs6)
tempfile world
save `world'

use `base', clear
collapse (sum) imp_world_i = vrd, by(year hs6 cvrnr)
tempfile world_i
save `world_i'


use `base', clear
keep if inlist(land, 53, 54, 55, 60, 61, 63, 64, 66, 68, 46, 600, 91)
collapse (sum) imp_nms = vrd, by(year hs6)
tempfile nms
save `nms'

use `base', clear
keep if inlist(land, 53, 54, 55, 60, 61, 63, 64, 66, 68, 46, 600, 91)
collapse (sum) imp_nms_i = vrd, by(year hs6 cvrnr)
tempfile nms_i
save `nms_i'

use `world_i', clear

merge m:1 year hs6 using `world', nogen
merge 1:1 year hs6 cvrnr using `nms_i', nogen
merge m:1 year hs6  using `nms', nogen

foreach var in imp_nms imp_nms_i {
	replace `var'=0 if missing(`var')
}

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/6.imports_cvrnr_hs6_allyears.dta", replace
