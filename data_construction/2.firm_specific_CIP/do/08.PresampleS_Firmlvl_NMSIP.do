*****************************************************************************
************ NMS IP - Presample shares and firm lvl IP **********************
*****************************************************************************



*-------------------------------------------------------------------------
*Defining presample as first two years we observe that firm in VARS
*-------------------------------------------------------------------------

*Load data
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/1.sales_hs6_allyears.dta", clear

*Get first year
bysort cvrnr (year): gen first_firm_year = year if _n == 1
bysort cvrnr (year): replace first_firm_year = first_firm_year[_n-1] if missing(first_firm_year)
keep cvrnr first_firm_year
duplicates drop
recast double first_firm_year
save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/8.cvrnr_firstyear.dta", replace

*Merge
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/7.IP_ikt_cvrnr_hs6_allyears.dta", clear
merge m:1 cvrnr using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/8.cvrnr_firstyear.dta", nogen

*Define presample year
gen presample = (year == first_firm_year) | (year == first_firm_year +1)

*Domestic sales in pre-sample period
gen dom_val_presample = dom_val_i if presample == 1
*firm level
bysort cvrnr: egen valpre = total(dom_val_presample)
*firm-product level
bysort cvrnr hs6: egen valhs6 = total(dom_val_presample)

*Shares
gen shr_pre = valhs6/valpre

*keep only one share per firm-product
bysort cvrnr hs6 (year): gen shr_pre_hs6 = shr_pre
bysort cvrnr hs6 (year): replace shr_pre_hs6 = shr_pre_hs6[_n-1] if missing(shr_pre_hs6)

replace shr_pre_hs6 = 0 if missing(valhs6)

drop first_firm_year presample dom_val_presample valpre valhs6 shr_pre

*Share of products with IP = 0 or share = 0
gen is_zero_ip = (ip_ikt == 0)
summarize is_zero_ip
gen is_zero_shr = (shr_pre_hs6 == 0)
summarize is_zero_shr

*-------------------------
*Computing firm level NMSIP
*-------------------------

gen weighted_ip = ip_ikt * shr_pre_hs6
bysort cvrnr year (hs6): egen NMSIP_it = total(weighted_ip)

*-------------------------
*Cleaning
*-------------------------

recast double shr_pre_hs6
recast double is_zero_shr
recast double is_zero_ip
recast double weighted_ip
recast double NMSIP_it

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/8.year_cvrnr_hs6_NMSIP_it.dta", replace


*-------------------------
*Creating final dataset
*-------------------------

rename cvrnr CVRNR
rename year AAR
keep CVRNR AAR NMSIP_it
duplicates drop

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\firm_specific_CIP/8.NMSIP_it.dta", replace

gen is_zero_CIP = (NMSIP_it == 0)
recast double is_zero_CIP
summarize is_zero_CIP


