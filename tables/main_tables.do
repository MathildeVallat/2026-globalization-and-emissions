/* Program produces tables for the paper "The Impact of Offshoring and Import Competition on Carbon Emissions" */
/* by J. Leisner, J. R. Munch, A. T. Nielsen and G. Schaur */


clear all
cap log close

log using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Regression_Tables.log", replace text

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\1.main_CIP_CESS.dta", clear 

cd "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables"


*----------------
*RENAME VARIABLES
*----------------

rename log_EMS_ENERGI_CO2_int log_EmissionsIntensity
rename log_EMS_ENERGI_CO2 log_Emissions
rename log_employment log_Employment
rename log_OMS log_Sales
drop log_WES
rename log_WES_NON_CN log_WES
rename log_offshoring_allyears log_Off
rename log_offshoring_allyears_NMS log_O_NMS
rename AAR year
rename log_EMS_ENERGI_CO2_VTV_int log_EmsIntVA

egen fid = group(CVRNR)

* Table 1: Summary Statistics

gen Emissions=exp(log_Emissions)
gen EmissionsIntensity=exp(log_EmissionsIntensity)
gen Offshoring=exp(log_Off)
gen Sales=exp(log_Sales)
gen Employment=exp(log_Employment)
gen log_VA=ln(VTV)
gen log_Offshoring = log_Off
gen log_CIP_it = ln(CIP_it)

egen m_log_Emissions=mean(log_Emissions), by(fid)
egen m_log_EmissionsIntensity=mean(log_EmissionsIntensity), by(fid)
egen m_log_Off=mean(log_Off), by(fid)
egen m_log_Sales=mean(log_Sales), by(fid)
egen m_log_VA=mean(log_VA), by(fid)
egen m_log_Employment=mean(log_Employment), by(fid)

gen d_log_Emissions=log_Emissions-m_log_Emissions
gen d_log_EmissionsIntensity=log_EmissionsIntensity-m_log_EmissionsIntensity
gen d_log_Off=log_Off-m_log_Off
gen d_log_Sales=log_Emissions-m_log_Sales
gen d_log_VA=log_VA-m_log_VA
gen d_log_Employment=log_Employment-m_log_Employment

tabstat Emissions EmissionsIntensity Offshoring CIP_it Sales VTV Employment, stat(n mean median)

tabstat log_Emissions log_EmissionsIntensity log_Off log_Sales log_VA log_Employment, stat(mean sd)

tabstat d_log_Emissions d_log_EmissionsIntensity d_log_Off d_log_Sales d_log_VA d_log_Employment, stat(mean sd)

foreach var in Emissions EmissionsIntensity Offshoring CIP_it Sales VTV Employment {
	egen fm_`var' = mean(`var'), by(fid)
	gen adev_log_`var' = abs(log_`var'-ln(fm_`var'))
}
tabstat adev_log_Emissions adev_log_EmissionsIntensity adev_log_Offshoring adev_log_CIP_it adev_log_Sales adev_log_VTV adev_log_Employment


* Table 2: First stage regressions 

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table2.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

