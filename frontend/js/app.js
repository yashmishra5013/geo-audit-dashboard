const I={en:{
title:"Panchayat Fund & Infrastructure Audit",sub:"Geo-tagged public works, sanctioned vs spent, open to every citizen",login:"Log in",logout:"Log out",
t_dash:"Dashboard",t_alerts:"Risk alerts",t_ledger:"Audit ledger",map_h:"Projects on the map",map_off:"Map background could not load (check internet). Marker positions are still correct.",map_hint:"Marker colour shows the audit status. Select a marker to open the project.",
ch_status:"Projects by audit status",ch_scheme:"Sanctioned vs spent by scheme (₹ lakh)",search:"Search project or village",all:"All statuses",export:"Download CSV",
s_green:"On track",s_yellow:"Needs review",s_red:"High risk",c_project:"Project",c_scheme:"Scheme",c_sanc:"Sanctioned",c_spent:"Spent / released",c_prog:"Progress",c_status:"Status",
k_proj:"Projects",k_sanc:"Sanctioned",k_spent:"Spent",k_prog:"Avg. progress",k_alerts:"Risk flags",k_comp:"Open complaints",k_photos:"Geo-tagged photos",
phone:"Mobile number (10 digits)",send_otp:"Send OTP",otp:"OTP",verify_otp:"Verify and log in",demo_users:"Demo mode: use a sample account (OTP is 123456).",
verify:"Verify ledger integrity",ledger_ok:"Chain intact: {n} entries checked.",ledger_bad:"Tampering detected at entries: {ids}",
a_empty:"No risk flags. All projects are within limits.",
f_over_release:"Released {released} is more than sanctioned {sanctioned}",f_over_spend:"Spent {spent} is more than released {released}",
f_spend_gap:"{spent_pct}% of the budget is spent but work is only {progress}% done",f_stale_photo:"Last geo-tagged photo is {days} days old",
f_stale_photo_none:"No geo-tagged photo uploaded yet",f_geo_mismatch:"{count} photo(s) taken away from the site (up to {max_m} m)",
f_overdue:"Deadline passed {days} days ago",f_complaints:"{n} open citizen complaints",
d_fund:"Funds",d_sanc:"Sanctioned",d_rel:"Released",d_spent:"Spent",d_prog:"Physical progress",d_flags:"Why this status",d_noflags:"No risk flags.",
d_photos:"Site photos",d_nophoto:"No photos yet.",d_comp:"Citizen complaints",d_nocomp:"No complaints.",d_contractor:"Contractor",d_deadline:"Deadline",
up_h:"Upload site photo",up_file:"Photo (JPG or PNG)",up_prog:"Progress now (%)",up_geo:"Use my current location",up_btn:"Upload photo",up_hint:"The photo's GPS tag is checked against the site. Without one, share your location.",
geo_set:"Location captured",geo_fail:"Could not read location",
fund_h:"Update funds",fund_rel:"Released (₹)",fund_sp:"Spent (₹)",fund_btn:"Save funds",
cm_h:"Report a problem",cm_txt:"What is wrong at this site?",cm_ph:"Phone (optional)",cm_btn:"Submit complaint",resolve:"Mark resolved",resolved:"Resolved",
ok_login:"Logged in as {role}",ok_photo:"Photo saved. {d} m from site: {s}",in_site:"inside geofence",out_site:"outside geofence",ok_saved:"Saved",ok_cmp:"Complaint submitted. Reference: {ref}. Follow it under Track complaint.",otp_sent:"OTP sent. Demo OTP: {otp}",
e_login_required:"Please log in first.",e_forbidden:"Your role cannot do this.",e_bad_otp:"Wrong or expired OTP.",e_rate_limited:"Too many attempts. Wait a minute.",
e_no_gps:"This photo has no GPS tag. Use 'Use my current location' and try again.",e_duplicate:"This exact photo was already uploaded.",e_bad_image:"Upload a valid JPG or PNG image.",
e_too_large:"Photo is larger than 8 MB.",e_invalid:"Please check the values you entered.",e_not_found:"Not found.",e_net:"Network error. Try again.",
role_admin:"Admin",role_engineer:"Engineer",role_citizen:"Citizen",ver_warn:"Your server is older than this page. Replace the whole project folder with the latest zip (backend\\main.py too), stop the server with Ctrl+C, run run.bat again, then press Ctrl+F5.",th_light:"☀ Light",th_mix:"◐ Mix",th_dark:"☾ Dark",t_contractors:"Contractors",t_track:"Track complaint",ct_name:"Contractor",ct_projects:"Projects",ct_risk:"Average risk",ct_mix:"High / Review / OK",ct_flags:"Main problems",
fs_over_release:"Over-released",fs_over_spend:"Over-spent",fs_spend_gap:"Spend ahead of work",fs_stale_photo:"No recent photo",fs_geo_mismatch:"Off-site photo",fs_old_photo:"Old photo",fs_overdue:"Overdue",fs_complaints:"Complaints",fs_citizen_mismatch:"Citizens disagree",fs_reused_photo:"Reused photo",fs_no_visible_change:"No visible change",
f_reused_photo:"{count} photo(s) look like pictures that were already uploaded",f_no_visible_change:"Progress rose by {jump} points but the site photos show only {pct}% visible change",
tr_h:"Track a complaint",tr_help:"Enter the reference you received when you submitted the complaint, for example C-000123.",tr_btn:"Track",tr_none:"No complaint found with this reference.",tr_noreply:"No reply yet.",tr_upd:"updated",tr_open:"Open the project",
cs_open:"Open",cs_in_review:"In review",cs_resolved:"Resolved",cs_reply:"Reply",cs_reply_ph:"Reply to the citizen",cs_save:"Save",
ba_h:"Before and after",ba_before:"Before",ba_after:"After",ba_ok:"Visible change",ba_bad:"No visible change",ba_sum:"About {pct}% of the picture changed while reported progress moved by {jump} points.",ba_heat:"Show changed areas in red",ba_note:"An indicator, not proof. A different angle or season can also change a picture.",
tl_h:"Timeline",tl_none:"No events yet.",ev_sanction:"Budget sanctioned",ev_release:"Funds released",ev_expenditure:"Spending recorded",ev_funds:"Funds updated",ev_photo:"Site photo added",ev_audit:"Citizen audit",ev_complaint:"Complaint filed",ev_complaint_status:"Complaint updated",ev_resolve:"Complaint resolved",ev_other:"Update",
reused_warn:"Warning: this picture looks like one that was already uploaded.",rep_btn:"Download PDF report",rep_all:"Panchayat report (PDF)",qr_h:"Site QR code",qr_hint:"Print it and fix it on the site board. Anyone who scans it opens this project.",qr_print:"Printable QR",base_street:"Map",base_sat:"Satellite",d_sat:"Site on satellite imagery",d_sat_hint:"Orange circle is the 200 m geofence. Green and red dots are where photos were taken.",
up_kind:"Photo source",k_field:"Field photo",k_drone:"Drone",k_satellite:"Satellite",bad_kind:"Choose a valid photo source.",
au_h:"Citizen audits",au_sum:"{n} citizen audit(s) report about {avg}% done, against {rep}% reported.",au_none:"No citizen audits yet. Be the first to verify this work.",au_login:"Log in to submit your own audit of this work.",
au_form:"Audit this work",au_verdict:"What do you see on site?",au_prog:"Your estimate of work done (%)",au_note:"Comment (optional)",au_btn:"Submit audit",au_ok:"Audit submitted. Thank you.",
v_complete:"Work complete",v_partial:"Partly done",v_not_started:"Not started",v_not_found:"Nothing at this location",e_already_audited:"You have already audited this project.",e_bad_kind:"Choose a valid photo source.",
f_old_photo:"{count} photo(s) were taken up to {days} days before they were uploaded",f_citizen_mismatch:"{n} citizens see about {avg}% done, but {reported}% is reported",e_bad_file:"Could not read this file. Save it as CSV (comma separated) and try again.",e_too_many:"Too many rows. Import up to 500 projects at a time.",
imp_btn:"Import CSV",imp_h:"Import projects from CSV",imp_help:"Fill the template in Excel, save it as CSV and upload. Required columns: name, village, scheme, lat, lon, sanctioned, deadline. Amounts are in rupees. Projects already present (same name and village) are skipped. If any row has a problem, nothing is imported.",
imp_tpl:"Download template",imp_file:"CSV file",imp_go:"Import projects",imp_ok:"{n} projects imported, {s} skipped (already exist).",imp_fail:"Nothing was imported. Fix these rows and try again:",imp_row:"Row {r}",
ie_missing:"{f} is required",ie_number:"{f} must be a number",ie_range:"{f} is out of range",ie_date:"deadline must be a date like 2027-03-31 or 31-03-2027",ie_progress:"progress must be between 0 and 100",ie_missing_column:"Column '{f}' is missing in the header row",l_time:"Time",l_kind:"Event",l_proj:"Project",l_hash:"Hash"},
hi:{title:"पंचायत निधि एवं अवसंरचना ऑडिट",sub:"जियो-टैग्ड सार्वजनिक कार्य, स्वीकृत बनाम खर्च, हर नागरिक के लिए खुला",login:"लॉग इन",logout:"लॉग आउट",
t_dash:"डैशबोर्ड",t_alerts:"जोखिम अलर्ट",t_ledger:"ऑडिट बही",map_h:"नक्शे पर परियोजनाएँ",map_off:"नक्शे की पृष्ठभूमि लोड नहीं हुई (इंटरनेट जाँचें)। मार्कर की जगह फिर भी सही है।",map_hint:"मार्कर का रंग ऑडिट स्थिति दिखाता है। परियोजना खोलने के लिए मार्कर चुनें।",
ch_status:"ऑडिट स्थिति के अनुसार परियोजनाएँ",ch_scheme:"योजना अनुसार स्वीकृत बनाम खर्च (₹ लाख)",search:"परियोजना या गाँव खोजें",all:"सभी स्थितियाँ",export:"CSV डाउनलोड",
s_green:"ठीक चल रही",s_yellow:"समीक्षा ज़रूरी",s_red:"उच्च जोखिम",c_project:"परियोजना",c_scheme:"योजना",c_sanc:"स्वीकृत",c_spent:"खर्च / जारी",c_prog:"प्रगति",c_status:"स्थिति",
k_proj:"परियोजनाएँ",k_sanc:"स्वीकृत",k_spent:"खर्च",k_prog:"औसत प्रगति",k_alerts:"जोखिम संकेत",k_comp:"खुली शिकायतें",k_photos:"जियो-टैग्ड फ़ोटो",
phone:"मोबाइल नंबर (10 अंक)",send_otp:"OTP भेजें",otp:"OTP",verify_otp:"सत्यापित करें और लॉग इन करें",demo_users:"डेमो मोड: नमूना खाता चुनें (OTP 123456 है)।",
verify:"बही की अखंडता जाँचें",ledger_ok:"श्रृंखला सुरक्षित: {n} प्रविष्टियाँ जाँची गईं।",ledger_bad:"इन प्रविष्टियों में छेड़छाड़ मिली: {ids}",
a_empty:"कोई जोखिम संकेत नहीं। सभी परियोजनाएँ सीमा में हैं।",
f_over_release:"जारी राशि {released} स्वीकृत {sanctioned} से अधिक है",f_over_spend:"खर्च {spent} जारी राशि {released} से अधिक है",
f_spend_gap:"बजट का {spent_pct}% खर्च हो चुका है पर काम केवल {progress}% हुआ है",f_stale_photo:"आख़िरी जियो-टैग्ड फ़ोटो {days} दिन पुरानी है",
f_stale_photo_none:"अभी तक कोई जियो-टैग्ड फ़ोटो अपलोड नहीं हुई",f_geo_mismatch:"{count} फ़ोटो साइट से दूर ली गईं (अधिकतम {max_m} मी.)",
f_overdue:"समय-सीमा {days} दिन पहले बीत चुकी",f_complaints:"{n} खुली नागरिक शिकायतें",
d_fund:"निधि",d_sanc:"स्वीकृत",d_rel:"जारी",d_spent:"खर्च",d_prog:"भौतिक प्रगति",d_flags:"यह स्थिति क्यों",d_noflags:"कोई जोखिम संकेत नहीं।",
d_photos:"साइट की फ़ोटो",d_nophoto:"अभी कोई फ़ोटो नहीं।",d_comp:"नागरिक शिकायतें",d_nocomp:"कोई शिकायत नहीं।",d_contractor:"ठेकेदार",d_deadline:"समय-सीमा",
up_h:"साइट फ़ोटो अपलोड करें",up_file:"फ़ोटो (JPG या PNG)",up_prog:"अभी की प्रगति (%)",up_geo:"मेरी वर्तमान लोकेशन लें",up_btn:"फ़ोटो अपलोड करें",up_hint:"फ़ोटो के GPS टैग को साइट से मिलाया जाता है। टैग न हो तो अपनी लोकेशन साझा करें।",
geo_set:"लोकेशन मिल गई",geo_fail:"लोकेशन नहीं मिली",
fund_h:"निधि अपडेट करें",fund_rel:"जारी (₹)",fund_sp:"खर्च (₹)",fund_btn:"निधि सहेजें",
cm_h:"समस्या बताएँ",cm_txt:"इस साइट पर क्या गड़बड़ है?",cm_ph:"फ़ोन (वैकल्पिक)",cm_btn:"शिकायत भेजें",resolve:"निपटाया गया",resolved:"निपटाई गई",
ok_login:"{role} के रूप में लॉग इन हुए",ok_photo:"फ़ोटो सहेजी गई। साइट से {d} मी.: {s}",in_site:"दायरे के भीतर",out_site:"दायरे के बाहर",ok_saved:"सहेजा गया",ok_cmp:"शिकायत दर्ज हुई। संदर्भ: {ref}। इसे 'शिकायत ट्रैक करें' में देखें।",otp_sent:"OTP भेजा गया। डेमो OTP: {otp}",
e_login_required:"पहले लॉग इन करें।",e_forbidden:"आपकी भूमिका यह नहीं कर सकती।",e_bad_otp:"OTP गलत है या समाप्त हो गया।",e_rate_limited:"बहुत प्रयास हो गए। एक मिनट रुकें।",
e_no_gps:"इस फ़ोटो में GPS टैग नहीं है। 'मेरी वर्तमान लोकेशन लें' दबाकर फिर कोशिश करें।",e_duplicate:"यही फ़ोटो पहले अपलोड हो चुकी है।",e_bad_image:"सही JPG या PNG फ़ोटो अपलोड करें।",
e_too_large:"फ़ोटो 8 MB से बड़ी है।",e_invalid:"दर्ज मान जाँच लें।",e_not_found:"नहीं मिला।",e_net:"नेटवर्क त्रुटि। फिर कोशिश करें।",
role_admin:"एडमिन",role_engineer:"इंजीनियर",role_citizen:"नागरिक",ver_warn:"आपका सर्वर इस पेज से पुराना है। पूरा प्रोजेक्ट फ़ोल्डर नए zip से बदलें (backend\\main.py भी), सर्वर को Ctrl+C से बंद करें, run.bat फिर चलाएँ और Ctrl+F5 दबाएँ।",th_light:"☀ लाइट",th_mix:"◐ मिक्स",th_dark:"☾ डार्क",t_contractors:"ठेकेदार",t_track:"शिकायत ट्रैक करें",ct_name:"ठेकेदार",ct_projects:"परियोजनाएँ",ct_risk:"औसत जोखिम",ct_mix:"लाल / पीला / हरा",ct_flags:"मुख्य समस्याएँ",
fs_over_release:"ज़्यादा जारी",fs_over_spend:"ज़्यादा खर्च",fs_spend_gap:"काम से आगे खर्च",fs_stale_photo:"ताज़ा फ़ोटो नहीं",fs_geo_mismatch:"साइट से दूर फ़ोटो",fs_old_photo:"पुरानी फ़ोटो",fs_overdue:"समय-सीमा पार",fs_complaints:"शिकायतें",fs_citizen_mismatch:"नागरिक असहमत",fs_reused_photo:"दोहराई फ़ोटो",fs_no_visible_change:"बदलाव नहीं दिखा",
f_reused_photo:"{count} फ़ोटो पहले अपलोड हुई तस्वीरों जैसी दिखती हैं",f_no_visible_change:"प्रगति {jump} अंक बढ़ी, पर साइट की फ़ोटो में केवल {pct}% बदलाव दिखता है",
tr_h:"शिकायत ट्रैक करें",tr_help:"शिकायत करते समय मिला संदर्भ नंबर लिखें, जैसे C-000123।",tr_btn:"देखें",tr_none:"इस संदर्भ से कोई शिकायत नहीं मिली।",tr_noreply:"अभी कोई जवाब नहीं आया।",tr_upd:"अपडेट",tr_open:"परियोजना खोलें",
cs_open:"खुली",cs_in_review:"समीक्षा में",cs_resolved:"निपटाई गई",cs_reply:"जवाब",cs_reply_ph:"नागरिक को जवाब लिखें",cs_save:"सहेजें",
ba_h:"पहले और बाद",ba_before:"पहले",ba_after:"बाद",ba_ok:"बदलाव दिखता है",ba_bad:"कोई बदलाव नहीं दिखता",ba_sum:"रिपोर्ट की प्रगति {jump} अंक बढ़ी, जबकि तस्वीर का लगभग {pct}% हिस्सा बदला।",ba_heat:"बदले हिस्से लाल रंग में दिखाएँ",ba_note:"यह संकेत है, सबूत नहीं। अलग कोण या मौसम से भी तस्वीर बदल सकती है।",
tl_h:"घटनाक्रम",tl_none:"अभी कोई घटना नहीं।",ev_sanction:"बजट स्वीकृत",ev_release:"राशि जारी",ev_expenditure:"खर्च दर्ज",ev_funds:"निधि अपडेट",ev_photo:"साइट फ़ोटो जुड़ी",ev_audit:"नागरिक ऑडिट",ev_complaint:"शिकायत दर्ज",ev_complaint_status:"शिकायत अपडेट",ev_resolve:"शिकायत निपटाई",ev_other:"अपडेट",
reused_warn:"चेतावनी: यह तस्वीर पहले अपलोड हुई तस्वीर जैसी दिखती है।",rep_btn:"PDF रिपोर्ट डाउनलोड करें",rep_all:"पंचायत रिपोर्ट (PDF)",qr_h:"साइट का QR कोड",qr_hint:"इसे प्रिंट करके साइट के बोर्ड पर लगाएँ। स्कैन करते ही यही परियोजना खुलेगी।",qr_print:"प्रिंट योग्य QR",base_street:"नक्शा",base_sat:"सैटेलाइट",d_sat:"सैटेलाइट इमेज में साइट",d_sat_hint:"नारंगी घेरा 200 मी. का जियोफ़ेंस है। हरे और लाल बिंदु फ़ोटो की जगह दिखाते हैं।",
up_kind:"फ़ोटो का स्रोत",k_field:"साइट की फ़ोटो",k_drone:"ड्रोन",k_satellite:"सैटेलाइट",
au_h:"नागरिक ऑडिट",au_sum:"{n} नागरिक ऑडिट के अनुसार काम लगभग {avg}% हुआ है, जबकि रिपोर्ट में {rep}% है।",au_none:"अभी कोई नागरिक ऑडिट नहीं। इस काम को सत्यापित करने वाले पहले बनें।",au_login:"इस काम का अपना ऑडिट भेजने के लिए लॉग इन करें।",
au_form:"इस काम का ऑडिट करें",au_verdict:"आपको साइट पर क्या दिखता है?",au_prog:"आपके अनुसार काम कितना हुआ (%)",au_note:"टिप्पणी (वैकल्पिक)",au_btn:"ऑडिट भेजें",au_ok:"ऑडिट दर्ज हुआ। धन्यवाद।",
v_complete:"काम पूरा",v_partial:"आंशिक हुआ",v_not_started:"शुरू नहीं हुआ",v_not_found:"इस जगह कुछ नहीं है",e_already_audited:"आप इस परियोजना का ऑडिट कर चुके हैं।",e_bad_kind:"फ़ोटो का सही स्रोत चुनें।",
f_old_photo:"{count} फ़ोटो अपलोड से {days} दिन तक पहले ली गई थीं",f_citizen_mismatch:"{n} नागरिकों के अनुसार काम लगभग {avg}% हुआ है, पर रिपोर्ट में {reported}% है",e_bad_file:"यह फ़ाइल पढ़ी नहीं जा सकी। इसे CSV (कॉमा से अलग) के रूप में सहेजकर फिर कोशिश करें।",e_too_many:"बहुत ज़्यादा पंक्तियाँ। एक बार में अधिकतम 500 परियोजनाएँ जोड़ें।",
imp_btn:"CSV आयात करें",imp_h:"CSV से परियोजनाएँ जोड़ें",imp_help:"टेम्पलेट को Excel में भरें, CSV के रूप में सहेजें और अपलोड करें। ज़रूरी कॉलम: name, village, scheme, lat, lon, sanctioned, deadline। राशि रुपये में लिखें। जो परियोजना पहले से है (वही नाम और गाँव) उसे छोड़ दिया जाता है। किसी भी पंक्ति में गड़बड़ी हो तो कुछ भी जोड़ा नहीं जाएगा।",
imp_tpl:"टेम्पलेट डाउनलोड करें",imp_file:"CSV फ़ाइल",imp_go:"परियोजनाएँ जोड़ें",imp_ok:"{n} परियोजनाएँ जुड़ीं, {s} छोड़ी गईं (पहले से मौजूद)।",imp_fail:"कुछ भी नहीं जोड़ा गया। इन पंक्तियों को ठीक करके फिर कोशिश करें:",imp_row:"पंक्ति {r}",
ie_missing:"{f} ज़रूरी है",ie_number:"{f} एक संख्या होनी चाहिए",ie_range:"{f} सीमा से बाहर है",ie_date:"deadline तारीख होनी चाहिए, जैसे 2027-03-31 या 31-03-2027",ie_progress:"progress 0 से 100 के बीच होना चाहिए",ie_missing_column:"हेडर पंक्ति में कॉलम '{f}' नहीं है",l_time:"समय",l_kind:"घटना",l_proj:"परियोजना",l_hash:"हैश"}};
/* Texts for bills, milestones, schedule, notifications, panchayats and trends (merged into the main dictionary). */
Object.assign(I.en,{
t_trends:"Trends & delays",t_pans:"Panchayats",pan_all:"All panchayats (district)",pan_label:"Panchayat",bell:"Notifications",k_billed:"Billed",k_delayed:"Late projects",
f_unbilled_spend:"{spent} is recorded as spent but bills cover only {billed}",f_bills_over_sanction:"Bills of {billed} are more than the sanctioned {sanctioned}",f_bill_flagged:"{count} bill(s) need review",
f_release_ahead:"Released {released} is more than the {allowed} that verified work allows",f_milestone_late:"{count} stage(s) are past their due date, first: {name}",f_projected_delay:"At the current speed the work finishes about {days} days after the deadline",
fs_unbilled_spend:"Spending without bills",fs_bills_over_sanction:"Bills above sanction",fs_bill_flagged:"Bill needs review",fs_release_ahead:"Release ahead of work",fs_milestone_late:"Stage late",fs_projected_delay:"Projected delay",
pl_h:"Schedule",pl_sum:"Planned progress by today: {exp}%. Actual: {act}%.",pl_plan:"Plan",pl_act:"Actual",pl_early:"At the current speed ({spd} points a week) it finishes on {d}, {n} days before the deadline.",pl_late:"At the current speed ({spd} points a week) it finishes on {d}, {n} days after the deadline.",pl_ontime:"At the current speed ({spd} points a week) it finishes on {d}, right on the deadline.",pl_noproj:"Not enough photos yet to project a finish date.",pl_done:"Work is complete.",
sc_on_time:"On schedule",sc_at_risk:"At risk",sc_delayed:"Delayed",sc_overdue:"Overdue",sc_done:"Done",
ms_h:"Stages of work and fund release",ms_none:"No stages defined yet. Without stages, released money cannot be checked against verified work.",ms_name:"Stage",ms_share:"Share",ms_need:"Needs progress",ms_due:"Due",ms_state:"State",ms_verified:"Verified",ms_ready:"Proof ready",ms_waiting:"Waiting for proof",ms_verify:"Verify",ms_del:"Remove",
ms_tpl:"Create the 4 standard stages",ms_add_h:"Add a stage",ms_name_l:"Stage name",ms_share_l:"Share of sanction (%)",ms_need_l:"Progress needed (%)",ms_due_l:"Due date",ms_add_btn:"Add stage",
ms_rel:"May be released now: {allowed} ({pct}% of sanction: {adv}% advance + {ver}% verified stages + the stage in progress, capped at 100%). Released so far: {released}.",ms_head_ok:"Room to release: {n}",ms_head_bad:"Released {n} more than verified work allows",ms_proof:"Progress proven by site photos: {p}%",
ms_hint:"A stage can be verified only when a photo taken at the site (inside the geofence, not re-used) shows the progress it needs.",ok_ms:"Stage saved",
e_no_proof:"No site photo shows this progress yet, so the stage cannot be verified.",e_share_over_100:"Stages cannot add up to more than 100% of the sanction.",e_has_milestones:"This project already has stages.",e_already_verified:"A verified stage cannot be removed.",
bl_h:"Bills",bl_sum:"{n} bill(s) worth {billed}: {pct}% of the {spent} recorded as spent.",bl_sum_none:"No bills uploaded yet. Recorded spending: {spent}.",bl_vendor:"Vendor",bl_no:"Bill no.",bl_amt:"Amount",bl_date:"Bill date",bl_status:"Status",bl_file:"View",
bl_up_h:"Upload a bill",bl_up_file:"Bill (PDF, JPG or PNG)",bl_up_btn:"Upload bill",bl_ms:"Against stage (optional)",bl_note:"Note (optional)",bl_matched:"Matches",bl_verified:"Verified",bl_flagged:"Needs review",bl_rejected:"Rejected",bl_verify:"Verify",bl_reject:"Reject",bl_ok:"Bill saved: {st}",
bw_duplicate_number:"same bill number already used by this vendor",bw_future_date:"dated in the future",bw_before_start:"dated before the project started",bw_vendor_mismatch:"vendor is not the project's contractor",bw_over_milestone:"amount is above the stage it is billed against",bw_over_sanction:"bills now exceed the sanctioned amount",
e_bad_bill_file:"Upload a PDF, JPG or PNG bill.",e_bad_date:"Enter a valid date.",e_exists:"This name already exists.",
pn_h:"Panchayats in the district",pn_name:"Panchayat",pn_proj:"Projects",pn_sanc:"Sanctioned",pn_spent:"Spent",pn_prog:"Avg. progress",pn_risk:"Average risk",pn_mix:"High / Review / OK",pn_late:"Late",pn_comp:"Complaints",
pn_hint:"Select a row to see only that panchayat everywhere in the dashboard.",pn_add_h:"Add a panchayat",pn_edit_h:"Edit panchayat",pn_block:"Block",pn_district:"District",pn_state:"State",pn_email:"Alert e-mails (comma separated)",pn_save:"Save",pn_cancel:"Cancel",pn_edit:"Edit",pn_saved:"Panchayat saved",
tr_money:"Money and progress by month",tr_act:"Photos and complaints by month",tr_released:"Released (₹ lakh)",tr_spent:"Spent (₹ lakh)",tr_billed:"Billed (₹ lakh)",tr_progress:"Avg. progress (%)",tr_photos:"Photos",tr_compl:"New complaints",
dl_h:"Schedule: planned vs actual",dl_proj:"Project",dl_deadline:"Deadline",dl_plan:"Plan / actual",dl_speed:"Speed per week",dl_finish:"Projected finish",dl_delay:"Against deadline",dl_state:"State",dl_pts:"{n} pts",dl_d:"{n} days",
nf_h:"Notifications",nf_none:"Nothing yet.",nf_scan:"Check deadlines now",nf_test:"Send test message",nf_ch:"In the app always. Outside the app: {list}.",nf_ch_none:"nothing set up (see README)",nf_scanned:"{n} new notice(s)",nf_sent:"Test message created",
n_risk_up:"{project}, {village}: risk is now {status} ({risk}/100). New: {new}.",n_new_flag:"{project}, {village}: new risk flag: {new}.",n_geo_fail:"{project}, {village}: a photo was taken {dist_m} m from the site.",n_reused_photo:"{project}, {village}: an uploaded photo looks like one used before.",
n_complaint_new:"New complaint {ref} for {project}, {village}.",n_complaint_update:"Complaint {ref} is now {status}.",n_bill_flagged:"{project}: bill {bill_no} ({amount}) needs review: {why}.",n_milestone_verified:"{project}: stage '{name}' verified. Up to {allowed} can now be released.",
n_deadline_soon:"{project}, {village}: deadline in {days} days, work is {progress}% done.",n_milestone_late:"{project}: stage '{name}' is past its due date.",n_stale_photo:"{project}, {village}: no site photo for {days} days.",n_test:"Test message.",
sev_info:"Info",sev_warn:"Warning",sev_critical:"Critical",
ev_bill:"Bill uploaded",ev_bill_review:"Bill reviewed",ev_milestone_add:"Stage added",ev_milestone_verified:"Stage verified",ev_milestone_delete:"Stage removed",ev_panchayat_add:"Panchayat added",ev_panchayat_update:"Panchayat updated"});
Object.assign(I.hi,{
t_trends:"रुझान और देरी",t_pans:"पंचायतें",pan_all:"सभी पंचायतें (ज़िला)",pan_label:"पंचायत",bell:"सूचनाएँ",k_billed:"बिल",k_delayed:"देरी वाली परियोजनाएँ",
f_unbilled_spend:"{spent} खर्च दर्ज है पर बिल केवल {billed} के हैं",f_bills_over_sanction:"{billed} के बिल स्वीकृत {sanctioned} से अधिक हैं",f_bill_flagged:"{count} बिल की जाँच ज़रूरी है",
f_release_ahead:"जारी राशि {released} सत्यापित काम से मिलने वाली {allowed} से अधिक है",f_milestone_late:"{count} चरण की तारीख निकल चुकी है, पहला: {name}",f_projected_delay:"मौजूदा रफ़्तार से काम समय-सीमा के लगभग {days} दिन बाद पूरा होगा",
fs_unbilled_spend:"बिल के बिना खर्च",fs_bills_over_sanction:"स्वीकृति से ज़्यादा बिल",fs_bill_flagged:"बिल की जाँच",fs_release_ahead:"काम से आगे राशि जारी",fs_milestone_late:"चरण देर से",fs_projected_delay:"देरी का अनुमान",
pl_h:"समय-सारणी",pl_sum:"आज तक की योजना के अनुसार प्रगति: {exp}%। असल में: {act}%।",pl_plan:"योजना",pl_act:"असल",pl_early:"मौजूदा रफ़्तार ({spd} अंक प्रति सप्ताह) से काम {d} को, समय-सीमा से {n} दिन पहले पूरा होगा।",pl_late:"मौजूदा रफ़्तार ({spd} अंक प्रति सप्ताह) से काम {d} को, समय-सीमा के {n} दिन बाद पूरा होगा।",pl_ontime:"मौजूदा रफ़्तार ({spd} अंक प्रति सप्ताह) से काम ठीक समय-सीमा {d} को पूरा होगा।",pl_noproj:"पूरा होने की तारीख का अनुमान लगाने के लिए अभी पर्याप्त फ़ोटो नहीं हैं।",pl_done:"काम पूरा हो चुका है।",
sc_on_time:"समय पर",sc_at_risk:"जोखिम में",sc_delayed:"देरी से",sc_overdue:"समय-सीमा पार",sc_done:"पूरा",
ms_h:"काम के चरण और राशि जारी करना",ms_none:"अभी कोई चरण तय नहीं है। चरणों के बिना जारी राशि को सत्यापित काम से मिलाया नहीं जा सकता।",ms_name:"चरण",ms_share:"हिस्सा",ms_need:"ज़रूरी प्रगति",ms_due:"तारीख",ms_state:"स्थिति",ms_verified:"सत्यापित",ms_ready:"सबूत तैयार",ms_waiting:"सबूत का इंतज़ार",ms_verify:"सत्यापित करें",ms_del:"हटाएँ",
ms_tpl:"4 मानक चरण बनाएँ",ms_add_h:"चरण जोड़ें",ms_name_l:"चरण का नाम",ms_share_l:"स्वीकृत राशि का हिस्सा (%)",ms_need_l:"ज़रूरी प्रगति (%)",ms_due_l:"तारीख",ms_add_btn:"चरण जोड़ें",
ms_rel:"अभी जारी हो सकती है: {allowed} (स्वीकृत राशि का {pct}%: {adv}% अग्रिम + {ver}% सत्यापित चरण + चल रहा चरण, अधिकतम 100%)। अब तक जारी: {released}।",ms_head_ok:"जारी करने की गुंजाइश: {n}",ms_head_bad:"सत्यापित काम से {n} ज़्यादा जारी हुआ",ms_proof:"साइट फ़ोटो से सिद्ध प्रगति: {p}%",
ms_hint:"चरण तभी सत्यापित हो सकता है जब साइट पर ली गई फ़ोटो (जियोफ़ेंस के भीतर, दोहराई हुई नहीं) उसकी ज़रूरी प्रगति दिखाए।",ok_ms:"चरण सहेजा गया",
e_no_proof:"किसी साइट फ़ोटो में अभी यह प्रगति नहीं दिखती, इसलिए चरण सत्यापित नहीं हो सकता।",e_share_over_100:"चरणों का जोड़ स्वीकृत राशि के 100% से अधिक नहीं हो सकता।",e_has_milestones:"इस परियोजना में चरण पहले से हैं।",e_already_verified:"सत्यापित चरण हटाया नहीं जा सकता।",
bl_h:"बिल",bl_sum:"{n} बिल, कुल {billed}: दर्ज खर्च {spent} का {pct}%।",bl_sum_none:"अभी कोई बिल अपलोड नहीं हुआ। दर्ज खर्च: {spent}।",bl_vendor:"विक्रेता",bl_no:"बिल नंबर",bl_amt:"राशि",bl_date:"बिल की तारीख",bl_status:"स्थिति",bl_file:"देखें",
bl_up_h:"बिल अपलोड करें",bl_up_file:"बिल (PDF, JPG या PNG)",bl_up_btn:"बिल अपलोड करें",bl_ms:"किस चरण के लिए (वैकल्पिक)",bl_note:"टिप्पणी (वैकल्पिक)",bl_matched:"मेल खाता है",bl_verified:"सत्यापित",bl_flagged:"जाँच ज़रूरी",bl_rejected:"अस्वीकृत",bl_verify:"सत्यापित करें",bl_reject:"अस्वीकार करें",bl_ok:"बिल सहेजा गया: {st}",
bw_duplicate_number:"इसी विक्रेता का यही बिल नंबर पहले आ चुका है",bw_future_date:"बिल की तारीख आगे की है",bw_before_start:"बिल की तारीख परियोजना शुरू होने से पहले की है",bw_vendor_mismatch:"विक्रेता परियोजना का ठेकेदार नहीं है",bw_over_milestone:"राशि उस चरण से ज़्यादा है जिसके लिए बिल है",bw_over_sanction:"बिल अब स्वीकृत राशि से ज़्यादा हो गए",
e_bad_bill_file:"PDF, JPG या PNG बिल अपलोड करें।",e_bad_date:"सही तारीख लिखें।",e_exists:"यह नाम पहले से मौजूद है।",
pn_h:"ज़िले की पंचायतें",pn_name:"पंचायत",pn_proj:"परियोजनाएँ",pn_sanc:"स्वीकृत",pn_spent:"खर्च",pn_prog:"औसत प्रगति",pn_risk:"औसत जोखिम",pn_mix:"लाल / पीला / हरा",pn_late:"देरी",pn_comp:"शिकायतें",
pn_hint:"किसी पंचायत की पंक्ति चुनें तो पूरे डैशबोर्ड में सिर्फ़ वही पंचायत दिखेगी।",pn_add_h:"पंचायत जोड़ें",pn_edit_h:"पंचायत बदलें",pn_block:"ब्लॉक",pn_district:"ज़िला",pn_state:"राज्य",pn_email:"अलर्ट ई-मेल (कॉमा से अलग)",pn_save:"सहेजें",pn_cancel:"रद्द करें",pn_edit:"बदलें",pn_saved:"पंचायत सहेजी गई",
tr_money:"महीने के अनुसार राशि और प्रगति",tr_act:"महीने के अनुसार फ़ोटो और शिकायतें",tr_released:"जारी (₹ लाख)",tr_spent:"खर्च (₹ लाख)",tr_billed:"बिल (₹ लाख)",tr_progress:"औसत प्रगति (%)",tr_photos:"फ़ोटो",tr_compl:"नई शिकायतें",
dl_h:"समय-सारणी: योजना बनाम असल",dl_proj:"परियोजना",dl_deadline:"समय-सीमा",dl_plan:"योजना / असल",dl_speed:"प्रति सप्ताह रफ़्तार",dl_finish:"अनुमानित समाप्ति",dl_delay:"समय-सीमा से अंतर",dl_state:"स्थिति",dl_pts:"{n} अंक",dl_d:"{n} दिन",
nf_h:"सूचनाएँ",nf_none:"अभी कुछ नहीं।",nf_scan:"समय-सीमाएँ अभी जाँचें",nf_test:"परीक्षण संदेश भेजें",nf_ch:"ऐप में हमेशा। ऐप के बाहर: {list}।",nf_ch_none:"कुछ तय नहीं (README देखें)",nf_scanned:"{n} नई सूचना",nf_sent:"परीक्षण संदेश बन गया",
n_risk_up:"{project}, {village}: जोखिम अब {status} ({risk}/100)। नया: {new}।",n_new_flag:"{project}, {village}: नया जोखिम संकेत: {new}।",n_geo_fail:"{project}, {village}: फ़ोटो साइट से {dist_m} मी. दूर ली गई।",n_reused_photo:"{project}, {village}: अपलोड की गई फ़ोटो पहले इस्तेमाल हुई फ़ोटो जैसी है।",
n_complaint_new:"{project}, {village} के लिए नई शिकायत {ref}।",n_complaint_update:"शिकायत {ref} की स्थिति: {status}।",n_bill_flagged:"{project}: बिल {bill_no} ({amount}) की जाँच ज़रूरी: {why}।",n_milestone_verified:"{project}: चरण '{name}' सत्यापित। अब {allowed} तक जारी हो सकते हैं।",
n_deadline_soon:"{project}, {village}: समय-सीमा में {days} दिन बचे, काम {progress}% हुआ है।",n_milestone_late:"{project}: चरण '{name}' की तारीख निकल चुकी है।",n_stale_photo:"{project}, {village}: {days} दिन से साइट की फ़ोटो नहीं आई।",n_test:"परीक्षण संदेश।",
sev_info:"सूचना",sev_warn:"चेतावनी",sev_critical:"गंभीर",
ev_bill:"बिल अपलोड",ev_bill_review:"बिल की समीक्षा",ev_milestone_add:"चरण जुड़ा",ev_milestone_verified:"चरण सत्यापित",ev_milestone_delete:"चरण हटा",ev_panchayat_add:"पंचायत जुड़ी",ev_panchayat_update:"पंचायत अपडेट"});

