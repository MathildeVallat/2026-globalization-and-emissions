/* Program produces scatter plots for the paper "The Impact of Offshoring and Import Competition on Carbon Emissions" */
/* by J. Leisner, J. R. Munch, A. T. Nielsen and G. Schaur */

clear all
cap log close

log using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\figures\Scatterplots.log", replace text

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\1.main_CIP_CESS.dta", clear 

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

* Figure 2: Scatterplots of sales and emission intensities against trade variables

binscatter log_EmissionsIntensity log_Off, n(100) absorb(year) ytitle("Log Emission Intensity") xtitle("Log Offshoring") mcolor(black) lcolor(black) reportreg text(-6.5 7 "Slope = -0.06, t = -7.69")
graph export "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\figures\Figure2a.pdf", replace

binscatter log_EmissionsIntensity CIP_it, n(100) absorb(year) ytitle("Log Emission Intensity") xtitle("Chinese Import Competition") mcolor(black) lcolor(black) reportreg text(-6.85 0.05 "Slope = -0.06, t = -7.69")
graph export "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\figures\Figure2b.pdf", replace

binscatter log_Sales log_Off, n(100) absorb(year) xtitle("Log Offshoring") ytitle("Log Sales") mcolor(black) lcolor(black) reportreg text(10.5 13 "Slope = 0.51, t = 117.86")
graph export "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\figures\Figure2c.pdf", replace

binscatter log_Sales CIP_it, n(100) absorb(year) xtitle("Chinese Import Competition") ytitle("Log Sales") mcolor(black) lcolor(black) reportreg text(10.9 0.06 "Slope = -2.43, t = -18.16")
graph export "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\figures\Figure2d.pdf", replace


* Figure D2: Scatterplot of emission against sales

binscatter log_Emissions log_Sales, n(100) absorb(year) ytitle("Log Emissions") xtitle("Log Sales") mcolor(black) lcolor(black) reportreg
graph export "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\figures\FigureD2.png", replace


* Figure 3: Changes in Chinese Import Penetration and Initial Emission Intensities

drop if year>1996 & year<2016

bysort fid: gen lag_CIP_it=CIP_it[_n-1]
gen d_CIP_it=CIP_it-lag_CIP_it
bysort fid: gen lag_log_EI=log_EmissionsIntensity[_n-1]

binscatter d_CIP_it lag_log_EI, xtitle(Initial log emission intensity) ytitle(Change in Chinese import penetration) reportreg
graph export "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\figures\Figure3.png", as(png) replace


log close