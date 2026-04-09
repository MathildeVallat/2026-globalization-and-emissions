/* Program produces decomposition and counterfactual decomposition results for the paper "The Impact of Offshoring and Import Competition on Carbon Emissions" */
/* by J. Leisner, J. R. Munch, A. T. Nielsen and G. Schaur */

clear all
cap log close

log using "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\tables\Decompositions.log", replace text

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

sort fid year

* First rerun second stage regressions from Table 3 to get parameter estimates

ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust
gen beta_hat=_b[log_Off]
gen lambda_hat=_b[CIP_it]
gen beta_se=_se[log_Off]
gen beta_var=beta_se*beta_se
gen lambda_se=_se[CIP_it]
gen lambda_var=lambda_se*lambda_se

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust
gen theta_hat=_b[log_Off]
gen delta_hat=_b[CIP_it]
gen theta_se=_se[log_Off]
gen theta_var=theta_se*theta_se
gen delta_se=_se[CIP_it]
gen delta_var=delta_se*delta_se


* Keep only first and last year

drop if year>1996 & year<2016

* Add observations (with missings on all variables) when missing fid-year to create balanced dataset
fillin fid year

gen Emissions=exp(log_Emissions)
gen EmissionsIntensity=exp(log_EmissionsIntensity)
gen Sales=exp(log_Sales)

egen sumsales=sum(Sales), by(year)
gen sales_share=Sales/sumsales

gen w_Eint=sales_share*EmissionsIntensity
egen sum_w_Eint=sum(w_Eint), by(year)


* Create lagged variables and keep only observations for 2016

bysort fid: gen l_Sales=Sales[_n-1]
bysort fid: gen l_EmissionsIntensity=EmissionsIntensity[_n-1]
bysort fid: gen l_log_Off=log_Off[_n-1]
bysort fid: gen l_CIP_it=CIP_it[_n-1]
bysort fid: gen l_sum_w_Eint=sum_w_Eint[_n-1]
bysort fid: gen l_sales_share=sales_share[_n-1]


drop if year==1996


* Generate the total weighted change in emission intensity