const $=(s,r=document)=>r.querySelector(s);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let pan=localStorage.getItem("pan")||"",pans=[],lang=localStorage.getItem("lang")||"en",token=localStorage.getItem("token")||"",me={role:"guest"},projects=[],stats=null,map,markers,charts={},openId=null,tab="dash";
const t=(k,p={})=>(I[lang][k]??I.en[k]??k).replace(/\{(\w+)\}/g,(_,x)=>p[x]??"");
const inr=n=>n>=1e7?"₹"+(n/1e7).toFixed(2)+" Cr":n>=1e5?"₹"+(n/1e5).toFixed(2)+" L":"₹"+Math.round(n).toLocaleString("en-IN");
const dt=ts=>new Date(ts*1000).toLocaleString(lang==="hi"?"hi-IN":"en-IN",{dateStyle:"medium",timeStyle:"short"});
const toast=(m,err)=>{const d=document.createElement("div");d.textContent=m;d.className="toast"+(err?" err":"");(document.querySelector("dialog[open]")||$("#toasts")).append(d);setTimeout(()=>d.remove(),6000)};
let pending=null;const setMsg=(m,ok)=>{const el=$("#photoMsg");if(el){el.textContent=m;el.style.color=ok?"var(--green)":"var(--red)"}};

async function api(path,opt={}){
  const h={...(opt.headers||{})};if(token)h.Authorization="Bearer "+token;
  if(opt.body&&!(opt.body instanceof FormData)){h["Content-Type"]="application/json";opt.body=JSON.stringify(opt.body)}
  let r;try{r=await fetch("/api"+path,{...opt,headers:h})}catch{throw new Error(t("e_net"))}
  const ct=r.headers.get("content-type")||"";const d=ct.includes("json")?await r.json():await r.text();
  if(!r.ok){const c=d&&d.detail;throw new Error(typeof c==="string"?(I[lang]["e_"+c]||c):t("e_invalid")+(Array.isArray(c)?" ("+c.map(x=>(x.loc||[]).filter(k=>k!=="body").join(".")+(x.msg?": "+x.msg:"")).join("; ")+")":""))}
  return d;
}
const pq=(sep="?")=>pan?sep+"panchayat="+pan:"";
const guard=fn=>async(...a)=>{try{return await fn(...a)}catch(e){toast(e.message,true)}};

