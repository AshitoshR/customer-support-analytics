# &#x20;MySQL Query Results – Customer Support Operations Analysis

## Overview

This document presents the results of five analytical SQL queries executed on the 100,000-ticket customer support dataset using MySQL.

The analysis focuses on ticket distribution, resolution performance, backlog trends, SLA adherence, repeat customer behavior, and operational root causes.

\---

## 1\. Ticket Volume and Resolution Performance by Issue Type

**Objective:** Analyze ticket volume, average resolution time, open ticket percentage, SLA breach rate, and customer satisfaction across different issue types.

### Query Results

|Issue Type|Tickets|Avg. Resolution (hrs)|Open (%)|SLA Breach (%)|Avg. CSAT|
|-|-:|-:|-:|-:|-:|
|How-to|12,739|45.42|39.47|59.38|2.61|
|Account Access|12,609|44.98|40.04|60.17|1.97|
|Performance|12,513|44.71|39.87|59.70|1.97|
|Feature Request|12,487|45.72|40.10|60.27|2.60|
|Other|12,463|44.56|39.92|59.55|2.42|
|Security Concern|12,458|45.26|40.13|60.07|1.97|
|Billing Problem|12,382|45.13|39.73|59.42|1.98|
|Bug|12,349|44.31|39.85|59.41|2.41|

### Key Insights

* How-to requests have the highest ticket volume, accounting for 12,739 tickets.
* Feature requests have the longest average resolution time at 45.72 hours.
* Account access, performance, and security concerns have the lowest customer satisfaction scores of approximately 1.97.
* SLA breach rates remain consistently high across all issue types, ranging from 59.38% to 60.27%.

**Business Interpretation:** SLA performance is a systemic issue rather than a problem limited to a particular support category. Improving resolution capacity and addressing low-satisfaction issue types should be prioritized.

\---

## 2\. Weekly Backlog Analysis

**Objective:** Examine weekly ticket inflow, resolution capacity, net backlog change, and cumulative backlog growth.

### Query Results

|Week|Opened|Resolved|Net Change|Cumulative Backlog|
|-|-:|-:|-:|-:|
|2021-52|140|28|112|112|
|2022-01|480|272|208|320|
|2022-02|465|291|174|494|
|2022-03|487|295|192|686|
|2022-04|476|290|186|872|
|2022-05|457|278|179|1,051|
|2022-06|435|280|155|1,206|
|2022-07|459|272|187|1,393|
|2022-08|479|285|194|1,587|
|2022-09|472|284|188|1,775|

*Note: The table displays the initial weeks of the analysis.*

### Key Insights

* Weekly ticket creation is consistently higher than weekly resolution.
* The team receives approximately 470 tickets per week but resolves only around 290.
* The difference creates a persistent weekly backlog increase.
* The cumulative backlog continues to grow without a sustained recovery period.

**Business Interpretation:** The support operation has a structural capacity gap. Increasing resolution capacity or reducing incoming ticket volume through automation and self-service is necessary to control backlog growth.

\---

## 3\. SLA Breach Analysis by Issue Type and Priority

**Objective:** Identify SLA performance across issue types and priority levels to determine where service-level commitments are being missed.

### Query Results

|Issue Type|Priority|Tickets|SLA Breach (%)|Avg. Resolution (hrs)|
|-|-|-:|-:|-:|
|Feature Request|Urgent|609|64.20|26.74|
|How-to|Urgent|655|63.21|29.14|
|Security Concern|Urgent|626|62.94|27.82|
|Account Access|Urgent|736|62.77|25.81|
|Performance|Urgent|629|62.48|28.39|
|Feature Request|High|2,509|61.90|33.98|
|Billing Problem|Medium|4,408|61.68|42.71|
|How-to|High|2,540|61.61|32.78|
|Account Access|Medium|4,458|61.60|44.31|
|Other|High|2,472|61.57|31.35|
|Account Access|High|2,488|61.45|30.50|
|Performance|Medium|4,443|61.38|42.43|
|Feature Request|Medium|4,394|61.31|43.68|
|Bug|Urgent|599|61.27|24.94|
|Security Concern|High|2,451|61.16|30.39|

*Note: The table displays the 15 highest SLA breach combinations.*

### Key Insights

* Urgent tickets show particularly high SLA breach percentages, despite having shorter average resolution times.
* Feature requests under urgent priority have the highest breach rate at 64.20%.
* Account access under medium priority has a high ticket volume of 4,458 and an SLA breach rate of 61.60%.
* The results indicate that SLA targets may be too aggressive relative to actual resolution performance.

**Business Interpretation:** Support leadership should improve urgent-ticket prioritization.

\---

## 4\. Repeat Customer Analysis

**Objective:** Identify customers generating the highest number of support tickets and examine their unresolved tickets, SLA breaches, reopened tickets, and satisfaction levels.

### Query Results