gen total=(sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

* Generate the separate firm-level components as well as their aggregate values

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

gen entry=sales_share*(EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
replace entry=. if l_EmissionsIntensity!=.
egen sum_entry=sum(entry)

gen exit=l_sales_share*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
replace exit=. if EmissionsIntensity!=.
egen sum_exit=sum(exit)

gen net_sum_entry=sum_entry-sum_exit

* Table 10: first line

sum total sum_within sum_between sum_cross sum_entry sum_exit net_sum_entry

drop sumsales sales_share l_sales_share w_Eint sum_w_Eint l_sum_w_Eint total within sum_within between sum_between cross sum_cross entry sum_entry exit sum_exit net_sum_entry


* Use the balanced panel of firms that exist in both 1996 and 2016

drop if EmissionsIntensity==.
drop if l_EmissionsIntensity==.

* Calculate sales share weighted emission intensity and the aggregate weighted emission intensity

egen sumsales=sum(Sales)
gen sales_share=Sales/sumsales

egen l_sumsales=sum(l_Sales)
gen l_sales_share=l_Sales/l_sumsales

gen w_Eint=sales_share*EmissionsIntensity
egen sum_w_Eint=sum(w_Eint)

gen l_w_Eint=l_sales_share*l_EmissionsIntensity
egen l_sum_w_Eint=sum(l_w_Eint)


* Table 10: second line

gen total=(sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


*** TABLE 11 ***

* Panel B. Calculate counterfactual decomposition with emission intensity changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross

gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-beta_hat*(log_Off-l_log_Off))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross

* Standard errors using the delta method. Here it is only the counterfactual emission intensity that has a standard error, but the entire component must be taken into account, when using the delta formula.

gen total_de_obs=-(log_Off-l_log_Off)*cf_EmissionsIntensity*sales_share/l_sum_w_Eint
gen total_se_obs=sqrt(total_de_obs*beta_var*total_de_obs)
egen total_se=sum(total_se_obs)

gen within_de_obs=-(log_Off-l_log_Off)*cf_EmissionsIntensity*l_sales_share/l_sum_w_Eint 
gen within_se_obs=sqrt(within_de_obs*beta_var*within_de_obs)
egen within_se=sum(within_se_obs)

gen cross_de_obs=-(log_Off-l_log_Off)*cf_EmissionsIntensity*(sales_share-l_sales_share)/l_sum_w_Eint
gen cross_se_obs=sqrt(cross_de_obs*beta_var*cross_de_obs)
egen cross_se=sum(cross_se_obs)

sum total_se within_se cross_se


* Panel C. Calculate counterfactural decmposition with sales share changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint

gen cf_log_Sales=log_Sales-theta_hat*(log_Off-l_log_Off)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* Standard errors using the delta method. Here it is only the counterfactual sales that has a standard error, but the entire component must be taken into account, when using the delta formula.

drop total_de_obs total_se_obs total_se within_de_obs within_se_obs within_se cross_de_obs cross_se_obs cross_se

egen cf_sumsales_de=sum(cf_Sales*(log_Off-l_log_Off))
gen d_s_d_theta=(-(log_Off-l_log_Off)*cf_sumsales+cf_Sales*cf_sumsales_de)/(cf_sumsales*cf_sumsales)

gen total_de_obs=EmissionsIntensity*d_s_d_theta/l_sum_w_Eint
gen total_se_obs=sqrt(total_de_obs*theta_var*total_de_obs)
egen total_se=sum(total_se_obs)

gen between_de_obs=d_s_d_theta*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint 
gen between_se_obs=sqrt(between_de_obs*theta_var*between_de_obs)
egen between_se=sum(between_se_obs)

gen cross_de_obs=d_s_d_theta*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
gen cross_se_obs=sqrt(cross_de_obs*theta_var*cross_de_obs)
egen cross_se=sum(cross_se_obs)

sum total_se between_se cross_se


* Panel D. Calculate counterfactual decomposition with emission intensity changed due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_EmissionsIntensity


gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-lambda_hat*(CIP_it-l_CIP_it))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross

* Standard errors using the delta method. Here it is only the counterfactual emission intensity that has a standard error, but the entire component must be taken into account, when using the delta formula.

drop total_de_obs total_se_obs total_se between_de_obs between_se_obs between_se cross_de_obs cross_se_obs cross_se

gen total_de_obs=-(CIP_it-l_CIP_it)*cf_EmissionsIntensity*sales_share/l_sum_w_Eint
gen total_se_obs=sqrt(total_de_obs*lambda_var*total_de_obs)
egen total_se=sum(total_se_obs)

gen within_de_obs=-(CIP_it-l_CIP_it)*cf_EmissionsIntensity*l_sales_share/l_sum_w_Eint 
gen within_se_obs=sqrt(within_de_obs*lambda_var*within_de_obs)
egen within_se=sum(within_se_obs)

gen cross_de_obs=-(CIP_it-l_CIP_it)*cf_EmissionsIntensity*(sales_share-l_sales_share)/l_sum_w_Eint
gen cross_se_obs=sqrt(cross_de_obs*lambda_var*cross_de_obs)
egen cross_se=sum(cross_se_obs)

sum total_se within_se cross_se


* Panel E. Calculate counterfactual decomposition with log sales change due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_log_Sales cf_Sales cf_sumsales cf_sales_share

gen cf_log_Sales=log_Sales-delta_hat*(CIP_it-l_CIP_it)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross

* Standard errors using the delta method. Here it is only the counterfactual sales that has a standard error, but the entire component must be taken into account, when using the delta formula.

drop total_de_obs total_se_obs total_se within_de_obs within_se_obs within_se cross_de_obs cross_se_obs cross_se cf_sumsales_de

egen cf_sumsales_de=sum(cf_Sales*(CIP_it-l_CIP_it))
gen d_s_d_delta=(-(CIP_it-l_CIP_it)*cf_sumsales+cf_Sales*cf_sumsales_de)/(cf_sumsales*cf_sumsales)

gen total_de_obs=EmissionsIntensity*d_s_d_delta/l_sum_w_Eint
gen total_se_obs=sqrt(total_de_obs*delta_var*total_de_obs)
egen total_se=sum(total_se_obs)

gen between_de_obs=d_s_d_delta*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint 
gen between_se_obs=sqrt(between_de_obs*delta_var*between_de_obs)
egen between_se=sum(between_se_obs)

gen cross_de_obs=d_s_d_delta*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
gen cross_se_obs=sqrt(cross_de_obs*delta_var*cross_de_obs)
egen cross_se=sum(cross_se_obs)

sum total_se between_se cross_se


*** TABLE C6 ***

clear all

use "I:\Workdata\706651\Projects\TradeAndEmissions\replication_package\output\data\1.main_CIP_CESS.dta", clear 

*----------------
*RENAME VARIABLES
*----------------

rename log_EMS_ENERGI_CO2_int log_EmissionsIntensity
rename top_EMS_ENERGI_CO2_int top_EmissionsIntensity
rename log_EMS_ENERGI_CO2 log_Emissions
rename log_employment log_Employment
rename log_OMS log_Sales
drop log_WES
rename log_WES_NON_CN log_WES
rename log_offshoring_allyears log_Off
rename AAR year

egen fid = group(CVRNR)

sort fid year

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

* Rerun second stage regressions for robustness exercises and save parameter estimates

ivreghdfe log_EmissionsIntensity (log_Off=log_WES), absorb(fid year) robust
gen beta_hat=_b[log_Off]
gen beta_se=_se[log_Off]
gen beta_var=beta_se*beta_se

ivreghdfe log_Sales (log_Off=log_WES), absorb(fid year) robust
gen theta_hat=_b[log_Off]
gen theta_se=_se[log_Off]
gen theta_var=theta_se*theta_se

ivreghdfe log_EmissionsIntensity (CIP_it=CESS_it), absorb(fid year) robust
gen lambda_hat=_b[CIP_it]
gen lambda_se=_se[CIP_it]
gen lambda_var=lambda_se*lambda_se

ivreghdfe log_Sales (CIP_it=CESS_it), absorb(fid year) robust
gen delta_hat=_b[CIP_it]
gen delta_se=_se[CIP_it]
gen delta_var=delta_se*delta_se

ivreghdfe log_EmissionsIntensity (log_Off log_OffXtopq CIP_it CIPXtopq =log_WES CESS_it log_WESXtopq CESSXtopq), absorb(fid year) robust first ffirst
gen beta1_hat=_b[log_Off]
gen beta2_hat=_b[log_OffXtopq]
gen beta1_se=_se[log_Off]
gen beta1_var=beta1_se*beta1_se
gen beta2_se=_se[log_OffXtopq]
gen beta2_var=beta2_se*beta2_se
gen theta1_hat=_b[CIP_it]
gen theta2_hat=_b[CIPXtopq]
gen theta1_se=_se[CIP_it]
gen theta1_var=theta1_se*theta1_se
gen theta2_se=_se[CIPXtopq]
gen theta2_var=theta2_se*theta2_se

ivreghdfe log_Sales (log_Off log_OffXtopq CIP_it CIPXtopq =log_WES CESS_it log_WESXtopq CESSXtopq), absorb(fid year) robust first ffirst
gen lambda1_hat=_b[log_Off]
gen lambda2_hat=_b[log_OffXtopq]
gen lambda1_se=_se[log_Off]
gen lambda1_var=lambda1_se*lambda1_se
gen lambda2_se=_se[log_OffXtopq]
gen lambda2_var=lambda2_se*lambda2_se
gen delta1_hat=_b[CIP_it]
gen delta2_hat=_b[CIPXtopq]
gen delta1_se=_se[CIP_it]
gen delta1_var=delta1_se*delta1_se
gen delta2_se=_se[CIPXtopq]
gen delta2_var=delta2_se*delta2_se


* Keep only first and last year

drop if year>1996 & year<2016

* Add observations (with missings on all variables) when missing fid-year to create balanced dataset
fillin fid year

gen Emissions=exp(log_Emissions)
gen EmissionsIntensity=exp(log_EmissionsIntensity)
gen Sales=exp(log_Sales)

* Create lagged variables and keep only observations for 2016

bysort fid: gen l_Sales=Sales[_n-1]
bysort fid: gen l_log_Sales=log_Sales[_n-1]
bysort fid: gen l_EmissionsIntensity=EmissionsIntensity[_n-1]
bysort fid: gen l_log_Off=log_Off[_n-1]
bysort fid: gen l_log_OffXtopq=log_OffXtopq[_n-1]
bysort fid: gen l_CIP_it=CIP_it[_n-1]
bysort fid: gen l_CIPXtopq=CIPXtopq[_n-1]

drop if year==1996

* Use the balanced panel of firms that exist in both 1996 and 2016

drop if EmissionsIntensity==.
drop if l_EmissionsIntensity==.

* Calculate sales share weighted emission intensity and the aggregate weighted emission intensity

egen sumsales=sum(Sales)
gen sales_share=Sales/sumsales

egen l_sumsales=sum(l_Sales)
gen l_sales_share=l_Sales/l_sumsales

gen w_Eint=sales_share*EmissionsIntensity
egen sum_w_Eint=sum(w_Eint)

gen l_w_Eint=l_sales_share*l_EmissionsIntensity
egen l_sum_w_Eint=sum(l_w_Eint)


* Calculate balanced panel decomposition of table 10

gen total=(sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


********** SINGLE REGRESSOR ESTIMATES **********


* 1. Calculate counterfactual decomposition with emission intensity changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross

gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-beta_hat*(log_Off-l_log_Off))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 2. Calculate counterfactural decmposition with sales share changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint

gen cf_log_Sales=log_Sales-theta_hat*(log_Off-l_log_Off)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 3. Calculate counterfactual decomposition with emission intensity changed due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_EmissionsIntensity


gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-lambda_hat*(CIP_it-l_CIP_it))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)

gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 4. Calculate counterfactual decomposition with log sales change due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_log_Sales cf_Sales cf_sumsales cf_sales_share

gen cf_log_Sales=log_Sales-delta_hat*(CIP_it-l_CIP_it)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


********** THEN HETEROGENEITY ESTIMATES **********


* 1. Calculate counterfactual decomposition with emission intensity changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross cf_EmissionsIntensity cf_w_Eint cf_sum_w_Eint

gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-beta1_hat*(log_Off-l_log_Off)-beta2_hat*(log_OffXtopq-l_log_OffXtopq))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 2. Calculate counterfactural decmposition with sales share changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_log_Sales cf_Sales cf_sumsales cf_sales_share

gen cf_log_Sales=log_Sales-theta1_hat*(log_Off-l_log_Off)-theta2_hat*(log_OffXtopq-l_log_OffXtopq)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 3. Calculate counterfactual decomposition with emission intensity changed due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_EmissionsIntensity


gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-lambda1_hat*(CIP_it-l_CIP_it)-lambda2_hat*(CIPXtopq-l_CIPXtopq))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross



* 4. Calculate counterfactual decomposition with log sales change due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_log_Sales cf_Sales cf_sumsales cf_sales_share

gen cf_log_Sales=log_Sales-delta1_hat*(CIP_it-l_CIP_it)-delta2_hat*(CIPXtopq-l_CIPXtopq)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross



*** TABLE C7 ***

clear all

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
rename CN_IP_running_OMS IPvar 
rename log_offshoring_allyears log_Off
rename AAR year

egen fid = group(CVRNR)

sort fid year

* First rerun second stage regression from main table

ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust
gen beta_hat=_b[log_Off]
gen lambda_hat=_b[CIP_it]
gen beta_se=_se[log_Off]
gen beta_var=beta_se*beta_se
gen lambda_se=_se[CIP_it]
gen lambda_var=lambda_se*lambda_se

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust
gen theta_hat=_b[log_Off]
gen delta_hat=_b[CIP_it]
gen theta_se=_se[log_Off]
gen theta_var=theta_se*theta_se
gen delta_se=_se[CIP_it]
gen delta_var=delta_se*delta_se


* Keep only first and last year

drop if year>1996 & year<2003
drop if year>2003

* Add observations (with missings on all variables) when missing fid-year to create balanced dataset
fillin fid year

gen Emissions=exp(log_Emissions)
gen EmissionsIntensity=exp(log_EmissionsIntensity)
gen Sales=exp(log_Sales)

* Create lagged variables and keep only observations for 2016

bysort fid: gen l_Sales=Sales[_n-1]
bysort fid: gen l_log_Sales=log_Sales[_n-1]
bysort fid: gen l_EmissionsIntensity=EmissionsIntensity[_n-1]
bysort fid: gen l_log_Off=log_Off[_n-1]
bysort fid: gen l_CIP_it=CIP_it[_n-1]

drop if year==1996