const districtAdmin=()=>me.role==="admin"&&me.panchayat_id==null;
function applyLang(){
  document.documentElement.lang=lang;$("#langBtn").textContent=lang==="en"?"हिंदी":"English";
  document.querySelectorAll("[data-i]").forEach(e=>e.textContent=t(e.dataset.i));
  document.querySelectorAll("[data-ph]").forEach(e=>e.placeholder=t(e.dataset.ph));
  $("#loginBtn").textContent=me.role==="guest"?t("login"):t("logout");$("#importBtn").hidden=!districtAdmin();
  $("#userBox").textContent=me.role==="guest"?"":t("role_"+me.role)+" · "+me.phone;
  if($("#panSel").options.length)$("#panSel").options[0].textContent=t("pan_all");
  syncBase();document.querySelectorAll("[data-theme-set]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.themeSet===document.documentElement.dataset.theme)));
}
const flagText=f=>{const v={...f.v};["released","sanctioned","spent","billed","allowed"].forEach(k=>{if(k in v)v[k]=inr(v[k])});
  return t("f_"+f.code+(f.code==="stale_photo"&&v.days==null?"_none":""),v)};

/* ---------- dashboard ---------- */
function renderKpis(){
  const s=stats,k=[[s.projects,"k_proj"],[inr(s.sanctioned),"k_sanc"],[inr(s.spent),"k_spent"],[s.avg_progress+"%","k_prog"],[s.alerts,"k_alerts"],[s.open_complaints,"k_comp"],[s.photos,"k_photos"],[inr(s.billed||0),"k_billed"],[s.delayed||0,"k_delayed"]];
  $("#kpis").innerHTML=k.map(([v,l])=>`<div><b>${esc(v)}</b><span>${t(l)}</span></div>`).join("");
}
const COL={green:"#17a673",yellow:"#e5a100",red:"#e0392d"};
let mini=null,mapMode="street",setBase=()=>{};
const syncBase=()=>document.querySelectorAll("[data-base]").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.base===mapMode)));
const IMG="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}";
const FE_VERSION="1.7";
const cv=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function renderMap(list){
  if(!map){map=L.map("map",{scrollWheelZoom:false}).setView([26.95,75.9],8);
    const prim=L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png",{maxZoom:18,attribution:"© OpenStreetMap",referrerPolicy:"strict-origin-when-cross-origin"});
    const alt=L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",{maxZoom:18,attribution:"Tiles © Esri"});
    let errs=0,stage=0;
    const onErr=()=>{if(++errs!==4)return;if(stage===0){stage=1;errs=0;map.removeLayer(prim);alt.addTo(map)}else if(stage===1){stage=2;$("#mapNote").hidden=false}};
    prim.on("tileload",()=>{errs=0});alt.on("tileload",()=>{errs=0;$("#mapNote").hidden=true});prim.on("tileerror",onErr);alt.on("tileerror",onErr);
    prim.addTo(map);
    const sat=L.tileLayer(IMG,{maxZoom:18,attribution:"Imagery © Esri, Maxar, Earthstar Geographics"});
    setBase=m=>{mapMode=m;[prim,alt,sat].forEach(l=>map.hasLayer(l)&&map.removeLayer(l));$("#map").classList.toggle("sat",m==="sat");(m==="sat"?sat:(stage===0?prim:alt)).addTo(map);syncBase()};
    markers=L.layerGroup().addTo(map)}
  markers.clearLayers();
  list.forEach(p=>L.circleMarker([p.lat,p.lon],{radius:10,color:"#fff",weight:2,fillColor:COL[p.status],fillOpacity:.95})
    .bindTooltip(`${esc(p.name)} (${t("s_"+p.status)})`).on("click",()=>openProject(p.id)).addTo(markers));
  if(list.length)map.fitBounds(L.latLngBounds(list.map(p=>[p.lat,p.lon])).pad(.2));
}
function renderCharts(){
  Chart.defaults.color=cv("--ink2");Chart.defaults.borderColor=cv("--line");Chart.defaults.font.family=getComputedStyle(document.body).fontFamily;
  const by=stats.by_status;charts.s&&charts.s.destroy();charts.k&&charts.k.destroy();
  charts.s=new Chart($("#cStatus"),{type:"doughnut",data:{labels:["green","yellow","red"].map(x=>t("s_"+x)),datasets:[{data:[by.green,by.yellow,by.red],backgroundColor:[COL.green,COL.yellow,COL.red],borderColor:cv("--card"),borderWidth:3}]},options:{cutout:"68%",plugins:{legend:{position:"right"}}}});
  charts.k=new Chart($("#cScheme"),{type:"bar",data:{labels:stats.schemes.map(s=>s.scheme),datasets:[{label:t("c_sanc"),data:stats.schemes.map(s=>s.sanctioned/1e5),backgroundColor:cv("--c1"),borderRadius:4},{label:t("k_spent"),data:stats.schemes.map(s=>s.spent/1e5),backgroundColor:cv("--acc"),borderRadius:4}]},options:{indexAxis:"y",scales:{x:{beginAtZero:true}}}});
}
function filtered(){const q=$("#search").value.trim().toLowerCase(),s=$("#fStatus").value;
  return projects.filter(p=>(!s||p.status===s)&&(!q||(p.name+" "+p.village+" "+p.scheme).toLowerCase().includes(q)))}
