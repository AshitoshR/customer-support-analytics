# Customer Support Operations Analysis

## Project Overview

Analyzed 100,000 synthetic SaaS customer support tickets using SQL, Python, and Excel to measure ticket volume, resolution performance, backlog growth, SLA adherence, repeat-contact behavior, and the main drivers of poor customer satisfaction.

The project combines an automated Python analysis pipeline, MySQL queries and a written root-cause summary with recommendations.

## Business Questions

1. Which support categories take longest to resolve?
2. Is the support backlog growing, and by how much?
3. Where are SLA breaches concentrated?
4. Which customers raise repeated tickets?
5. What should support leadership fix first?

## Executive Summary 

The support operation is carrying a structural backlog rather than a temporary
spike. The team opened roughly 470 tickets per week but resolved only about 290,
creating a net backlog increase of about 189 tickets per week. By the end of the
dataset, 39,887 tickets remained open, in progress, or on hold.

SLA performance is consistently weak across every issue type. The weighted SLA
breach rate is 59.75%, average resolution time is 45.0 hours, average CSAT is
2.24 out of 5, and 5.05% of tickets are reopened. The uniformity of the breach 
rate suggests a capacity and SLA-design problem rather than one underperforming
category.

## Dataset

* Source: Kaggle IT Support Tickets 
* 100,000 synthetic SaaS helpdesk tickets 
* Coverage: January 2022 to January 2026
* Five customer segments
* Five support channels
* Seven product areas
* Eight issue types
* Four priority levels
* Three SLA plans
* Five regions
* No real customer information

Dataset link:
https://www.kaggle.com/datasets/ahsanneural/synthetic-it-support-tickets

## Tools

* Python and pandas for cleaning, feature engineering, and analysis
* Matplotlib for charts
* MySQL for analytical SQL queries
* Excel for summary reporting

## Dataset Snapshot 

|Metric|Value|
|-|-:|
|Total tickets|100,000|
|Resolved tickets|50,131|
|Closed without action|9,982|
|Open, in progress, or on hold|39,887|
|Reopened tickets|5,045|
|Tickets with attachment|24,952|
|Average CSAT|2.24 / 5|
|SLA breach rate|59.75%|

## Key Findings

### 1\. The backlog grows because inflow exceeds resolution capacity

Weekly ticket creation averages about 470 tickets, while weekly resolution
averages about 290. The cumulative net backlog rises steadily to 39,887 open
tickets by the end of the dataset. The trend is almost linear, with no sustained
recovery period, which points to a persistent capacity gap rather than a
seasonal spike.

### 2\. SLA breaches are systemic, not category-specific

Every issue type has an SLA breach rate between 59.4% and 60.3%. Urgent tickets
breach slightly more often, at roughly 58% to 64%, despite having the shortest
resolution times. This happens because urgent SLA targets are much tighter:
2 to 8 hours depending on the plan. The organization is consistently missing
commitments across the entire support queue.

### 3\. Resolution time is long and customer satisfaction is low

Average resolution time is 45.0 hours, with a median of about 30 hours and a 
90th percentile above 100 hours. Average CSAT is 2.24 out of 5. Access,
security, performance, and billing issues have the lowest satisfaction scores,
around 1.97, while how-to requests and feature requests score higher, around
2.60.

### 4\. Login, account access, and API integration are the highest-friction areas

The worst SLA hotspot is account access in the login/authentication area, with
a 62.3% breach rate across 1,826 tickets. Security concerns in API integration
follow at 62.2%, and feature requests in login/authentication at 62.0%. These
combinations combine high volume, long resolution time, and low CSAT.

### 5\. Repeat contact is high in the synthetic cohort

The dataset contains about 10,000 customer IDs for 100,000 tickets, so almost
every customer appears more than once. The more useful cohort measure is the
44.7% of customers who raise another ticket within 90 days of their first
ticket. This should be treated as a synthetic-data pattern rather than a real
customer behavior benchmark.

## Root-Cause Summary

The primary root cause is insufficient resolution capacity relative to ticket
inflow. The team creates about 180 more tickets per week than it resolves.

Secondary causes are concentrated in identity and integration issues:
login/authentication and API integration tickets combine high volume, long
resolution time, and low CSAT. Urgent tickets also breach disproportionately
because the SLA targets are aggressive relative to the observed 25 to 29 hour
average resolution time.

## Recommendations

