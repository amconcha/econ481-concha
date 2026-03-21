clear all
set more off

global datapath   "/Users/mingxu/Dropbox/Research/OccupationalLicensing/Data/CPSraw/data"
global resultpath "/Users/mingxu/Dropbox/Research/OccupationalLicensing/Data/CPSraw/results"
global dofilepath "/Users/mingxu/Dropbox/Research/OccupationalLicensing/Data/CPSraw/dofiles"




cd $datapath
use $datapath/allmonth_analysis.dta,clear
keep if year <2020

preserve
	* Figure 1 left panel
	use $datapath/licensing_year.dta, clear
	twoway (line Licensing Year, sort lcolor(navy8) lwidth(medthick) lpattern(solid)), ytitle(Fraction of Employement Licensed (%)) xtitle(Date)  graphregion(fcolor(white) lcolor(white) ifcolor(white) ilcolor(white))
	graph export "$resultpath/Submission/figure1b.pdf", as(pdf) replace
	graph use "/Users/mingxu/Dropbox/Research/Skill-mismatch/Draft/cps_timeseries.gph"	
	graph export "$resultpath/figure1a.pdf", as(pdf) replace
restore


sort year occ2010
gen union2 = union
replace union2 = 2 if union == 3
tab union,m
replace union2 = 1 if union == 0	
by year occ2010: egen licensed_o = sum(licensed_2*wtfinl*(empstat<20))
by year occ2010: egen occpop = sum(wtfinl*(empstat<20))
gen l_share_o = licensed_o/occpop

bys year occ2010 statefip: egen licensedpop = sum(licensed_2*wtfinl*(empstat<20))
bys year occ2010 statefip: egen o_s_pop = sum(wtfinl*(empstat<20))
gen o_s_lshare = licensedpop/o_s_pop
by year : egen workpop = sum(wtfinl*(empstat<20))
gen o_share = occpop/workpop
gen occmonth1_temp = occdd_17 if mish == 4
bys cpsidp: egen occ17_month1 = max(occmonth1_temp)
drop occmonth1_temp
gen inc_temp = weeklyinc if mish == 4
bys cpsidp: egen inc_month1 = max(inc_temp)
drop inc_temp
gen faminc_temp = faminc if mish == 4
bys cpsidp: egen faminc_month1 = max(faminc_temp)
drop faminc_temp		
gen cog_temp = cognitive if mish == 4
bys cpsidp: egen cog_month1 = max(cog_temp)
drop cog_temp
gen manual_temp = manual if mish == 4
bys cpsidp: egen manual_month1 = max(manual_temp)
drop manual_temp
gen inter_temp = interpersonal if mish == 4
bys cpsidp: egen inter_month1 = max(inter_temp)
drop inter_temp
gen share_temp = o_share if mish == 4
bys cpsidp: egen o_share1 = max(share_temp)
drop share_temp

gen cog_temp = cognitive if mish == 8
bys cpsidp: egen cog_month2 = max(cog_temp)
drop cog_temp
gen manual_temp = manual if mish == 8
bys cpsidp: egen manual_month2 = max(manual_temp)
drop manual_temp
gen inter_temp = interpersonal if mish == 8
bys cpsidp: egen inter_month2 = max(inter_temp)
drop inter_temp
gen share_temp = o_share if mish == 8
bys cpsidp: egen o_share2 = max(share_temp)
drop share_temp

gen occmonth1_temp = occ2010 if mish == 4
bys cpsidp: egen occ_month1 = max(occmonth1_temp)
drop occmonth1_temp
gen occmonth1_temp = occ2010 if mish == 8
bys cpsidp: egen occ_month2 = max(occmonth1_temp)
drop occmonth1_temp
gen occmonth1_temp = occ1990 if mish == 8
bys cpsidp: egen occ_month2_90 = max(occmonth1_temp)
drop occmonth1_temp
gen statemonth1_temp = statefip if mish == 4
bys cpsidp: egen statefip1 = max(statemonth1_temp)
drop statemonth1_temp