function renderTable(){
  const l=filtered();
  $("#rows").innerHTML=l.length?l.map(p=>`<tr tabindex="0" data-id="${p.id}"><td><b>${esc(p.name)}</b><br><span class="hint">${esc(p.village)}</span></td><td>${esc(p.scheme)}</td>
  <td class="n">${inr(p.sanctioned)}</td><td style="min-width:130px">${inr(p.spent)} / ${inr(p.released)}<div class="prog fund"><i style="width:${Math.min(100,p.spent/p.sanctioned*100)}%"></i></div></td>
  <td style="min-width:110px">${p.progress}%<div class="prog"><i style="width:${p.progress}%"></i></div></td><td><span class="pill ${p.status}">${t("s_"+p.status)}</span></td></tr>`).join(""):`<tr><td colspan="6" class="empty">—</td></tr>`;
  renderMap(l);
}
function syncLinks(){const e=$("#lnkCsv"),r=$("#lnkRep");if(e)e.href="/api/export.csv"+pq();if(r)r.href="/api/report.pdf"+pq()}
async function loadDash(){[projects,stats]=await Promise.all([api("/projects"+pq()),api("/stats"+pq())]);syncLinks();renderKpis();renderCharts();renderTable()}

/* ---------- alerts + ledger ---------- */
const loadAlerts=guard(async()=>{const a=await api("/alerts"+pq());
  $("#alertList").innerHTML=a.length?`<table><tbody>${a.map(x=>`<tr tabindex="0" data-id="${x.project_id}"><td><b>${esc(x.name)}</b><br><span class="hint">${esc(x.village)}</span></td><td>${esc(flagText(x))}</td><td><span class="pill ${x.pts>=30?"red":"yellow"}">+${x.pts}</span></td></tr>`).join("")}</tbody></table>`:`<div class="empty">${t("a_empty")}</div>`});