* Use the balanced panel of firms that exist in both 1996 and 2003

drop if EmissionsIntensity==.
drop if l_EmissionsIntensity==.

* Calculate sales share weighted emission intensity and the aggregate weighted emission intensity

egen sumsales=sum(Sales)
gen sales_share=Sales/sumsales

egen l_sumsales=sum(l_Sales)
gen l_sales_share=l_Sales/l_sumsales

gen w_Eint=sales_share*EmissionsIntensity
egen sum_w_Eint=sum(w_Eint)

gen l_w_Eint=l_sales_share*l_EmissionsIntensity
egen l_sum_w_Eint=sum(l_w_Eint)


* Calculate balanced panel decomposition

gen total=(sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


********** Counterfactual calculation **********

* 1. Calculate counterfactual decomposition with emission intensity changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross

gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-beta_hat*(log_Off-l_log_Off))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 2. Calculate counterfactural decmposition with sales share changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint

gen cf_log_Sales=log_Sales-theta_hat*(log_Off-l_log_Off)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 3. Calculate counterfactual decomposition with emission intensity changed due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_EmissionsIntensity

gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-lambda_hat*(CIP_it-l_CIP_it))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 4. Calculate counterfactual decomposition with log sales change due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_log_Sales cf_Sales cf_sumsales cf_sales_share

gen cf_log_Sales=log_Sales-delta_hat*(CIP_it-l_CIP_it)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


************* REPEAT FOR 2003-2009 *************

clear all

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
rename AAR year

egen fid = group(CVRNR)

sort fid year

* Rerun second stage regression from main table

ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust
gen beta_hat=_b[log_Off]
gen lambda_hat=_b[CIP_it]
gen beta_se=_se[log_Off]
gen beta_var=beta_se*beta_se
gen lambda_se=_se[CIP_it]
gen lambda_var=lambda_se*lambda_se

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust
gen theta_hat=_b[log_Off]
gen delta_hat=_b[CIP_it]
gen theta_se=_se[log_Off]
gen theta_var=theta_se*theta_se
gen delta_se=_se[CIP_it]
gen delta_var=delta_se*delta_se


* Keep only first and last year

drop if year<2003
drop if year>2003 & year<2009
drop if year>2009

* Add observations (with missings on all variables) when missing fid-year to create balanced dataset
fillin fid year

gen Emissions=exp(log_Emissions)
gen EmissionsIntensity=exp(log_EmissionsIntensity)
gen Sales=exp(log_Sales)

* Create lagged variables and keep only observations for 2009

bysort fid: gen l_Sales=Sales[_n-1]
bysort fid: gen l_log_Sales=log_Sales[_n-1]
bysort fid: gen l_EmissionsIntensity=EmissionsIntensity[_n-1]
bysort fid: gen l_log_Off=log_Off[_n-1]
bysort fid: gen l_CIP_it=CIP_it[_n-1]

drop if year==2003

* Use the balanced panel of firms that exist in both 2003 and 2009

drop if EmissionsIntensity==.
drop if l_EmissionsIntensity==.

* Calculate sales share weighted emission intensity and the aggregate weighted emission intensity

egen sumsales=sum(Sales)
gen sales_share=Sales/sumsales

egen l_sumsales=sum(l_Sales)
gen l_sales_share=l_Sales/l_sumsales

gen w_Eint=sales_share*EmissionsIntensity
egen sum_w_Eint=sum(w_Eint)

gen l_w_Eint=l_sales_share*l_EmissionsIntensity
egen l_sum_w_Eint=sum(l_w_Eint)


* Calculate balanced panel decomposition

gen total=(sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


********** Counterfactual calculation **********


* 1. Calculate counterfactual decomposition with emission intensity changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross

gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-beta_hat*(log_Off-l_log_Off))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 2. Calculate counterfactural decmposition with sales share changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint

gen cf_log_Sales=log_Sales-theta_hat*(log_Off-l_log_Off)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 3. Calculate counterfactual decomposition with emission intensity changed due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_EmissionsIntensity


gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-lambda_hat*(CIP_it-l_CIP_it))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 4. Calculate counterfactual decomposition with log sales change due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_log_Sales cf_Sales cf_sumsales cf_sales_share

gen cf_log_Sales=log_Sales-delta_hat*(CIP_it-l_CIP_it)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