local occ_list "l_accountant l_architect l_barber l_chiropractor l_cosmetologist l_dentalhygienist l_dentists l_funeraldirector l_insurance l_lawyers l_med_manager l_nurse l_occtherapy l_optometrist l_pestcontrol l_pharmacist l_phytherapy l_phyassist l_physician l_podiatrist l_psych l_realestate l_counselor l_socialw l_truck l_vet l_teacher"
foreach v of local occ_list{		
	quietly replace `v' = . if empstat >20
}

replace licensed_3 = 0 if  year <2015
foreach v of local occ_list{	
	quietly replace `v' = . if empstat >20
	quietly replace licensed_3 = . if `v' == . & year<2015
	quietly replace licensed_3 = 1 if `v' == 1 & year <2015

	
}

	preserve
		keep if year > 2015 & year <2020 & mish == 2 
		cap drop srate*
		count if licensed_3 == 1 & switchers !=.
		local numlicensed = r(N)
		count if licensed_3 == 0 & switchers !=.
		local numnotlicensed = r(N)
		count if switchers == 1 & licensed_3 == 1 
		local numswitcher_l = r(N)
		gen srate_l = `numswitcher_l'/`numlicensed'
		count if switchers == 1 & licensed_3 == 0 
		local numswitcher_nl = r(N)	
		gen srate_nl = `numswitcher_nl'/`numnotlicensed'
		gen srate = (`numswitcher_l'+`numswitcher_nl')/(`numlicensed'+`numnotlicensed')
		foreach v of local occ_list{	
			count if `v' == 1 & switchers  != 1
			local num_`v' = r(N)
			count if switchers  == 1 & `v' == 1
			local s_`v' = r(N)
			gen srate_`v' = `s_`v''/`num_`v''		
		}
		collapse srate*
		sum srate 
		local v = r(mean)
		save $datapath/graphswitch.dta, replace
		graph bar srate_nl srate_l_accountant srate_l_architect srate_l_barber srate_l_cosmetologist srate_l_dentalhygienist srate_l_dentists srate_l_lawyers srate_l_med_manager srate_l_nurse   srate_l_pharmacist srate_l_phytherapy  srate_l_physician  srate_l_psych srate_l_realestate srate_l_counselor srate_l_socialw srate_l_truck  srate_l_teacher srate_l_funeraldirector srate_l_insurance srate_l_optometrist srate_l_pestcontrol srate_l_vet srate_l_phyassist srate_l_occtherapy, bar(1, fcolor(gs3) fintensity(inten100) lcolor(black) lwidth(medium)) bar(2, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(3, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(4, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(5, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(6, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(7, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(8, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(9, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(10, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(11, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(12, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(13, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(14, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(15, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(16, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(17, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(18, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(19, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(20, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(21, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(22, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(23, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(24, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(25, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(26, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) ytitle(Switching Rate)  legend( order(1 "Not-Licensed" 2 "Licensed"  )) graphregion(fcolor(white))  yline(`v', lc(black) lp(-.))
		graph export "$resultpath/Submission/fig10.pdf", as(pdf) replace
	restore	
	
	preserve	
		keep if year > 2015 & year <2020 & mish == 3 
		cap drop srate*
		count if licensed_3 == 1 & switchers2 !=.
		local numlicensed = r(N)
		count if licensed_3 == 0 & switchers2 !=.
		local numnotlicensed = r(N)
		count if switchers2 == 1 & licensed_3 == 1 
		local numswitcher_l = r(N)
		gen srate2_l = `numswitcher_l'/`numlicensed'
		count if switchers2 == 1 & licensed_3 == 0 
		local numswitcher_nl = r(N)	
		gen srate2_nl = `numswitcher_nl'/`numnotlicensed'
		gen srate2 = (`numswitcher_l'+`numswitcher_nl')/(`numlicensed'+`numnotlicensed')
		foreach v of local occ_list{	
			count if `v' == 1 & switchers2 != 1
			local num_`v' = r(N)
			count if switchers2 == 1 & `v' == 1
			local s_`v' = r(N)
			gen srate2_`v' = `s_`v''/`num_`v''		
		}
		collapse srate*
		sum srate2
		local v = r(mean)
		save $datapath/graphswitch2.dta, replace		
graph bar srate2_nl srate2_l_accountant srate2_l_architect srate2_l_barber srate2_l_cosmetologist srate2_l_dentalhygienist srate2_l_lawyers srate2_l_med_manager srate2_l_nurse   srate2_l_pharmacist srate2_l_phytherapy  srate2_l_physician  srate2_l_psych srate2_l_realestate srate2_l_counselor srate2_l_socialw srate2_l_truck  srate2_l_teacher  srate2_l_insurance srate2_l_optometrist srate2_l_pestcontrol srate2_l_vet srate2_l_phyassist srate2_l_occtherapy, bar(1,fcolor(gs3) fintensity(inten100) lcolor(black) lwidth(medium)) bar(2, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(3, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(4, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(5, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(6, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(7, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(8, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(9, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(10, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(11, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(12, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(13, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(14, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(15, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(16, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(17, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(18, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(19, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(20, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(21, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(22, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(23, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(24, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(25, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) bar(26, fcolor(gray) fintensity(inten10) lcolor(gray) lwidth(vthin)) ytitle(Switching Rate)  legend( order(1 "Not-Licensed" 2 "Licensed"  )) graphregion(fcolor(white))  yline(`v', lc(black) lp(-.))		
graph export "$resultpath/Submission/fig9.pdf", as(pdf) replace
	restore

				
	*figure 2
	preserve
		keep if mish == 3
		
		collapse (mean) switchers2 licensed_3 (rawsum) weights = wtfinl [pw = wtfinl], by(occ2010)
		rename occ2010 occ1990
		egen blah = mean(weights)
		gen weights_mean1=weights/blah
		gen occlabel = occ1990 if occ1990 == 2130 | occ1990 == 3130
		replace occlabel = occ1990 if occ1990 == 3250 | occ1990 == 3010
		replace occlabel = occ1990 if occ1990 == 4760
		reg switchers2 licensed_3 
		reg switchers2 licensed_3 [aw = weights_mean1]
		predict switchershat
		gen switchers2_lable = switchers2 if occlabel !=.

		twoway (scatter switchers2 licensed_3 [aweight = weights_mean1], mcolor(gs8) msymbol(circle_hollow)) (line switchershat licensed_3, lcolor(gs0)), ytitle(Occupational Mobility) xtitle(Licensing Share) legend(off) graphregion(fcolor(white))						
	restore
	*figure3
	preserve
		keep if mish == 2
		collapse (mean) switchers licensed_3 (rawsum) weights = wtfinl [pw = wtfinl], by(occ2010)
		rename occ2010 occ1990
		egen blah = mean(weights)
		gen weights_mean1=weights/blah
		gen occlabel = occ1990 if occ1990 == 2130 | occ1990 == 3130
		replace occlabel = occ1990 if occ1990 == 3250 | occ1990 == 3010
		replace occlabel = occ1990 if occ1990 == 4760
		
		reg switchers licensed_3
		reg switchers licensed_3 [aw = weights_mean1]
		predict switchershat
		twoway (scatter switchers licensed_3 [aweight = weights_mean1], mcolor(gs8) msymbol(circle_hollow)) (line switchershat licensed_3, lcolor(gs0)), ytitle(Occupational Mobility) xtitle(Licensing Share) legend(off) graphregion(fcolor(white))
	restore

gen loginc1 = log(inc_month1)
keep if mish == 4 |mish == 8
sort cpsidp mish
bys cpsidp: gen incomediff = logincome[_n+1] - logincome[_n] if weeklyinc[_n] != 0 & weeklyinc[_n+1] != 0 & mish[_n] == mish[_n+1]-4 & cpsidp[_n] == cpsidp[_n+1]	
bys cpsidp: gen incomediff2 = logincome[_n] - logincome[_n-1] if weeklyinc[_n] != 0 & weeklyinc[_n-1] != 0 & mish[_n] == mish[_n-1]+4 & cpsidp[_n] == cpsidp[_n-1]					
set matsize 5000
gen occstate = occdd_17*100+statefip
gen haveincomediff = 0
replace haveincomediff = 1 if incomediff != .
gen haveincomediff2 = 0
replace haveincomediff2 = 1 if incomediff2 != .



bys year occ2010 statefip switchers_yr: egen m_incomediff = mean(incomediff)
bys year occ2010 statefip : egen m_switch = mean(switchers_yr)
bys year occ2010 statefip : egen m_switch2 = mean(switchers2_yr)
bys year occ2010 statefip : egen m_switchout = mean(switchout_yr)
bys year occ2010 statefip : egen m_switchin = mean(switchin_yr)
bys year occ2010 statefip switchin_yr: egen m_loginc = mean(logincome)
bys year occ2010 statefip switchers2_yr: egen m_incomediff2 = mean(incomediff2)


gen dist_cog = .
gen dist_manual =.
gen dist_inter = .
gen dist_cog2 = .
gen dist_manual2 =.
gen dist_inter2 = .


bys cpsidp: replace dist_cog = cognitive[_n+1]-cognitive[_n] if switchers_yr !=. & occ2010[_n] !=. & occ2010[_n+1] !=. & empstat[_n] < 20 & empstat[_n+1] < 20 & mish[_n] == mish[_n+1]-4 & empstat[_n] !=. & empstat[_n+1] !=.
bys cpsidp: replace dist_manual = manual[_n+1]-manual[_n] if switchers_yr !=. & occ2010[_n] !=. & occ2010[_n+1] !=. & empstat[_n] < 20 & empstat[_n+1] < 20 & mish[_n] == mish[_n+1]-4 & empstat[_n] !=. & empstat[_n+1] !=.
bys cpsidp: replace dist_inter = interpersonal[_n+1]-interpersonal[_n] if switchers_yr !=. & occ2010[_n] !=. & occ2010[_n+1] !=. & empstat[_n] < 20 & empstat[_n+1] < 20 & mish[_n] == mish[_n+1]-4 & empstat[_n] !=. & empstat[_n+1] !=.

bys cpsidp: replace dist_cog2 = cognitive[_n]-cognitive[_n-1] if switchers2_yr !=. & occ2010[_n] !=.& occ2010[_n-1] !=.  & empstat[_n] < 20 & empstat[_n-1] < 20 & mish[_n] == mish[_n-1]+4 & empstat[_n] !=. & empstat[_n-1] !=.
bys cpsidp: replace dist_manual2 = manual[_n]-manual[_n-1] if switchers2_yr !=. & occ2010[_n] !=.& occ2010[_n-1] !=.  & empstat[_n] < 20 & empstat[_n-1] < 20 & mish[_n] == mish[_n-1]+4 & empstat[_n] !=. & empstat[_n-1] !=.
bys cpsidp: replace dist_inter2 = interpersonal[_n]-interpersonal[_n-1] if switchers2_yr !=. & occ2010[_n] !=.& occ2010[_n-1] !=.  & empstat[_n] < 20 & empstat[_n-1] < 20 & mish[_n] == mish[_n-1]+4 & empstat[_n] !=. & empstat[_n-1] !=.





****** Table 4 and table 5 ****
gen occ2010state = occ2010*100+statefip


gen female = 1 if sex == 2
replace female = 0 if sex == 1
gen white = 1 if race == 1 
replace white = 0 if race == 2
gen college = 1 if edu == 1
replace college = 0 if edu == 2
rename union union_details
gen union = 1 if union2 == 2
replace union = 0 if union2 == 1
bys year statefip occ2010: egen occpop_s = sum(wtfinl*(empstat<20))
bys year statefip: egen workpop_s = sum(wtfinl*(empstat<20))
gen o_share_state = occpop_s/workpop_s

di "switch out result"
*ssc install outreg2
*ssc install reghdfe
*ssc install ftools
reghdfe switchers_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl], abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state)

di "switch in result"
reghdfe switchers2_yr licensed_3 age female white college union married loginc1 o_share_state [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month)	 vce(cluster occ2010state)	
	
di "Switch out to unemployment, J2N"	
reghdfe switchout_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)		
	

di "Switch in from unemployment, N2J"	
reghdfe switchin_yr licensed_3 age  female white college  married union  logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)	




di "Switch in from other job versus unemployment, J2J vs N2J"	
reghdfe switchin_fj_yr licensed_3 age female white college  married union logincome[pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)	
	
		

	
di "wage results. stayers"	
reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 0 ,  abs(i.occ2010 i.statefip i.year i.month) vce(cluster occ2010state)				


di "wage results. switchers, out"	
reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 1 ,  abs(i.occ2010 i.occ_month2 i.statefip i.year i.month) vce(cluster occ2010state)	


di "wage results. switchers, in"	
reghdfe incomediff2 licensed_3  age female white college  married union loginc1 [pweight = wtfinl]  if switchers2_yr == 1 ,  abs(i.occ2010 i.occ_month1 i.statefip i.year i.month) vce(cluster occ2010state)	


di "new hires wage"
reghdfe logincome licensed_3 age female white college  married if switchin_yr == 1 [pweight = wtfinl], abs(i.month i.year i.statefip i.occ2010) vce(cluster occ2010state)



*** Table 3 ***	
di "checking results about switching distance"	
reghdfe dist_cog licensed_3 age  female white college  married union logincome [pweight = wtfinl] , abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state) 
reghdfe dist_manual licensed_3 age  female white college  married union logincome [pweight = wtfinl] , abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state) 
reghdfe dist_cog licensed_3 age  female white college  married union logincome [pweight = wtfinl] if switchers_yr == 1, abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state) 
reghdfe dist_manual licensed_3 age  female white college  married union logincome [pweight = wtfinl] if switchers_yr == 1, abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state) 

reghdfe dist_cog2 licensed_3 age female white college union married loginc1 o_share_state [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) vce(cluster occ2010state)
reghdfe dist_manual2 licensed_3 age female white college union married loginc1 o_share_state [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) vce(cluster occ2010state)
reghdfe dist_cog2 licensed_3 age female white college union married loginc1 o_share_state [pweight = wtfinl] if switchers2_yr==1,  abs(i.occ2010 i.statefip i.year i.month) vce(cluster occ2010state)
reghdfe dist_manual2 licensed_3 age female white college union married loginc1 o_share_state [pweight = wtfinl] if switchers2_yr==1,  abs(i.occ2010 i.statefip i.year i.month) vce(cluster occ2010state)

reghdfe incomediff licensed_3 age female white college  married union logincome dist_cog dist_inter dist_manual [pweight = wtfinl]  if switchers_yr == 1 ,  abs(i.occ2010  i.statefip i.year i.month) vce(cluster occ2010state)



preserve
		collapse cognitive manual interpersonal licensed, by (occ1990_cps)
	
		* Set the color scheme to white
		set scheme s2color

		*Figure 5
		graph twoway ///
		  (scatter cognitive manual if licensed==0, mcolor(gs8) msize(large) msymbol(th)) ///
		  (scatter cognitive manual if licensed>0, mcolor(black) msize(huge) msymbol(oh)) ///
		  , ///
		  xlabel(, valuelabel ) ///
		  ylabel(, valuelabel ) ///
		  xtitle("Manual Skills") ///
		  ytitle("Cognitive Skills") ///
		  legend(order(1 "Unlicensed" 2 "Licensed") region(lstyle(none) ifcolor(white) ilcolor(white))) graphregion(fcolor(white))
		  graph export "$resultpath/Submission/fig5.pdf", as(pdf) replace
restore


**** Table 6 and 7 ****
quietly reg o_s_lshare i.occ2010 i.statefip  [pweight = wtfinl]
predict o_s_lsharehat
gen o_s_error = o_s_lshare-o_s_lsharehat
sum o_s_error
local sd_share = r(sd)
gen bigdeviation = (o_s_error > `sd_share' )& (o_s_error>0)
replace bigdeviation = 1 if o_s_error<0 & -1*o_s_error >`sd_share'
gen posdeviation = 0 if bigdeviation != .
replace posdeviation = 1 if  o_s_error>0 & o_s_error >`sd_share'

*ssc install ivreghdfe
*ssc install ivreg2, replace
*ssc install ranktest, replace

reghdfe switchers_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl], abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state)

ivreghdfe switchers_yr age female white college  married union  logincome  (licensed_3 = o_s_error) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)

ivreghdfe switchers_yr age female white college  married union  logincome (licensed_3 = bigdeviation posdeviation) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)

reghdfe switchers2_yr licensed_3 age  female white college  married union loginc1  [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month)	 vce(cluster occ2010state)		
			
ivreghdfe switchers2_yr age  female white college  married union loginc1 (licensed_3 = o_s_error) [pweight = wtfinl], abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)

ivreghdfe switchers2_yr age  female white college  married union loginc1  (licensed_3 = bigdeviation posdeviation) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)

reghdfe switchin_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)	

ivreghdfe switchin_yr age  female white college  married union logincome  (licensed_3 = o_s_error) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)

ivreghdfe switchin_yr age  female white college  married union logincome  (licensed_3 = bigdeviation posdeviation) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)

reghdfe switchout_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)	

ivreghdfe switchout_yr age female white college  married union logincome  (licensed_3 = o_s_error) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)

ivreghdfe switchout_yr age female white college  married union logincome  (licensed_3 = bigdeviation posdeviation) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)


reghdfe switchin_fj_yr licensed_3 age female white college  married union logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)

ivreghdfe switchin_fj_yr age female white college  married union logincome (licensed_3 = o_s_error) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)

ivreghdfe switchin_fj_yr age female white college  married union logincome (licensed_3 = bigdeviation posdeviation) [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month) cluster (occ2010state)



reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 0 ,  abs(i.occ2010 i.statefip i.year i.month)
reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 0 ,  abs(i.occ2010 i.statefip i.year i.month i.year#i.ind1990)
	
ivreghdfe incomediff age female white college  married union logincome (licensed_3 = o_s_error) [pweight = wtfinl] if switchers_yr == 0,  abs(i.occ2010 i.month i.year i.statefip ) cluster (occ2010state)

ivreghdfe incomediff age female white college  married union logincome (licensed_3 =  bigdeviation posdeviation) [pweight = wtfinl] if switchers_yr == 0,  abs(i.occ2010 i.month i.year i.statefip ) cluster (occ2010state)


reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 1 ,  abs(i.occ2010 i.occ_month2 i.statefip i.year i.month) vce(cluster occ2010state)	

ivreghdfe incomediff age female white college  married union logincome   (licensed_3 = o_s_error) [pweight = wtfinl] if switchers_yr == 1,  abs(i.occ2010 i.month i.year i.statefip i.occ_month2)  cluster (occ2010state)

ivreghdfe incomediff age female white college  married union logincome   (licensed_3 =  bigdeviation posdeviation) [pweight = wtfinl] if switchers_yr == 1,  abs(i.occ2010 i.month i.year i.statefip i.occ_month2)  cluster (occ2010state)
	


reghdfe incomediff2 licensed_3  age female white college  married union loginc1 [pweight = wtfinl]  if switchers2_yr == 1 ,  abs(i.occ2010 i.occ_month1 i.statefip i.year i.month) vce(cluster occ2010state)	

ivreghdfe incomediff2 age female white college  married union loginc1  (licensed_3 = o_s_error) [pweight = wtfinl] if switchers2_yr == 1,  abs(i.occ_month1 i.month i.year i.statefip1 i.occ2010) cluster (occ2010state)

ivreghdfe incomediff2 age female white college  married union loginc1 (licensed_3 =  bigdeviation posdeviation)  [pweight = wtfinl] if switchers2_yr == 1,  abs(i.occ_month1 i.month i.year i.statefip1 i.occ2010)  cluster (occ2010state)



reghdfe logincome licensed_3 age female white college  married if switchin_yr == 1 [pweight = wtfinl], abs(i.month i.year i.statefip i.occ2010) vce(cluster occ2010state)
	
ivreghdfe logincome age female white college  married   (licensed_3 = o_s_error) [pweight = wtfinl] if switchin_yr == 1,  abs(i.month i.year i.statefip i.occ2010) cluster (occ2010state)

ivreghdfe logincome age female white college  married  (licensed_3 =  bigdeviation posdeviation) [pweight = wtfinl] if switchin_yr == 1,  abs(i.month i.year i.statefip i.occ2010) cluster (occ2010state)






preserve
	use $datapath/rawdata/cps_00028.dta,clear
	keep if year>2015 & year <2019
	bys year month cpsidp mish: gen blah = _n
	bys year month cpsidp mish: egen bleh = max(blah)
	tab bleh
	keep if bleh == 1
	drop bleh blah
	save $datapath/newvars.dta, replace
restore
merge 1:1 year month cpsidp mish using newvars.dta, keepusing(nchild yngch eldch)
drop if _merge == 2


gen numchild = nchild
replace numchild = 3 if nchild >=2
gen youngchild = 0
replace youngchild = 1 if yngch <=5
gen nomar_yngch = 0
replace nomar_yngch = 1 if married == 0 & youngchild == 1
gen stayers = 0 if switchers_yr == 1
replace stayers = 1 if switchers_yr == 0
sort cpsidp mish
gen workboth = .
replace workboth = 0 if mish == 4 & cpsidp[_n] == cpsidp[_n+1]
replace workboth = 1 if mish == 4 & workboth == 0 & switchers_yr !=.
replace workboth = 0 if mish == 8 & cpsidp[_n] == cpsidp[_n-1]
replace workboth = 1 if mish == 8 & workboth == 0 & switchers2_yr !=.
quietly probit stayers licensed_3 age female white college  married union logincome youngchild nomar_yngch i.numchild i.occ2010 i.month i.year i.statefip i.ind1990 [pweight = wtfinl]
cap drop phat
predict phat, xb
cap drop mills_stay
cap drop  mills_switch
cap drop mills
gen mills =normalden(-phat)/normal(-phat)
gen mills_stay = normalden(phat)/normal(phat)



reghdfe incomediff licensed_3 age female white college  married union logincome mills[pweight = wtfinl]  if switchers_yr == 0 ,  abs(i.occ2010 i.statefip i.year i.month  i.ind1990  ) vce(cluster occ2010state)
quietly probit switchers2_yr licensed_3 age female white college  married union loginc1 youngchild nomar_yngch i.numchild i.occ2010 i.month i.year i.statefip [pweight = wtfinl]
cap drop phat
predict phat, xb
cap drop mills_stay
cap drop  mills_switch
gen mills_stay = normalden(phat)/normal(phat)
reghdfe incomediff2 licensed_3  age female white college  married union loginc1 mills_stay [pweight = wtfinl]  if switchers2_yr == 1 ,  abs(i.occ2010 i.occ_month1 i.statefip i.year i.month) vce(cluster occ2010state)	


*** Table 8
forvalues i = 1(1)6 {
	preserve
		keep if occdd_6 == `i'
		di `i'
		sort cpsidp year month

		quietly reghdfe switchers_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl], abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state)
		local beta = _b[licensed_3]	
		di "switching in"
		di `beta'

		quietly reghdfe switchers2_yr licensed_3 age female white college union married loginc1 o_share_state [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month)	  vce(cluster occ2010state)
		
		local beta = _b[licensed_3]	
		di "switching out"
		di `beta'

		quietly reghdfe switchout_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)		
				local beta = _b[licensed_3]	
		di "J2N"
		di `beta'

		quietly reghdfe switchin_yr licensed_3 age  female white college  married union  logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)	
				local beta = _b[licensed_3]	
		di "N2J"
		di `beta'
		

		quietly reghdfe switchin_fj_yr licensed_3 age female white college  married union logincome[pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)	vce(cluster occ2010state)	
				local beta = _b[licensed_3]	
		di "J2N N2J"
		di `beta'

		quietly reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 0 ,  abs(i.occ2010 i.statefip i.year i.month) vce(cluster occ2010state)		
				local beta = _b[licensed_3]	
		di "stayer growth"
		di `beta'
						

		quietly reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 1 ,  abs(i.occ2010 i.occ_month2 i.statefip i.year i.month) vce(cluster occ2010state)	
					local beta = _b[licensed_3]	
		di "switching out growth"
		di `beta'				

	   quietly reghdfe incomediff2 licensed_3  age female white college  married union loginc1 [pweight = wtfinl]  if switchers2_yr == 1 ,  abs(i.occ2010 i.occ_month1 i.statefip i.year i.month) vce(cluster occ2010state)	
	   		local beta = _b[licensed_3]	
		di "switching in growth"
		di `beta'

		quietly reghdfe logincome licensed_3 age female white college  married if switchin_yr == 1 [pweight = wtfinl], abs(i.month i.year i.statefip i.occ2010) vce(cluster occ2010state)
		local beta = _b[licensed_3]	
		di "new hire"
		di `beta'
		
		
		reghdfe switchers_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl], abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state)
		reghdfe switchers2_yr licensed_3 age female white college union married loginc1 o_share_state [pweight = wtfinl],  abs(i.occ2010 i.statefip i.year i.month)  vce(cluster occ2010state)
		reghdfe switchout_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)vce(cluster occ2010state)
		reghdfe switchin_yr licensed_3 age  female white college  married union  logincome [pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)vce(cluster occ2010state)
		reghdfe switchin_fj_yr licensed_3 age female white college  married union logincome[pweight = wtfinl] ,  abs(i.occ2010 i.statefip i.year i.month)vce(cluster occ2010state)
		reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 0 ,  abs(i.occ2010 i.statefip i.year i.month) vce(cluster occ2010state)
		reghdfe incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 1 ,  abs(i.occ2010 i.occ_month2 i.statefip i.year i.month) vce(cluster occ2010state)
		reghdfe incomediff2 licensed_3  age female white college  married union loginc1 [pweight = wtfinl]  if switchers2_yr == 1 ,  abs(i.occ2010 i.occ_month1 i.statefip i.year i.month) vce(cluster occ2010state)
		reghdfe logincome licensed_3 age female white college  married if switchin_yr == 1 [pweight = wtfinl], abs(i.month i.year i.statefip i.occ2010) vce(cluster occ2010state)
	restore
}



*******Table 9, 10, 11
	reg switchers_yr licensed_3 [pweight = wtfinl],  vce(cluster occ2010state)
	reg switchers_yr licensed_3 age female white college married union logincome [pweight = wtfinl], vce(cluster occ2010state)
	cap reg switchers_yr licensed_3 age  female white college  married union logincome i.occ2010 i.statefip i.year i.month [pweight = wtfinl],  vce(cluster occ2010state)   
	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')
	
	
	* Now generate switching in results
	reg switchers2_yr licensed_3 [pweight = wtfinl], vce(cluster occ2010state)
	reg switchers2_yr licensed_3 age  female white college union married loginc1 [pweight = wtfinl], vce(cluster occ2010state)
	cap reg switchers2_yr licensed_3 age female white college union married loginc1 i.occ2010 i.statefip i.year i.month [pweight = wtfinl],vce(cluster occ2010state)	
			
	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')



	
	di "Switch out to unemployment, J2N"	
	reg switchout_yr licensed_3 [pweight = wtfinl], vce(cluster occ2010state)	
	reg switchout_yr licensed_3 age  female white college  married  union logincome [pweight = wtfinl], vce(cluster occ2010state)	
	cap reg switchout_yr licensed_3 age  female white college  married union logincome i.occ2010 i.statefip i.year i.month [pweight = wtfinl] , vce(cluster occ2010state)	
	
	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')

	
	di "Switch in from unemployment, N2J"	
	reg switchin_yr licensed_3 [pweight = wtfinl], vce(cluster occ2010state)	
	reg switchin_yr licensed_3 age  female white college  married union logincome [pweight = wtfinl], vce(cluster occ2010state)	
	cap reg switchin_yr licensed_3 age  female white college  married union  logincome i.occ2010 i.statefip i.year i.month [pweight = wtfinl] ,	vce(cluster occ2010state)	

	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')


	di "Switch in from other job versus unemployment, J2J vs N2J"	
	reg switchin_fj_yr licensed_3 [pweight = wtfinl], vce(cluster occ2010state)	
	reg switchin_fj_yr licensed_3 age female white college  married union [pweight = wtfinl], vce(cluster occ2010state)	
	cap reg switchin_fj_yr licensed_3 age female white college  married union logincome i.occ2010 i.statefip i.year i.month [pweight = wtfinl] ,  vce(cluster occ2010state)	
	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')

		

	
	di "wage results. stayers"	
	reg incomediff licensed_3 [pweight = wtfinl] if switchers_yr == 0, vce(cluster occ2010state)	
	reg incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 0, vce(cluster occ2010state)	
	cap reg incomediff licensed_3 age female white college  married union logincome i.occ2010 i.statefip i.year i.month [pweight = wtfinl]  if switchers_yr == 0 ,   vce(cluster occ2010state)			
	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')



	di "wage results. switchers, out"	
	reg incomediff licensed_3 [pweight = wtfinl] if switchers_yr == 1, vce(cluster occ2010state)	
	reg incomediff licensed_3 age female white college  married union logincome [pweight = wtfinl]  if switchers_yr == 1, vce(cluster occ2010state)	
	cap reg incomediff licensed_3 age female white college  married union logincome i.occ2010 i.occ_month2 i.statefip i.month i.year [pweight = wtfinl]  if switchers_yr  == 1 ,  vce(cluster occ2010state)
	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')


	di "wage results. switchers, in"	
	reg incomediff2 licensed_3 [pweight = wtfinl] if switchers2_yr == 1, vce(cluster occ2010state)	
	reg incomediff2 licensed_3  age female white college  married union loginc1 [pweight = wtfinl]  if switchers2_yr == 1, vce(cluster occ2010state)	
	cap reg incomediff2 licensed_3  age female white college  married union loginc1 i.occ2010 i.occ_month1 i.statefip i.year i.month [pweight = wtfinl]  if switchers2_yr == 1 ,   vce(cluster occ2010state)	
	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')



	di "new hires wage"
	reg logincome licensed_3 [pweight = wtfinl] if switchin_yr == 1, vce(cluster occ2010state)	
	reg logincome licensed_3 age female white college  married [pweight = wtfinl]  if switchin_yr == 1, vce(cluster occ2010state)	
	cap reg logincome licensed_3 age female white college  married i.month i.year i.statefip i.occ2010 if switchin_yr == 1  [pweight = wtfinl], vce(cluster occ2010state)
	local beta = _b[licensed_3]	
	local r2 = e(r2)
	local r2a = e(r2_a)
	local sd = _se[licensed_3]	
	cap drop yhat 
	cap drop temp 
	cap drop weights 
	cap drop meanvar
	predict yhat
	egen temp = sum(yhat * wtfinl)
	egen weights = sum(wtfinl)
	gen meanvar = temp/weights
	sum meanvar
	local depvar = r(mean)
	di `beta'
	di `sd'
	di `beta'
	di `r2'
	di `depvar'
	di `beta'*100/`depvar'
	di `r2'*1.3
	local rmax1 = `r2'*1.3
	psacalc beta licensed_3,  rmax(`rmax1')
	psacalc delta licensed_3,  rmax(`rmax1')
	log close
	
	
	