const loadLedger=guard(async()=>{const l=await api("/ledger?limit=60"+pq("&"));
  $("#ledgerList").innerHTML=`<table><thead><tr><th>${t("l_time")}</th><th>${t("l_kind")}</th><th>${t("l_proj")}</th><th>${t("l_hash")}</th></tr></thead><tbody>${l.map(r=>`<tr style="cursor:default"><td>${dt(r.ts)}</td><td>${esc(r.kind)}</td><td>${r.project_id??""}</td><td class="mono">${r.hash.slice(0,20)}…</td></tr>`).join("")}</tbody></table>`});
$("#verifyBtn").onclick=guard(async()=>{const v=await api("/ledger/verify");$("#verifyOut").textContent=v.ok?t("ledger_ok",{n:v.checked}):t("ledger_bad",{ids:v.broken.join(", ")})});

/* ---------- project drawer ---------- */
const CS={open:"cs_open",in_review:"cs_in_review",resolved:"cs_resolved"},CCOL={open:"yellow",in_review:"yellow",resolved:"green"};
const cref=id=>"C-"+String(id).padStart(6,"0");
const EVK={sanction:"ev_sanction",release:"ev_release",expenditure:"ev_expenditure",funds:"ev_funds",photo:"ev_photo",audit:"ev_audit",complaint:"ev_complaint",complaint_status:"ev_complaint_status",resolve:"ev_resolve",bill:"ev_bill",bill_review:"ev_bill_review",milestone_add:"ev_milestone_add",milestone_verified:"ev_milestone_verified",milestone_delete:"ev_milestone_delete",panchayat_add:"ev_panchayat_add",panchayat_update:"ev_panchayat_update"};
function timeline(p){
  const L=p.ledger||[];if(!L.length)return `<p class="hint">${t("tl_none")}</p>`;
  return `<ol class="tl">${L.slice(0,10).map(e=>`<li><b>${esc(t(EVK[e.kind]||"ev_other"))}</b><span class="hint"> · ${dt(e.ts)}</span></li>`).join("")}</ol>`;
}
function complaintsBlock(p,isAdmin){
  if(!p.complaints.length)return `<p class="hint">${t("d_nocomp")}</p>`;
  return p.complaints.map(c=>{const col=CCOL[c.status]||"yellow";
    return `<div class="flag m" style="flex-direction:column;border-color:var(--${col});background:var(--${col==="green"?"gbg":"ybg"})"><div><span class="chip">${cref(c.id)}</span> <span class="pill ${col}">${t(CS[c.status]||"cs_open")}</span></div><div>${esc(c.text)}</div><div class="hint">${dt(c.ts)}</div>${c.reply?`<div><b>${t("cs_reply")}:</b> ${esc(c.reply)}</div>`:""}${isAdmin?`<form class="cform" data-cid="${c.id}"><select name="status">${Object.keys(CS).map(k=>`<option value="${k}"${k===c.status?" selected":""}>${t(CS[k])}</option>`).join("")}</select><input name="reply" maxlength="500" placeholder="${esc(t("cs_reply_ph"))}" value="${esc(c.reply||"")}"><button class="btn alt">${t("cs_save")}</button></form>`:""}</div>`}).join("");
}
async function initChange(id){
  const box=$("#baBox");if(!box)return;
  let c;try{c=await api(`/projects/${id}/change`)}catch{return}
  if(!c.available||!$("#baBox"))return;
  const bad=c.verdict==="no_visible_change";
  box.innerHTML=`<h3>${t("ba_h")}</h3><div class="ba"><img src="${esc(c.before.file)}" alt="${t("ba_before")}"><img id="baAfter" src="${esc(c.after.file)}" alt="${t("ba_after")}" style="clip-path:inset(0 0 0 50%)"><span class="ba-l">${t("ba_before")}</span><span class="ba-r">${t("ba_after")}</span></div>
  <input type="range" id="baRange" min="0" max="100" value="50" aria-label="${t("ba_h")}" style="width:100%"><p><span class="pill ${bad?"red":"green"}">${t(bad?"ba_bad":"ba_ok")}</span> ${esc(t("ba_sum",{pct:c.changed_pct,jump:c.progress_delta}))}</p>
  <label class="hint"><input type="checkbox" id="baHeat"> ${t("ba_heat")}</label><p class="hint">${t("ba_note")}</p>`;
  $("#baRange").oninput=e=>{$("#baAfter").style.clipPath=`inset(0 0 0 ${e.target.value}%)`};
  $("#baHeat").onchange=e=>{$("#baAfter").src=e.target.checked?`/api/projects/${id}/change.png?t=${Date.now()}`:c.after.file};
}
const VK={complete:"v_complete",partial:"v_partial",not_started:"v_not_started",not_found:"v_not_found"};
function auditBlock(p){
  const A=p.audits||[],n=A.length;
  const sum=n?`<p>${esc(t("au_sum",{n,avg:p.audit_avg,rep:p.progress}))}</p>`:`<p class="hint">${t("au_none")}</p>`;
  const list=A.map(a=>`<div class="flag m" style="border-color:var(--line);background:var(--card2)"><span style="flex:1"><span class="chip">${t(VK[a.verdict])}</span> <b>${a.progress}%</b> · <span class="hint">${esc(a.phone)} · ${dt(a.ts)}</span>${a.note?`<br>${esc(a.note)}`:""}</span></div>`).join("");
  const form=me.role==="guest"?`<p class="hint">${t("au_login")}</p>`:`<form class="f" id="auditForm"><b>${t("au_form")}</b><label>${t("au_verdict")}<select name="verdict">${Object.keys(VK).map(k=>`<option value="${k}">${t(VK[k])}</option>`).join("")}</select></label><label>${t("au_prog")}<input type="number" name="progress" min="0" max="100" value="${p.progress}" required></label><label>${t("au_note")}<textarea name="note" rows="2" maxlength="500"></textarea></label><button class="btn">${t("au_btn")}</button></form>`;
  return sum+list+form;
}
function initMini(p){
  const el=$("#miniMap");if(!el)return;
  mini=L.map(el,{scrollWheelZoom:false}).setView([p.lat,p.lon],17);
  L.tileLayer(IMG,{maxZoom:19,attribution:"Imagery © Esri"}).addTo(mini);
  L.circle([p.lat,p.lon],{radius:200,color:"#ffb64d",weight:2,fillOpacity:.08}).addTo(mini);
  (p.photos||[]).filter(x=>x.lat!=null).forEach(x=>L.circleMarker([x.lat,x.lon],{radius:6,color:"#fff",weight:2,fillColor:x.geo_ok?COL.green:COL.red,fillOpacity:1}).addTo(mini));
  L.circleMarker([p.lat,p.lon],{radius:9,color:"#fff",weight:3,fillColor:"#0d1a33",fillOpacity:1}).addTo(mini);
  setTimeout(()=>mini&&mini.invalidateSize(),200);
}

