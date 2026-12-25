-- Run once in MySQL Workbench or the mysql CLI.
create database if not exists saas_analysis;
use saas_analysis;

drop table if exists support_tickets;
create table support_tickets (
    customer_id varchar(50),
    issue_type varchar(100),
    product_area varchar(100),
    priority varchar(30),
    status varchar(30),
    created_at datetime,
    resolved_at datetime,
    resolution_time_hours decimal(10,2),
    sla_breached tinyint,
    reopened tinyint,
    csat_score decimal(4,2)
);


show global variables like "local_infile";
set global local_infile = 1;

load data local infile "C:/Preplixity/customer-support-analytics/data/processed/support_tickets_model.csv"
into table support_tickets
fields terminated by ','
optionally enclosed by '"'
lines terminated by '\r\n'
ignore 1 lines
( @dummy, created_at, @dummy, @dummy, customer_id, @dummy, @dummy, product_area, issue_type, priority, status, @dummy, @dummy, @dummy, @dummy, 
@resolution_time_hours, reopened, @dummy, csat_score, @dummy, @dummy, @dummy, @dummy, @dummy, @dummy, @resolved_at, @dummy, @dummy, @sla_breached, @dummy )
SET 
	resolution_time_hours = NULLIF( @resolution_time_hours, '' ),
    resolved_at = str_to_date( left( nullif(trim(@resolved_at), ''), 26), '%Y-%m-%d %H:%i:%s.%f' ),
	sla_breached = CASE
			WHEN LOWER( @sla_breached ) = 'true' THEN 1
			WHEN LOWER( @sla_breached ) = 'false' THEN 0
			ELSE NULL
	END;
    
select count(*) from support_tickets;
select * from support_tickets limit 10;