|Customer ID|Tickets|Open Tickets|SLA Breaches|Reopened Tickets|Avg. CSAT|
|-|-:|-:|-:|-:|-:|
|CUST\_07153|26|8|16|2|2.69|
|CUST\_05691|23|13|14|0|2.30|
|CUST\_08898|23|11|14|0|1.74|
|CUST\_06035|22|7|14|1|2.64|
|CUST\_04334|22|11|13|1|2.14|
|CUST\_06800|22|8|13|1|2.23|
|CUST\_05381|22|8|11|2|2.50|
|CUST\_07046|21|11|16|1|2.05|
|CUST\_06156|21|12|15|1|2.33|
|CUST\_01986|21|9|14|0|2.38|

*Note: The table displays the 10 customers with the highest ticket counts.*

### Key Insights

* The highest-volume customer generated 26 support tickets.
* Several customers have a considerable number of unresolved tickets.
* Some high-volume customers also experience frequent SLA breaches.
* Customer satisfaction varies, with some repeat customers reporting particularly low satisfaction.

**Business Interpretation:** Customers generating repeated tickets should be monitored to identify unresolved issues and recurring support problems. A customer-level monitoring system can help prioritize accounts requiring additional attention.

\---

## 5\. Root-Cause Analysis by Issue Type and Product Area

**Objective:** Identify combinations of support issue types and product areas associated with high SLA breaches, longer resolution times, frequent reopenings, and low customer satisfaction.

### Query Results

|Issue Type|Product Area|Tickets|Avg. Resolution (hrs)|SLA Breach (%)|Reopen (%)|Avg. CSAT|
|-|-|-:|-:|-:|-:|-:|
|Account Access|Login/Auth|1,826|46.14|62.32|6.02|1.91|
|Security Concern|API Integration|1,750|44.78|62.23|5.26|1.94|
|Feature Request|Login/Auth|1,824|46.13|62.01|4.55|2.59|
|Bug|API Integration|1,773|47.54|61.70|4.91|2.38|
|How-to|Login/Auth|1,805|43.63|61.61|4.99|2.67|
|Performance|API Integration|1,834|46.03|61.50|5.18|2.02|
|Feature Request|API Integration|1,747|45.51|61.48|5.84|2.63|
|Account Access|Mobile App|1,824|45.70|61.46|5.70|2.06|
|Account Access|Analytics Dashboard|1,798|46.43|61.35|5.56|1.93|
|Other|Analytics Dashboard|1,809|44.17|61.19|5.75|2.41|
|Security Concern|Billing|1,768|46.71|61.14|4.47|1.95|
|Other|Notifications|1,738|41.70|60.76|5.24|2.41|
|Security Concern|Login/Auth|1,833|46.17|60.67|5.46|1.93|
|Billing Problem|Notifications|1,663|47.43|60.67|5.59|1.99|
|Performance|Data Export|1,808|43.28|60.56|5.14|2.01|

*Note: The table displays the 15 highest SLA breach combinations.*

### Key Insights

* Account access issues in the Login/Auth product area have the highest SLA breach rate at 62.32%.
* Security concerns in API Integration have a 62.23% breach rate and an average CSAT of 1.94.
* Bug-related issues in API Integration have the longest average resolution time among the displayed combinations at 47.54 hours.
* Account access in Login/Auth also has the highest reopening rate among the displayed combinations at 6.02%.
* Login/Auth and API Integration appear repeatedly among the high-risk combinations.

**Business Interpretation:** Login/authentication and API integration are important areas for operational improvement. Dedicated troubleshooting procedures, better monitoring, and improved technical documentation could help reduce recurring issues and improve customer satisfaction.

\---

## Overall SQL Analysis Conclusion

The SQL analysis highlights several operational challenges within the customer support system:

1. **Growing Backlog:** Ticket inflow consistently exceeds resolution capacity, resulting in an increasing backlog.
2. **Systemic SLA Breaches:** SLA breach rates remain high across issue types and priority levels.
3. **Low Customer Satisfaction:** Account access, performance, security, and billing issues have particularly low CSAT scores.
4. **Repeat Customer Issues:** Several customers generate frequent support tickets and experience unresolved issues.
5. **Technical Root Causes:** Login/authentication and API integration are recurring high-risk product areas.

### Recommended Business Actions

* Increase ticket resolution capacity to reduce the growing backlog.
* Create senior team for urgent-ticket handling and escalation after 50% SLA time breach. 
* Improve login/authentication and API integration troubleshooting.
* Introduce self-service resources for common support requests.
* Monitor repeat customer behavior and recurring unresolved issues.

**Final Conclusion:** The analysis indicates that the primary operational challenge is the gap between incoming ticket volume and resolution capacity, accompanied by recurring technical issues and consistently weak SLA performance. Addressing these areas can improve support efficiency, reduce backlog, and enhance customer satisfaction.

\---

*Dataset: Synthetic IT Support Tickets – Kaggle*

*Tools Used: MySQL, Python, Pandas, Excel, and Matplotlib*