/* ---------- schedule, stages, bills (project drawer) ---------- */
const SCC={on_time:"green",at_risk:"yellow",delayed:"red",overdue:"red",done:"green"};
const bar2=(v,c)=>`<div class="bar2"><i style="width:${Math.max(0,Math.min(100,v))}%;background:${c}"></i></div>`;
function planBlock(p){const s=p.plan;if(!s)return"";
  const proj=s.state==="done"?t("pl_done"):s.projected_finish?t(s.delay_days<0?"pl_early":s.delay_days>0?"pl_late":"pl_ontime",{spd:s.speed_per_week,d:s.projected_finish,n:Math.abs(s.delay_days)}):t("pl_noproj");
  return `<h3>${t("pl_h")} <span class="pill ${SCC[s.state]}">${t("sc_"+s.state)}</span></h3><p>${esc(t("pl_sum",{exp:s.expected_progress,act:s.progress}))}</p>
  <div class="pair"><span class="hint">${t("pl_plan")}</span>${bar2(s.expected_progress,"var(--ink2)")}<span class="hint">${t("pl_act")}</span>${bar2(s.progress,"var(--c1)")}</div><p class="hint">${esc(proj)}</p>`}
const MSC={verified:"green",ready:"yellow",waiting:"yellow"};
function msBlock(p,isAdmin){
  const M=p.milestones||[],r=p.release;
  const rows=M.length?`<div class="scroll"><table class="mtbl"><thead><tr><th>${t("ms_name")}</th><th class="n">${t("ms_share")}</th><th class="n">${t("ms_need")}</th><th>${t("ms_due")}</th><th>${t("ms_state")}</th>${isAdmin?"<th></th>":""}</tr></thead><tbody>${M.map(m=>`<tr style="cursor:default"><td>${esc(m.name)}</td><td class="n">${m.share_pct}%</td><td class="n">${m.target_progress}%</td><td>${esc(m.due_date||"—")}</td><td><span class="pill ${MSC[m.state]}">${t("ms_"+m.state)}</span></td>${isAdmin?`<td style="white-space:nowrap">${m.state==="ready"?`<button class="btn" data-msv="${m.id}">${t("ms_verify")}</button> `:""}${m.verified?"":`<button class="btn alt" data-msd="${m.id}">${t("ms_del")}</button>`}</td>`:""}</tr>`).join("")}</tbody></table></div>`:`<p class="hint">${t("ms_none")}</p>`;
  const rel=r?`<p>${esc(t("ms_rel",{allowed:inr(r.allowed),pct:r.allowed_pct,adv:r.advance_pct,ver:r.verified_pct,released:inr(r.released)}))}</p><p><span class="pill ${r.headroom<0?"red":"green"}">${esc(r.headroom<0?t("ms_head_bad",{n:inr(-r.headroom)}):t("ms_head_ok",{n:inr(r.headroom)}))}</span> <span class="hint">${esc(t("ms_proof",{p:r.proof_progress}))}</span></p>`:"";
  const adm=isAdmin?`${M.length?"":`<button class="btn alt" id="msTpl">${t("ms_tpl")}</button>`}<form class="f" id="msForm" style="margin-top:8px"><b>${t("ms_add_h")}</b><div class="row2"><label>${t("ms_name_l")}<input name="name" minlength="3" maxlength="80" required></label><label>${t("ms_due_l")}<input type="date" name="due_date"></label><label>${t("ms_share_l")}<input type="number" name="share_pct" min="1" max="100" step="any" required></label><label>${t("ms_need_l")}<input type="number" name="target_progress" min="1" max="100" required></label></div><button class="btn">${t("ms_add_btn")}</button></form>`:"";
  return rows+rel+`<p class="hint">${t("ms_hint")}</p>`+adm}
const BSC={matched:"green",verified:"green",flagged:"yellow",rejected:"red"};
function billBlock(p,canUp,isAdmin){
  const B=p.bills||[],s=p.bill_summary;
  const sum=s.count?t("bl_sum",{n:s.count,billed:inr(s.billed),pct:s.billed_pct_of_spent??"—",spent:inr(s.spent)}):t("bl_sum_none",{spent:inr(s.spent)});
  const list=B.length?`<div class="scroll"><table class="mtbl"><thead><tr><th>${t("bl_date")}</th><th>${t("bl_vendor")}</th><th>${t("bl_no")}</th><th class="n">${t("bl_amt")}</th><th>${t("bl_status")}</th><th></th></tr></thead><tbody>${B.map(b=>`<tr style="cursor:default${b.status==="rejected"?";opacity:.55":""}"><td>${esc(b.bill_date)}</td><td>${esc(b.vendor)}</td><td>${esc(b.bill_no)}</td><td class="n">${inr(b.amount)}</td><td><span class="pill ${BSC[b.status]}">${t("bl_"+b.status)}</span>${b.flags.length?`<br><span class="hint">${esc(b.flags.map(f=>t("bw_"+f)).join("; "))}</span>`:""}</td><td style="white-space:nowrap">${b.file?`<a href="${esc(b.file)}" target="_blank" rel="noopener">${t("bl_file")}</a> `:""}${isAdmin&&b.status!=="rejected"?`${b.status==="verified"?"":`<button class="btn alt" data-bv="${b.id}:verified">${t("bl_verify")}</button> `}<button class="btn alt" data-bv="${b.id}:rejected">${t("bl_reject")}</button>`:""}</td></tr>`).join("")}</tbody></table></div>`:"";
  const M=(p.milestones||[]).filter(m=>!m.verified);
  const form=canUp?`<form class="f" id="billForm" style="margin-top:8px"><b>${t("bl_up_h")}</b><label>${t("bl_up_file")}<input type="file" name="file" accept="application/pdf,image/jpeg,image/png" required></label><div class="row2"><label>${t("bl_vendor")}<input name="vendor" minlength="2" maxlength="120" value="${esc(p.contractor||"")}" required></label><label>${t("bl_no")}<input name="bill_no" maxlength="40" required></label><label>${t("bl_amt")} (₹)<input type="number" name="amount" min="1" step="any" required></label><label>${t("bl_date")}<input type="date" name="bill_date" value="${new Date().toISOString().slice(0,10)}" required></label></div>${M.length?`<label>${t("bl_ms")}<select name="milestone_id"><option value="">—</option>${M.map(m=>`<option value="${m.id}">${esc(m.name)}</option>`).join("")}</select></label>`:""}<label>${t("bl_note")}<input name="note" maxlength="300"></label><button class="btn">${t("bl_up_btn")}</button></form>`:"";
  return `<p>${esc(sum)}</p>${s.spent?`<div class="prog fund"><i style="width:${Math.min(100,(s.billed/s.spent)*100)}%"></i></div>`:""}${list}${form}`}
function bindFinance(d,id){
  const done=async m=>{toast(m);await loadDash();openProject(id)};
  const tp=$("#msTpl");if(tp)tp.onclick=guard(async()=>{await api(`/projects/${id}/milestones/template`,{method:"POST"});await done(t("ok_ms"))});
  const mf=$("#msForm");if(mf)mf.onsubmit=guard(async e=>{e.preventDefault();const f=new FormData(mf);
    await api(`/projects/${id}/milestones`,{method:"POST",body:{name:f.get("name"),share_pct:+f.get("share_pct"),target_progress:+f.get("target_progress"),due_date:f.get("due_date")||""}});await done(t("ok_ms"))});
  d.querySelectorAll("[data-msv]").forEach(b=>b.onclick=guard(async()=>{await api(`/milestones/${b.dataset.msv}/verify`,{method:"POST"});await done(t("ok_ms"))}));
  d.querySelectorAll("[data-msd]").forEach(b=>b.onclick=guard(async()=>{await api(`/milestones/${b.dataset.msd}`,{method:"DELETE"});await done(t("ok_ms"))}));
  d.querySelectorAll("[data-bv]").forEach(b=>b.onclick=guard(async()=>{const[bid,st]=b.dataset.bv.split(":");await api(`/bills/${bid}/review`,{method:"POST",body:{status:st,note:""}});await done(t("ok_saved"))}));
  const bf=$("#billForm");if(bf)bf.onsubmit=guard(async e=>{e.preventDefault();const btn=bf.querySelector("button.btn");btn.disabled=true;
    try{const fd=new FormData(bf);if(!fd.get("milestone_id"))fd.delete("milestone_id");const r=await api(`/projects/${id}/bills`,{method:"POST",body:fd});await done(t("bl_ok",{st:t("bl_"+r.bill.status)}))}finally{btn.disabled=false}})}