1. **Close the capacity gap.** Increase weekly resolution capacity by at least
180 tickets, or reduce inflow through self-service and automation. Without
this, the backlog will continue to grow regardless of triage changes.
2. **Create a dedicated urgent queue.** Assign urgent tickets to a small,
senior group with automatic escalation at 50% of the SLA target. Track
first-response and resolution separately.
3. **Fix login and API integration friction.** Build runbooks for account
access, authentication, and API integration issues. Add monitoring and
alerting for recurring failure modes so tickets are resolved before they
become customer-reported incidents.
4. **Deflect high-volume how-to requests.** Publish step-by-step guides and
in-product help for the most common how-to and feature-request topics.
These categories have relatively high CSAT, making them good candidates for
self-service.
5. **Track 90-day repeat contact as a support KPI.** Report repeat contact
alongside SLA and CSAT to detect unresolved root causes rather than only 
measuring speed.

## Project Structure

```text 
customer-support-analytics/
├── data/
│   ├── raw/
│   │   └── synthetic_it_support_tickets.csv
│   └── processed/
│       └── support_tickets_model.csv
├── python/
│   ├── analyze.py
│   └── export_model.py
├── sql/
│   ├── load_data.sql
│   ├── analysis_queries.sql
│   └── query_results.md
├── outputs/
│   ├── charts/
│   ├── tables/
│   └── support_ops_dashboard.xlsx
├── README.md
├── requirements.txt
└── .gitignore
```

## Analysis Pipeline

### Step 1: Run the Python analysis

```bash
python python/analyze.py
```

This produces:

* Four charts in `outputs/charts/`
* Nine CSV tables in `outputs/tables/`
* An Excel dashboard at `outputs/support_ops_dashboard.xlsx` 

### Step 2: Create the MySQL-ready dataset

```bash
python python/export_model.py 
```

This creates:

```text
data/processed/support_tickets_model.csv 
```

The export script removes unnamed columns and adds the derived fields
`resolved_at` and `sla_breached`.

### Step 3: Load the data into MySQL

Run `sql/load_data.sql` after updating the file path inside the script.

```sql
SOURCE sql/load_data.sql;

### Step 4: Run the analysis queries

```sql
SOURCE sql/analysis_queries.sql;
```

The queries cover:

* Ticket volume and resolution time by issue type
* Weekly backlog trend
* SLA adherence by issue type and priority
* Repeat-customer analysis
* Root-cause hotspots by issue type and product area

## SQL Analysis and Results

The project includes five MySQL analyses covering ticket volume, backlog trends, SLA adherence, repeat customers, and root-cause analysis.

- [SQL Analysis Queries](sql/analysis_queries.sql)
- [SQL Query Results and Business Insights](sql/query_results.md)

## Charts

![Ticket volumn by category](outputs/charts/ticket_volume_by_category.png)

![Average resolution time](outputs/charts/avg_resolution_by_category.png)

![Backlog trend](outputs/charts/backlog_trend.png)

![SLA breach heatmap](outputs/charts/sla_breach_heatmap.png)

## Analysis Definitions

* **Resolved:** status is `resolved`.
* **Closed:** status is `resolved` or `closed_no_action`.
* **Backlog:** status is `open`, `in_progress`, or `on_hold`.
* **Resolution time:** `resolution_time_hours` for closed tickets.
* **Resolved timestamp:** `created_at + resolution_time_hours`.
* **SLA breach:** resolution time exceeds the target for the ticket's priority
and SLA plan; unresolved tickets breach once their open age exceeds the target.
* **Repeat customer:** a customer with two or more tickets.
* **90-day repeat cohort:** a customer who raises another ticket within 90 days
of their first ticket.

## SLA Assumptions

The dataset does not publish official SLA targets. This project uses the
following documented policy matrix:

|Priority|Standard|Gold|Platinum|
|-|-:|-:|-:|
|Urgent|8h|4h|2h|
|High|24h|12h|8h|
|Medium|48h|24h|12h|
|Low|72h|48h|24h|

## Limitations

* The dataset is synthetic and should not be presented as a real company's
operational data.
* Customer IDs are reused heavily, producing a 99.9% repeat-customer rate that
is an artifact of the dataset.
* SLA targets are not included in the dataset. This project uses a documented
policy matrix based on priority and plan tier.
* The final week is partial and should be excluded from trend comparisons.

## How to Reproduce

```bash
git clone https://github.com/YOUR_USERNAME/customer-support-analytics.git
cd customer-support-analytics
pip install -r requirements.txt
```

Download the dataset from Kaggle and place it at:

```text
data/raw/synthetic_it_support_tickets.csv
```

Then run:

```bash
python python/analyze.py
python python/export_model.py
```

## Author

Ashitosh Rokade

