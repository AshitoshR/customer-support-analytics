use saas_analysis;

-- 1.Ticket volumn, resolution time, and SLA breach by issue type
select
issue_type,
count(*) as tickets,
round( avg( resolution_time_hours ), 2 ) as avg_resolution_hours,
round( avg( case when status in ( 'open', 'in_progress', 'on_hold' ) then 1.0 else 0 end ) * 100, 2 ) as open_pct,
round( avg( case when sla_breached = 1 then 1.0 else 0 end ) * 100, 2 ) as sla_breach_pct,
round( avg( csat_score ), 2 ) as avg_csat
from support_tickets
group by issue_type
order by tickets desc;


-- 2.Weekly backlog trend
with opened as (
select
date_format( created_at, '%x-%v' ) as week,
count(*) as opened
from support_tickets
group by 1
),
resolved as (
select
date_format( resolved_at, '%x-%v' ) as week,
count(*) as resolved
from support_tickets
where resolved_at is not null
group by 1
)
select
o.week,
o.opened,
coalesce( r.resolved, 0 ) as resolved,
o.opened - coalesce( r.resolved, 0 ) as net_change,
sum( o.opened - coalesce( r.resolved, 0 ) ) 
over ( order by o.week ) as cumulative_backlog
from opened o
left join resolved r using (week)
order by o.week;

-- 3.SLA adherence by issue type and priority
select
issue_type,
priority,
count(*) as tickets,
round( avg( case when sla_breached = 1 then 1.0 else 0 end ) * 100, 2 ) as sla_breach_pct,
round( avg( resolution_time_hours ), 2 ) as avg_resolution_hours
from support_tickets
group by issue_type, priority
order by sla_breach_pct desc, tickets desc;

-- 4.Repeat customers
select
customer_id,
count(*) as tickets,
sum( case when status in ( 'open', 'in_progress', 'on_hold' ) then 1 else 0 end ) as open_tickets,
sum( sla_breached ) as sla_breaches,
sum( reopened ) as reopened_tickets,
round( avg( csat_score ), 2 ) as avg_csat,
min( created_at ) as first_ticket,
max( created_at ) as last_ticket
from support_tickets
group by customer_id
having count(*) >= 2
order by tickets desc, sla_breaches desc;

-- 5.Root-cause hotspots
select
issue_type,
product_area,
count(*) as tickets,
round( avg( resolution_time_hours ), 2 ) as avg_resolution_hours,
round( avg( case when sla_breached = 1 then 1.0 else 0 end ) * 100, 2 ) as sla_breach_pct,
round( avg( case when reopened = 1 then 1.0 else 0 end ) * 100, 2 ) as reopen_pct,
round( avg( csat_score ), 2 ) as avg_csat
from support_tickets
group by issue_type, product_area
order by sla_breach_pct desc, tickets desc;