const openProject=guard(async id=>{openId=id;const p=await api("/projects/"+id);const d=$("#pd");
  const mine=me.panchayat_id==null||me.panchayat_id===p.panchayat_id;
  const canPhoto=mine&&["engineer","admin"].includes(me.role),isAdmin=mine&&me.role==="admin";
  if(mini){mini.remove();mini=null}
  const keep=[...d.querySelectorAll(".toast")];d.innerHTML=`<div class="dh"><div><h2>${esc(p.name)}</h2><p>${esc(p.village)} · ${esc(p.scheme)}${p.panchayat?" · "+esc(p.panchayat):""} · <span class="pill ${p.status}">${t("s_"+p.status)}</span></p></div><button class="x" data-close aria-label="close">✕</button></div>
  <div class="db">
   <div class="row2"><div><h3>${t("d_fund")}</h3><dl class="kv"><dt>${t("d_sanc")}</dt><dd>${inr(p.sanctioned)}</dd><dt>${t("d_rel")}</dt><dd>${inr(p.released)}</dd><dt>${t("d_spent")}</dt><dd>${inr(p.spent)}</dd></dl>
    <div class="prog fund" style="margin-top:8px"><i style="width:${Math.min(100,p.spent/p.sanctioned*100)}%"></i></div></div>
    <div><h3>${t("d_prog")}: ${p.progress}%</h3><div class="prog"><i style="width:${p.progress}%"></i></div>
    <p class="hint">${t("d_contractor")}: ${esc(p.contractor||"—")}<br>${t("d_deadline")}: ${esc(p.deadline)}</p></div></div>
   <div><h3>${t("d_sat")}</h3><div id="miniMap"></div><p class="hint">${t("d_sat_hint")}</p></div>
   <div class="share"><img src="/api/projects/${id}/qr.png" alt="QR" width="96" height="96"><div><b>${t("qr_h")}</b><p class="hint">${t("qr_hint")}</p><a class="btn" href="/api/projects/${id}/report.pdf" target="_blank" rel="noopener">${t("rep_btn")}</a> <a class="btn alt" href="/api/projects/${id}/qr.svg" target="_blank" rel="noopener">${t("qr_print")}</a></div></div>
   <div><h3>${t("d_flags")}</h3>${p.flags.length?p.flags.map(f=>`<div class="flag ${f.pts<30?"m":""}"><b>+${f.pts}</b><span>${esc(flagText(f))}</span></div>`).join(""):`<p class="hint">${t("d_noflags")}</p>`}</div>
   <div id="baBox"></div>
   <div><h3>${t("d_photos")}</h3>${p.photos.length?`<div class="photos">${p.photos.map(x=>`<div class="ph">${x.file?`<img src="${esc(x.file)}" alt="" loading="lazy">`:`<div class="no">📍</div>`}<div class="m"><span class="pill ${x.geo_ok?"green":"red"}">${x.geo_ok?t("in_site"):t("out_site")}</span><br>${Math.round(x.dist_m)} m · ${x.progress}%<br><span class="chip">${t("k_"+(x.kind||"field"))}</span> ${dt(x.taken_ts||x.ts)}</div></div>`).join("")}</div>`:`<p class="hint">${t("d_nophoto")}</p>`}</div>
   ${canPhoto?`<form class="f" id="photoForm"><b>${t("up_h")}</b><label>${t("up_file")}<input type="file" name="file" accept="image/jpeg,image/png" required></label>
     <label>${t("up_kind")}<select name="kind"><option value="field">${t("k_field")}</option><option value="drone">${t("k_drone")}</option><option value="satellite">${t("k_satellite")}</option></select></label>
     <label>${t("up_prog")}<input type="number" name="progress" min="0" max="100" value="${p.progress}" required></label>
     <div><button type="button" class="btn alt" id="geoBtn">${t("up_geo")}</button> <span class="hint" id="geoOut"></span></div><span class="hint">${t("up_hint")}</span><button class="btn">${t("up_btn")}</button><div id="photoMsg" role="status" style="font-weight:600"></div></form>`:""}
   ${isAdmin?`<form class="f" id="fundForm"><b>${t("fund_h")}</b><div class="row2"><label>${t("fund_rel")}<input type="number" name="released" min="0" step="1" value="${p.released}" required></label><label>${t("fund_sp")}<input type="number" name="spent" min="0" step="1" value="${p.spent}" required></label></div><button class="btn">${t("fund_btn")}</button></form>`:""}
   <div>${planBlock(p)}</div>
   <div><h3>${t("ms_h")}</h3>${msBlock(p,isAdmin)}</div>
   <div><h3>${t("bl_h")}</h3>${billBlock(p,canPhoto,isAdmin)}</div>
   <div><h3>${t("au_h")}</h3>${auditBlock(p)}</div>
   <div><h3>${t("tl_h")}</h3>${timeline(p)}</div>
   <div><h3>${t("d_comp")}</h3>${complaintsBlock(p,isAdmin)}</div>
   <form class="f" id="cmpForm"><b>${t("cm_h")}</b><label>${t("cm_txt")}<textarea name="text" rows="3" minlength="5" maxlength="1000" required></textarea></label><label>${t("cm_ph")}<input name="phone" inputmode="numeric" maxlength="10"></label><button class="btn">${t("cm_btn")}</button></form>
  </div>`;
  keep.forEach(k=>d.append(k));if(!d.open)d.showModal();
  initMini(p);initChange(id);history.replaceState(null,"","#project-"+id);
  if(pending){setMsg(pending.m,pending.ok);pending=null}
  let geo=null;
  const gb=$("#geoBtn");if(gb)gb.onclick=()=>navigator.geolocation?navigator.geolocation.getCurrentPosition(
    pos=>{geo=[pos.coords.latitude,pos.coords.longitude];$("#geoOut").textContent=t("geo_set")},()=>$("#geoOut").textContent=t("geo_fail")):($("#geoOut").textContent=t("geo_fail"));
  const pf=$("#photoForm");if(pf)pf.onsubmit=guard(async e=>{e.preventDefault();const b=pf.querySelector("button.btn:not(.alt)");b.disabled=true;
    try{const fd=new FormData(pf);if(geo){fd.append("lat",geo[0]);fd.append("lon",geo[1])}
      const r=await api(`/projects/${id}/photos`,{method:"POST",body:fd});const msg=t("ok_photo",{d:r.dist_m,s:r.geo_ok?t("in_site"):t("out_site")})+(r.reused?" "+t("reused_warn"):"");const good=r.geo_ok&&!r.reused;pending={m:msg,ok:good};toast(msg,!good);await loadDash();openProject(id)}catch(err){setMsg(err.message,false);throw err}finally{b.disabled=false}});
  const ff=$("#fundForm");if(ff)ff.onsubmit=guard(async e=>{e.preventDefault();const f=new FormData(ff);
    await api(`/projects/${id}/funds`,{method:"POST",body:{released:+f.get("released"),spent:+f.get("spent")}});toast(t("ok_saved"));await loadDash();openProject(id)});
  $("#cmpForm").onsubmit=guard(async e=>{e.preventDefault();const f=new FormData(e.target);
    const cr=await api(`/projects/${id}/complaints`,{method:"POST",body:{text:f.get("text"),phone:f.get("phone")||""}});toast(t("ok_cmp",{ref:cr.ref}));await loadDash();openProject(id)});
  const af=$("#auditForm");if(af)af.onsubmit=guard(async e=>{e.preventDefault();const f=new FormData(af);
    await api(`/projects/${id}/audits`,{method:"POST",body:{verdict:f.get("verdict"),progress:+f.get("progress"),note:f.get("note")||""}});toast(t("au_ok"));await loadDash();openProject(id)});
  bindFinance(d,id);
  d.querySelectorAll(".cform").forEach(f=>f.onsubmit=guard(async e=>{e.preventDefault();const fd=new FormData(f);await api(`/complaints/${f.dataset.cid}/status`,{method:"POST",body:{status:fd.get("status"),reply:fd.get("reply")||""}});toast(t("ok_saved"));await loadDash();openProject(id)}));
});


/* ---------- panchayats, trends, notifications ---------- */
async function loadPans(){try{pans=await api("/panchayats")}catch{pans=[]}
  const sel=$("#panSel");if(pan&&!pans.some(x=>String(x.id)===pan)){pan="";localStorage.removeItem("pan")}
  sel.innerHTML=`<option value="">${esc(t("pan_all"))}</option>`+pans.slice().sort((a,b)=>a.name.localeCompare(b.name)).map(x=>`<option value="${x.id}"${String(x.id)===pan?" selected":""}>${esc(x.name)}</option>`).join("")}
$("#panSel").onchange=e=>{pan=e.target.value;try{pan?localStorage.setItem("pan",pan):localStorage.removeItem("pan")}catch{}reloadAll()};
async function reloadAll(){await loadDash();if(tab==="alerts")loadAlerts();if(tab==="contractors")loadContractors();if(tab==="ledger")loadLedger();if(tab==="trends")loadTrends();if(tab==="pans")loadPanList();pollNotifs()}
const loadPanList=guard(async()=>{await loadPans();const admin=me.role==="admin";
  $("#panList").innerHTML=`<table><thead><tr><th>${t("pn_name")}</th><th class="n">${t("pn_proj")}</th><th class="n">${t("pn_sanc")}</th><th class="n">${t("pn_spent")}</th><th>${t("pn_prog")}</th><th>${t("pn_risk")}</th><th>${t("pn_mix")}</th><th class="n">${t("pn_late")}</th><th class="n">${t("pn_comp")}</th>${admin?"<th></th>":""}</tr></thead><tbody>${pans.map(x=>`<tr data-pan="${x.id}" tabindex="0" style="${String(x.id)===pan?"background:var(--card2)":""}"><td><b>${esc(x.name)}</b><br><span class="hint">${esc([x.block,x.district,x.state].filter(Boolean).join(", "))}</span></td><td class="n">${x.projects}</td><td class="n">${inr(x.sanctioned)}</td><td class="n">${inr(x.spent)}</td><td style="min-width:100px">${x.avg_progress}%${bar2(x.avg_progress,"var(--c1)")}</td><td style="min-width:110px">${x.avg_risk}/100${bar2(x.avg_risk,x.avg_risk>=50?"var(--red)":x.avg_risk>=20?"var(--yellow)":"var(--green)")}</td><td><span class="pill red">${x.red}</span> <span class="pill yellow">${x.yellow}</span> <span class="pill green">${x.green}</span></td><td class="n">${x.delayed}</td><td class="n">${x.open_complaints}</td>${admin?`<td><button class="btn alt" data-pedit="${x.id}">${t("pn_edit")}</button></td>`:""}</tr>`).join("")}</tbody></table>`;
  $("#panAdd").hidden=!districtAdmin();if(!admin)$("#panForm").hidden=true});
function panForm(x){const f=$("#panForm");f.hidden=false;f.reset();f.id.value=x?x.id:"";$("#panFormH").textContent=t(x?"pn_edit_h":"pn_add_h");
  if(x)["name","block","district","state","notify_email"].forEach(k=>f[k].value=x[k]||"");f.scrollIntoView({block:"nearest"})}
$("#panAdd").onclick=()=>panForm(null);$("#panCancel").onclick=()=>{$("#panForm").hidden=true};
$("#panForm").onsubmit=guard(async e=>{e.preventDefault();const f=e.target,b={name:f.name.value,block:f.block.value,district:f.district.value,state:f.state.value,notify_email:f.notify_email.value};
  await api(f.id.value?`/panchayats/${f.id.value}`:"/panchayats",{method:"POST",body:b});f.hidden=true;toast(t("pn_saved"));await loadPans();loadPanList()});
const mlabel=m=>{const[y,mo]=m.split("-");return new Date(+y,+mo-1,1).toLocaleString(lang==="hi"?"hi-IN":"en-IN",{month:"short",year:"2-digit"})};
const loadTrends=guard(async()=>{
  const[tr,dl]=await Promise.all([api("/analytics/trends"+pq()),api("/analytics/delays"+pq())]);
  Chart.defaults.color=cv("--ink2");Chart.defaults.borderColor=cv("--line");const labels=tr.months.map(mlabel),L=a=>a.map(v=>v/1e5);
  charts.m&&charts.m.destroy();charts.a&&charts.a.destroy();
  charts.m=new Chart($("#cMoney"),{type:"line",data:{labels,datasets:[{label:t("tr_released"),data:L(tr.released),borderColor:cv("--c1"),tension:.25},{label:t("tr_spent"),data:L(tr.spent),borderColor:cv("--acc"),tension:.25},{label:t("tr_billed"),data:L(tr.billed),borderColor:COL.green,tension:.25},{label:t("tr_progress"),data:tr.progress,borderColor:COL.red,borderDash:[5,4],yAxisID:"y2",tension:.25}]},options:{scales:{y:{beginAtZero:true},y2:{position:"right",min:0,max:100,grid:{drawOnChartArea:false}}}}});
  charts.a=new Chart($("#cAct"),{type:"bar",data:{labels,datasets:[{label:t("tr_photos"),data:tr.photos,backgroundColor:cv("--c1"),borderRadius:4},{label:t("tr_compl"),data:tr.complaints,backgroundColor:COL.red,borderRadius:4}]},options:{scales:{y:{beginAtZero:true,ticks:{precision:0}}}}});
  $("#delayKpis").innerHTML=["overdue","delayed","at_risk","on_time","done"].map(k=>`<div><b>${dl.summary[k]||0}</b><span>${t("sc_"+k)}</span></div>`).join("");
  $("#delayList").innerHTML=`<table><thead><tr><th>${t("dl_proj")}</th><th>${t("dl_deadline")}</th><th>${t("dl_plan")}</th><th class="n">${t("dl_speed")}</th><th>${t("dl_finish")}</th><th class="n">${t("dl_delay")}</th><th>${t("dl_state")}</th></tr></thead><tbody>${dl.projects.map(r=>`<tr tabindex="0" data-id="${r.project_id}"><td><b>${esc(r.name)}</b><br><span class="hint">${esc(r.village)}</span></td><td>${esc(r.deadline)}</td><td style="min-width:140px"><div class="pair"><span class="hint">${r.expected_progress}%</span>${bar2(r.expected_progress,"var(--ink2)")}<span class="hint">${r.progress}%</span>${bar2(r.progress,"var(--c1)")}</div></td><td class="n">${r.speed_per_week==null?"—":t("dl_pts",{n:r.speed_per_week})}</td><td>${esc(r.projected_finish||"—")}</td><td class="n">${r.state==="overdue"?t("dl_d",{n:"+"+(-r.days_left)}):r.delay_days==null?"—":t("dl_d",{n:(r.delay_days>0?"+":"")+r.delay_days})}</td><td><span class="pill ${SCC[r.state]}">${t("sc_"+r.state)}</span></td></tr>`).join("")}</tbody></table>`});