************* REPEAT FOR 2009-2016 *************

clear all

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
rename AAR year

egen fid = group(CVRNR)

sort fid year

* First rerun second stage regression from main table

ivreghdfe log_EmissionsIntensity (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust
gen beta_hat=_b[log_Off]
gen lambda_hat=_b[CIP_it]
gen beta_se=_se[log_Off]
gen beta_var=beta_se*beta_se
gen lambda_se=_se[CIP_it]
gen lambda_var=lambda_se*lambda_se

ivreghdfe log_Sales (log_Off CIP_it=log_WES CESS_it), absorb(fid year) robust
gen theta_hat=_b[log_Off]
gen delta_hat=_b[CIP_it]
gen theta_se=_se[log_Off]
gen theta_var=theta_se*theta_se
gen delta_se=_se[CIP_it]
gen delta_var=delta_se*delta_se


* Keep only first and last year

drop if year<2009
drop if year>2009 & year<2016
drop if year>2016

* Add observations (with missings on all variables) when missing fid-year to create balanced dataset
fillin fid year

gen Emissions=exp(log_Emissions)
gen EmissionsIntensity=exp(log_EmissionsIntensity)
gen Sales=exp(log_Sales)

* Create lagged variables and keep only observations for 2016

bysort fid: gen l_Sales=Sales[_n-1]
bysort fid: gen l_log_Sales=log_Sales[_n-1]
bysort fid: gen l_EmissionsIntensity=EmissionsIntensity[_n-1]
bysort fid: gen l_log_Off=log_Off[_n-1]
bysort fid: gen l_CIP_it=CIP_it[_n-1]

drop if year==2009

* Use the balanced panel of firms that exist in both 2009 and 2016

drop if EmissionsIntensity==.
drop if l_EmissionsIntensity==.

* Calculate sales share weighted emission intensity and the aggregate weighted emission intensity

egen sumsales=sum(Sales)
gen sales_share=Sales/sumsales

egen l_sumsales=sum(l_Sales)
gen l_sales_share=l_Sales/l_sumsales

gen w_Eint=sales_share*EmissionsIntensity
egen sum_w_Eint=sum(w_Eint)

gen l_w_Eint=l_sales_share*l_EmissionsIntensity
egen l_sum_w_Eint=sum(l_w_Eint)


* Calculate balanced panel decomposition

gen total=(sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


********** Counterfactual calculation **********


* 1. Calculate counterfactual decomposition with emission intensity changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross

gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-beta_hat*(log_Off-l_log_Off))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 2. Calculate counterfactural decmposition with sales share changed due to offshoring at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint

gen cf_log_Sales=log_Sales-theta_hat*(log_Off-l_log_Off)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 3. Calculate counterfactual decomposition with emission intensity changed due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_EmissionsIntensity

gen cf_EmissionsIntensity=exp(log_EmissionsIntensity-lambda_hat*(CIP_it-l_CIP_it))

gen cf_w_Eint=sales_share*cf_EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(sales_share-l_sales_share)*(cf_EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


* 4. Calculate counterfactual decomposition with log sales change due to Chinese import penetration at initial level

drop total within sum_within between sum_between cross sum_cross cf_w_Eint cf_sum_w_Eint cf_log_Sales cf_Sales cf_sumsales cf_sales_share

gen cf_log_Sales=log_Sales-delta_hat*(CIP_it-l_CIP_it)

gen cf_Sales=exp(cf_log_Sales)
egen cf_sumsales=sum(cf_Sales)
gen cf_sales_share=cf_Sales/cf_sumsales

gen cf_w_Eint=cf_sales_share*EmissionsIntensity
egen cf_sum_w_Eint=sum(cf_w_Eint)


gen total=(cf_sum_w_Eint-l_sum_w_Eint)/l_sum_w_Eint

gen within=l_sales_share*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint 
egen sum_within=sum(within)

gen between=(cf_sales_share-l_sales_share)*(l_EmissionsIntensity-l_sum_w_Eint)/l_sum_w_Eint
egen sum_between=sum(between)

gen cross=(cf_sales_share-l_sales_share)*(EmissionsIntensity-l_EmissionsIntensity)/l_sum_w_Eint
egen sum_cross=sum(cross)

sum total sum_within sum_between sum_cross


log close