reghdfe log_Off log_WES, absorb(fid year) vce(robust)
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)
test log_WES
local F1=r(F)
outreg2 using table2fstat, replace excel addstat(IV-test, `F1') nonotes nose nocons noni nor2

reghdfe CIP_it CESS_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)
test CESS_it
local F1=r(F)
outreg2 using table2fstat, append excel addstat(IV-test, `F1') nonotes nose nocons noni nor2

reghdfe log_Off log_WES CESS_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)
test log_WES
local F1=r(F)
outreg2 using table2fstat, append excel addstat(IV-test, `F1') nonotes nose nocons noni nor2
test CESS_it
local F1=r(F)
outreg2 using table2fstat, append excel addstat(IV-test, `F1') nonotes nose nocons noni nor2

reghdfe CIP_it log_WES CESS_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)
test log_WES
local F1=r(F)
outreg2 using table2fstat, append excel addstat(IV-test, `F1') nonotes nose nocons noni nor2
test CESS_it
local F1=r(F)
outreg2 using table2fstat, append excel addstat(IV-test, `F1') nonotes nose nocons noni nor2


* Table 3: Second stage regressions

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table3.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EmissionsIntensity (log_Off=log_WES), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EmissionsIntensity (CIP_it=CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_Off=log_WES), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (CIP_it=CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


ivreghdfe log_Emissions (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Emissions (log_Off=log_WES), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Emissions (CIP_it=CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table 4: Energy Input Substitution and Energy Efficiency

gen log_energy_efficiency2=-log_energy_efficiency

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table4.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_input_substitution (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_energy_efficiency2 (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table 5: Electricity Switching

sum EL_GJ_share, d
sum EL_GJ_share if log_EL_GJ!=., d

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table5.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EL_GJ (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_non_EL_GJ (log_Off CIP_it=log_WES CESS_it) if log_EL_GJ!=., absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_TOTAL_GJ (log_Off CIP_it=log_WES CESS_it) if log_EL_GJ!=., absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EL_GJ_share (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table 6: Effect Heterogeneity

by fid, sort: gen fidno=_n
by fid, sort: gen fidlast=_N
gen firstyear=(fidno==1)
gen lastyear=(fidno==fidlast)

gen EmmInt_firstyear=log_EmissionsIntensity*firstyear
replace EmmInt_firstyear=. if firstyear==0
xtile quartile=EmmInt_firstyear, nq(4)

egen quartile2=max(quartile), by(fid)
gen topq=(quartile2==4)

gen log_OffXtopq=log_Off*topq
gen CIPXtopq=CIP_it*topq
gen log_WESXtopq=log_WES*topq
gen CESSXtopq=CESS_it*topq

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table6.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EmissionsIntensity (log_Off log_OffXtopq CIP_it CIPXtopq =log_WES CESS_it log_WESXtopq CESSXtopq), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_Off log_OffXtopq CIP_it CIPXtopq =log_WES CESS_it log_WESXtopq CESSXtopq), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table 7: Eastern European Countries

*** NB the variables NMS_ESS_it and NMSIP_it is not in the file

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table7_fs.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

reghdfe log_O_NMS log_WES_NMS if log_O_NMS!=. & log_WES_NMS!=., absorb(fid year) vce(robust)
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)
test log_WES_NMS

reghdfe NMSIP_it NMS_ESS_it if log_O_NMS!=. & log_WES_NMS!=., absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)
test NMS_ESS_it

reghdfe log_O_NMS log_WES_NMS NMS_ESS_it if log_O_NMS!=. & log_WES_NMS!=., absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)
test log_WES_NMS
test NMS_ESS_it

reghdfe NMSIP_it log_WES_NMS NMS_ESS_it if log_O_NMS!=. & log_WES_NMS!=., absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)
test log_WES_NMS
test NMS_ESS_it

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table7.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EmissionsIntensity (log_O_NMS=log_WES_NMS), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EmissionsIntensity (NMSIP_it=NMS_ESS_it) if log_O_NMS!=. & log_WES_NMS!=., absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EmissionsIntensity (log_O_NMS NMSIP_it=log_WES_NMS NMS_ESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_O_NMS=log_WES_NMS), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (NMSIP_it=NMS_ESS_it) if log_O_NMS!=. & log_WES_NMS!=., absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_O_NMS NMSIP_it=log_WES_NMS NMS_ESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table 8: Value Added

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table8.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EmsIntVA (log_Off CIP_it =log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_VTV (log_Off CIP_it =log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table 9: Control for ETS

merge 1:1 CVRNR year using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\euets_export2.dta"
drop if _merge==2

gen ETS=(_merge==3)

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Table9.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EmissionsIntensity (log_Off=log_WES) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EmissionsIntensity (CIP_it=CESS_it) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_Off=log_WES) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (CIP_it=CESS_it) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Emissions (log_Off CIP_it=log_WES CESS_it) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Emissions (log_Off=log_WES) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Emissions (CIP_it=CESS_it) ETS, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)






*** APPENDIX REGRESSION TABLES ***

* Table C1: Firm-Level Effects of Offshoring and Chinese Import Competition - OLS

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\TableC1.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

reghdfe log_EmissionsIntensity log_Off CIP_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

reghdfe log_EmissionsIntensity log_Off, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

reghdfe log_EmissionsIntensity CIP_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

reghdfe log_Sales log_Off CIP_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

reghdfe log_Sales log_Off, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

reghdfe log_Sales CIP_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

reghdfe log_Emissions log_Off CIP_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

reghdfe log_Emissions log_Off, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

reghdfe log_Emissions CIP_it, absorb(fid year) vce(robust)
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table C2: Labor Productivity Effects

gen log_VAL=ln(VTV/employment)

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\TableC2.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_VAL (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_VAL (log_Off=log_WES), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_VAL (CIP_it=CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table C3: Robustness: Electricity Switching

* Iron and steel is NACE 241, aluminium is 2442 and cement is 2351

gen heavy=(NACE4==2410|NACE4==2442|NACE4==2351)

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\TableC3.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EL_GJ (log_Off CIP_it=log_WES CESS_it) if heavy==0, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_non_EL_GJ (log_Off CIP_it=log_WES CESS_it) if log_EL_GJ!=. & heavy==0, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_TOTAL_GJ (log_Off CIP_it=log_WES CESS_it) if log_EL_GJ!=. & heavy==0, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EL_GJ_share (log_Off CIP_it=log_WES CESS_it) if heavy==0, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table C4: Firm-Level Effects of Offshoring and Chinese Import Competition with Controls

gen XVRD_d = 0
replace XVRD_d = 1 if XVRD > 0

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\TableC4.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it) XVRD_d, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it) XVRD_d, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it) log_XVRD, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it) log_XVRD, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it) log_Employment log_KAPITAL, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it) log_Employment log_KAPITAL, absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table C5: CO2 without Process Emissions