let nfLatest=0,nfItems=[],nfCfg=null;const seen=()=>+(localStorage.getItem("nseen")||0);
const isOfficial=()=>["engineer","admin"].includes(me.role);
const nfText=n=>{const d={...n.data};if(d.new)d.new=d.new.map(c=>t("fs_"+c)).join(", ");
  if(n.kind==="risk_up")d.status=t("s_"+d.status);if(n.kind==="complaint_update")d.status=t(CS[d.status]||"cs_open");
  ["amount","allowed"].forEach(k=>{if(d[k]!=null)d[k]=inr(d[k])});if(d.why)d.why=n.data.why;return t("n_"+n.kind,d)};
async function pollNotifs(){const bell=$("#bell");bell.hidden=!isOfficial();if(!isOfficial())return;
  try{const r=await api("/notifications?limit=60"+pq("&"));nfLatest=r.latest_id;nfItems=r.items;const n=r.items.filter(i=>i.id>seen()).length;$("#bellN").hidden=!n;$("#bellN").textContent=n>99?"99+":n;if($("#nd").open)renderNotifs()}catch{}}
async function renderNotifs(){const tools=$("#nfTools");
  if(me.role==="admin"){if(!nfCfg)try{nfCfg=await api("/notifications/config")}catch{}
    const on=nfCfg?Object.entries(nfCfg.channels).filter(([k,v])=>v&&k!=="inapp").map(([k])=>k):[];
    tools.innerHTML=`<button class="btn alt" id="nfScan">${t("nf_scan")}</button><button class="btn alt" id="nfTest">${t("nf_test")}</button><span class="hint">${esc(t("nf_ch",{list:on.length?on.join(", "):t("nf_ch_none")}))}</span>`;
    $("#nfScan").onclick=guard(async()=>{const r=await api("/notifications/scan",{method:"POST"});toast(t("nf_scanned",{n:r.emitted}));pollNotifs()});
    $("#nfTest").onclick=guard(async()=>{await api("/notifications/test",{method:"POST"});toast(t("nf_sent"));pollNotifs()})}else tools.innerHTML="";
  const prev=+($("#nd").dataset.prev||0);
  $("#nfList").innerHTML=nfItems.length?nfItems.map(n=>`<div class="nf ${n.severity}${n.id>prev?" new":""}"><div style="flex:1"><span class="chip">${t("sev_"+n.severity)}</span> ${n.project_id?`<a href="#project-${n.project_id}" data-open-project="${n.project_id}">${esc(nfText(n))}</a>`:esc(nfText(n))}<div class="hint">${dt(n.ts)}${Object.entries(n.delivery||{}).map(([k,v])=>` · ${esc(k)}: ${v==="ok"?"✓":"✗"}`).join("")}</div></div></div>`).join(""):`<p class="hint">${t("nf_none")}</p>`}
$("#bell").onclick=async()=>{$("#nd").dataset.prev=seen();try{localStorage.setItem("nseen",nfLatest)}catch{}$("#bellN").hidden=true;await renderNotifs();$("#nd").showModal()};
$("#nd").addEventListener("click",e=>{if(e.target.id==="nd")e.target.close()});
setInterval(()=>{if(isOfficial()&&!document.hidden)pollNotifs()},60000);

/* ---------- wiring ---------- */
document.addEventListener("click",e=>{
  const bs=e.target.closest("[data-base]");if(bs&&map)setBase(bs.dataset.base);
  const op=e.target.closest("[data-open-project]");if(op)openProject(+op.dataset.openProject);
  const th=e.target.closest("[data-theme-set]");if(th){document.documentElement.dataset.theme=th.dataset.themeSet;try{localStorage.setItem("theme",th.dataset.themeSet)}catch{}applyLang();if(stats)renderCharts()}
  if(e.target.closest("[data-close]"))e.target.closest("dialog").close();
  const tr=e.target.closest("tr[data-id]");if(tr)openProject(+tr.dataset.id);
  const tb=e.target.closest("[data-tab]");if(tb)showTab(tb.dataset.tab);
  const pr=e.target.closest("tr[data-pan]"),pe=e.target.closest("[data-pedit]");if(pe)panForm(pans.find(x=>x.id===+pe.dataset.pedit));else if(pr){pan=pr.dataset.pan;try{localStorage.setItem("pan",pan)}catch{}$("#panSel").value=pan;reloadAll().then(loadPanList)}
  const dm=e.target.closest("[data-demo]");if(dm){$("#loginForm [name=phone]").value=dm.dataset.demo;$("#otpBtn").click()}
});
document.addEventListener("keydown",e=>{if(e.key==="Enter"&&e.target.matches("tr[data-id]"))openProject(+e.target.dataset.id)});
$("#pd").addEventListener("close",()=>history.replaceState(null,"",location.pathname+location.search));
["pd","ld","imd","nd"].forEach(id=>$("#"+id).addEventListener("click",e=>{if(e.target.id===id)e.target.close()}));
const loadContractors=guard(async()=>{const l=await api("/contractors"+pq());
  $("#contractorList").innerHTML=`<table><thead><tr><th>${t("ct_name")}</th><th class="n">${t("ct_projects")}</th><th class="n">${t("c_sanc")}</th><th>${t("ct_risk")}</th><th>${t("ct_mix")}</th><th>${t("ct_flags")}</th></tr></thead><tbody>${l.map(g=>`<tr style="cursor:default"><td><b>${esc(g.name)}</b></td><td class="n">${g.projects}</td><td class="n">${inr(g.sanctioned)}</td><td style="min-width:130px">${g.avg_risk}/100<div class="prog"><i style="width:${g.avg_risk}%;background:${g.avg_risk>=50?"var(--red)":g.avg_risk>=20?"var(--yellow)":"var(--green)"}"></i></div></td><td><span class="pill red">${g.red}</span> <span class="pill yellow">${g.yellow}</span> <span class="pill green">${g.green}</span></td><td>${g.top_flags.map(f=>`<span class="chip">${esc(t("fs_"+f))}</span>`).join(" ")||"—"}</td></tr>`).join("")}</tbody></table>`});
$("#trackForm").onsubmit=guard(async e=>{e.preventDefault();const out=$("#trackOut"),ref=$("#trackRef").value.trim();if(!ref)return;
  try{const c=await api("/complaints/track/"+encodeURIComponent(ref));const col=CCOL[c.status]||"yellow";
    out.innerHTML=`<div class="panel" style="background:var(--card2)"><div><span class="chip">${esc(c.ref)}</span> <span class="pill ${col}">${t(CS[c.status]||"cs_open")}</span></div><p><b>${esc(c.project)}</b> · ${esc(c.village)}</p><p>${esc(c.text)}</p><p class="hint">${dt(c.ts)}${c.updated_ts?" · "+t("tr_upd")+" "+dt(c.updated_ts):""}</p>${c.reply?`<p><b>${t("cs_reply")}:</b> ${esc(c.reply)}</p>`:`<p class="hint">${t("tr_noreply")}</p>`}<button type="button" class="btn alt" data-open-project="${c.project_id}">${t("tr_open")}</button></div>`}
  catch{out.innerHTML=`<p style="color:var(--red);font-weight:600">${esc(t("tr_none"))}</p>`}});
function showTab(x){tab=x;["dash","alerts","contractors","trends","pans","track","ledger"].forEach(n=>$("#v-"+n).hidden=n!==x);
  document.querySelectorAll("#tabs button").forEach(b=>b.setAttribute("aria-selected",b.dataset.tab===x));
  if(x==="dash")setTimeout(()=>map&&map.invalidateSize(),50);if(x==="alerts")loadAlerts();if(x==="contractors")loadContractors();if(x==="ledger")loadLedger();if(x==="trends")loadTrends();if(x==="pans")loadPanList()}
$("#importBtn").onclick=()=>{$("#impForm").reset();$("#impOut").innerHTML="";$("#imd").showModal()};
$("#impForm").onsubmit=guard(async e=>{e.preventDefault();const b=$("#impForm button.btn");b.disabled=true;
  try{const r=await api("/projects/import",{method:"POST",body:new FormData(e.target)});
    if(r.ok){const m=t("imp_ok",{n:r.imported,s:r.skipped});$("#impOut").innerHTML=`<p style="color:var(--green);font-weight:600">${esc(m)}</p>`;toast(m);await loadDash()}
    else $("#impOut").innerHTML=`<p style="color:var(--red);font-weight:600">${esc(t("imp_fail"))}</p><ul style="max-height:220px;overflow:auto">${r.errors.map(x=>`<li>${esc(t("imp_row",{r:x.row}))}: ${esc(t("ie_"+x.code,{f:x.field}))}</li>`).join("")}</ul>${r.total_errors>r.errors.length?`<p class="hint">+ ${r.total_errors-r.errors.length} more</p>`:""}`}
  finally{b.disabled=false}});
$("#search").oninput=renderTable;$("#fStatus").onchange=renderTable;
$("#langBtn").onclick=()=>{lang=lang==="en"?"hi":"en";localStorage.setItem("lang",lang);rerender()};
$("#loginBtn").onclick=()=>{if(me.role==="guest"){$("#otpRow").hidden=$("#verBtn").hidden=true;$("#ld").showModal()}else{token="";localStorage.removeItem("token");me={role:"guest"};rerender()}};
$("#otpBtn").onclick=guard(async()=>{const r=await api("/auth/otp",{method:"POST",body:{phone:$("#loginForm [name=phone]").value}});
  toast(t("otp_sent",{otp:r.demo_otp??"—"}));$("#otpRow").hidden=$("#verBtn").hidden=false;if(r.demo_otp)$("#loginForm [name=otp]").value=r.demo_otp});
$("#loginForm").onsubmit=guard(async e=>{e.preventDefault();const f=new FormData(e.target);
  const r=await api("/auth/verify",{method:"POST",body:{phone:f.get("phone"),otp:f.get("otp")}});
  token=r.token;localStorage.setItem("token",token);me=await api("/me");$("#ld").close();toast(t("ok_login",{role:t("role_"+r.role)}));rerender()});
async function rerender(){applyLang();if(stats){renderKpis();renderCharts();renderTable()}if(tab==="alerts")loadAlerts();if(tab==="contractors")loadContractors();if(tab==="ledger")loadLedger();if(tab==="trends")loadTrends();if(tab==="pans")loadPanList();pollNotifs();
  const pd=$("#pd");if(pd.open&&openId)openProject(openId)}
(async()=>{try{me=await api("/me")}catch{}if(me.role==="guest"&&token){token="";localStorage.removeItem("token")}
  applyLang();showTab("dash");
  try{const v=await fetch("/api/version").then(r=>r.ok?r.json():null);if(!v||v.version!==FE_VERSION){const b=$("#verBanner");b.textContent=t("ver_warn");b.hidden=false}}catch{}
  await loadPans();pollNotifs();
  try{await loadDash()}catch(e){toast(e.message,true)}
  const dl=location.hash.match(/^#project-(\d+)$/);if(dl)openProject(+dl[1]);})();
