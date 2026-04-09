*****************************************************************************
************ NMS IP - Merge domsales and imports data ***********************
*****************************************************************************


*-------
*Merge
*-------

*Prep unique hs6-year table with imp_world and imp_nms
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/6.imports_cvrnr_hs6_allyears.dta", clear
keep year hs6 imp_nms imp_world
duplicates drop year hs6, force
tempfile product_imports
save `product_imports'

*Load data
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.cvrnr_hs6_year_domsales.dta", clear

*Merge imp_nms imp_world at hs6 year level
merge m:1 year hs6 using `product_imports', keep(master match)
drop _merge

*Merge imp_nmz_i and imp_world_i at hs6 year cvrnr level
merge 1:1 year hs6 cvrnr using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/6.imports_cvrnr_hs6_allyears.dta", keepusing(imp_nms_i imp_world_i) keep(master match)

*clean
foreach var in imp_world imp_nms imp_world_i imp_nms_i {
	replace `var' = 0 if missing(`var')
}
drop _merge
sort cvrnr hs6 year

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/7.domsales_imports_cvrnr_hs6_allyears.dta", replace


*-------
*Add CIP
*-------


*Load data
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/7.domsales_imports_cvrnr_hs6_allyears.dta", clear

gen denom = imp_world-imp_world_i+dom_sales
gen ip_ikt = .
replace ip_ikt = (imp_nms-imp_nms_i)/denom if denom != 0 & !missing(denom)
drop denom
replace ip_ikt = 0 if missing(ip_ikt)
recast double ip_ikt

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/7.IP_ikt_cvrnr_hs6_allyears.dta", replace