local ofile I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\TableC5.xml
local defoptions "dec(3) coefastr se nocons excel tex"
cap erase `ofile'

ivreghdfe log_EMS_fuels_CO2_int (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', replace `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)

ivreghdfe log_EMS_fuels_CO2 (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust first ffirst
outreg2 intm using `ofile', append `defoptions' addtext(Firm, Yes, Year, Yes)


* Table C8

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\table11ds.dta", clear 

* Calculate offshoring leakage rates, see offshoring coefficient on log CO2
gen beta_hat=0.057
gen beta_se=0.233
gen LR2 = (1/beta_hat)*foreign_M_total/domestic_M_total
qui sum LR2, d
scalar low = r(p1)
scalar high = r(p99)
drop if high < LR2
drop if LR2 < low
sum LR2, d

* Calculate weighted leakage rates
egen sum_emissions=sum(EMS_ENERGI_CO2)
gen weight=EMS_ENERGI_CO2/sum_emissions
gen LR2_weighted=LR2*weight
qui sum LR2_weighted
scalar LR2_wsum = r(sum)
display LR2_wsum

* Calculate standard errors using the delta method. Notice from the basic delta formula, the SE of LR is LR times the SE of beta divided by beta
gen LR2_se = LR2*beta_se/beta_hat
qui sum LR2, d
scalar LR2_p25 = r(p25)
scalar LR2_p50 = r(p50)
scalar LR2_p75 = r(p75)
scalar LR2_mean = r(mean)
scalar LR2_se_p25=LR2_p25*beta_se/beta_hat
scalar LR2_se_p50=LR2_p50*beta_se/beta_hat
scalar LR2_se_p75=LR2_p75*beta_se/beta_hat
scalar LR2_se_mean=LR2_mean*beta_se/beta_hat
scalar LR2_se_w=LR2_wsum*beta_se/beta_hat
display LR2_se_mean
display LR2_se_w
display LR2_se_p25
display LR2_se_p50
display LR2_se_p75


* Calculate leakage rates for CIP
clear all
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\leakage_rates_final.dta", clear 

preserve
qui sum L_it, d
scalar low = r(p1)
scalar high = r(p99)
drop if high < L_it 
drop if L_it < low
sum L_it, d

* Calculate weighted leakage rates
egen sum_emissions=sum(E_it)
gen weight=E_it/sum_emissions
gen L_it_weighted=L_it*weight
qui sum L_it_weighted
scalar L_it_wsum = r(sum)
display L_it_wsum

* Calculate standard errors using the delta method. Again, from the basic delta formula you get that the SE of LR is LR times the SE of beta divided by beta
gen beta_hat=3.412
gen beta_se=0.591
gen L_it_se = L_it*beta_se/beta_hat
qui sum L_it, d
scalar L_it_p25 = r(p25)
scalar L_it_p50 = r(p50)
scalar L_it_p75 = r(p75)
scalar L_it_mean = r(mean)
scalar L_it_se_p25=L_it_p25*beta_se/beta_hat
scalar L_it_se_p50=L_it_p50*beta_se/beta_hat
scalar L_it_se_p75=L_it_p75*beta_se/beta_hat
scalar L_it_se_mean=L_it_mean*beta_se/beta_hat
scalar L_it_se_wsum=L_it_wsum*beta_se/beta_hat
display L_it_se_mean
display L_it_se_wsum
display L_it_se_p25
display L_it_se_p50
display L_it_se_p75
restore

* Table C9  

* Merge to get NACE4 and NACE2 industry
drop _merge
merge 1:1 CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\1.main_CIP_CESS.dta", keepusing(NACE2 CIP_it)
drop if _merge == 2
drop _merge

* Merge to get EMS_ENERGI_CO2 for weighted averages
merge 1:1 CVRNR AAR using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\table11ds.dta", keepusing(EMS_ENERGI_CO2)
drop if _merge == 2
drop _merge
count

* Dominance rule EMS
preserve
bysort NACE2:egen totalEMS = total(EMS_ENERGI_CO2)
bysort NACE2 (EMS_ENERGI_CO2) : gen rank_in_group= _N - _n + 1
gen top2 = (2 >= rank_in_group)
bysort NACE2: egen top2EMS = total(EMS_ENERGI_CO2*top2)
gen dom = top2EMS/totalEMS
gen vio = dom>0.85
sum vio
*Rule is respected
restore

* Dominance rule L_it
preserve
bysort NACE2:egen totalL = total(L_it)
bysort NACE2 (L_it) : gen rank_in_group= _N - _n + 1
gen top2 = (2 >= rank_in_group)
bysort NACE2: egen top2L = total(L_it*top2)
gen dom = top2L/totalL
gen vio = dom>0.85
sum vio
list NACE2 if vio == 1
restore
keep NACE2 L_it EMS_ENERGI_CO2
gen LR_weighted = L_it*EMS_ENERGI_CO2
collapse (count) nb_of_firms=L_it ///
(mean) mean_L_it =L_it ///
(p50) p50_L_it =L_it ///
(sum) totalEMS = EMS_ENERGI_CO2 (sum) totalLRw = LR_weighted, ///
by(NACE2)		  
gen w_avg_L_it = totalLRw/totalEMS
drop totalLRw totalEMS
foreach stat in w_avg_L_it mean_L_it p50_L_it{
	replace `stat' = round(`stat', .001)
}
label define NACE2_lbl ///
10 "Food Products" ///
11 "Beverages" ///
12 "Tobacco" ///
13 "Textiles" ///
14 "Wearing Apparel" ///
15 "Leather" ///
16 "Wood" ///
17 "Paper" ///
18 "Media Printing" ///
19 "Coke and Refined Petrolium" ///
20 "Chemicals" ///
21 "Pharmaceuticals" ///
22 "Rubber and Plastic" ///
23 "Non-Metallic Mineral" ///
24 "Basic Metals" ///
25 "Metal Products" ///
26 "Electronic Products" ///
27 "Electrical Equipment" ///
28 "Machinery" ///
29 "Motor Vehicles" ///
30 "Other Transportation" ///
31 "Furniture" ///
32 "Other" ///
33 "Machine Service"
gen NACE2_code = NACE2
label values NACE2_code NACE2_lbl
decode NACE2_code, gen(NACE2_name)
drop NACE2_name
order NACE2_code, after(NACE2)
browse


* Table A5

foreach var in CIP {
	
use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\1.main_CIP_CESS.dta", clear

keep NACE2 `var'_it

collapse (mean) mean_`var'=`var'_it (sd) sd_`var'=`var'_it ///
(p25) p25_`var'=`var'_it (p50) p50_`var'=`var'_it ///
(p75) p75_`var'=`var'_it (count) nb_of_firms=`var'_it, ///
by(NACE2)
		  
foreach stat in mean_`var' sd_`var' p25_`var' p50_`var' p75_`var'{
	replace `stat' = round(`stat', .001)
}

label define NACE2_lbl ///
10 "Food Products" ///
11 "Beverages" ///
12 "Tobacco" ///
13 "Textiles" ///
14 "Wearing Apparel" ///
15 "Leather" ///
16 "Wood" ///
17 "Paper" ///
18 "Media Printing" ///
19 "Coke and Refined Petrolium" ///
20 "Chemicals" ///
21 "Pharmaceuticals" ///
22 "Rubber and Plastic" ///
23 "Non-Metallic Mineral" ///
24 "Basic Metals" ///
25 "Metal Products" ///
26 "Electronic Products" ///
27 "Electrical Equipment" ///
28 "Machinery" ///
29 "Motor Vehicles" ///
30 "Other Transportation" ///
31 "Furniture" ///
32 "Other" ///
33 "Machine Service" ///

gen NACE2_code = NACE2
label values NACE2_code NACE2_lbl
decode NACE2_code, gen(NACE2_name)
drop NACE2_name

order NACE2_code, after(NACE2)

save "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\summary_stats_dispersion_`var'.dta", replace
}



log close