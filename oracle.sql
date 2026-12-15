-- Run once in a fresh Oracle schema with SQL Developer F5 or SQL*Plus.
set serveroutput on
whenever sqlerror exit failure rollback
create table budgets (
 month_key varchar2(7) primary key,
 limit_inr number(12) not null check(limit_inr>0)
);
create table expenses (
 expense_id number primary key, paid_on date not null,
 month_key varchar2(7) not null references budgets(month_key),
 item varchar2(120) not null, category varchar2(40) not null,
 amount number(12) not null,
 constraint month_matches check (paid_on >= date '1900-01-01')
);
@@load.sql
create or replace view monthly_summary as
 select b.month_key, b.limit_inr, nvl(sum(e.amount),0) net_inr,
 b.limit_inr-nvl(sum(e.amount),0) balance_inr
 from budgets b left join expenses e on e.month_key=b.month_key
 group by b.month_key,b.limit_inr;
create or replace view category_summary as
 select month_key,category,sum(amount) net_inr from expenses group by month_key,category;
create or replace procedure check_budget(p_month in varchar2) as
 v_balance number;
begin
 select balance_inr into v_balance from monthly_summary where month_key=p_month;
 if v_balance<0 then
 dbms_output.put_line(p_month||' OVER by INR '||abs(v_balance));
 else
 dbms_output.put_line(p_month||' OK, remaining INR '||v_balance);
 end if;
exception when no_data_found then raise_application_error(-20001,'Unknown month');
end;
/
show errors
begin
 for r in (select month_key from budgets order by month_key) loop
 check_budget(r.month_key);
 end loop;
end;
/
select * from monthly_summary order by month_key;
select * from category_summary order by month_key,net_inr desc;
select count(*) as date_errors from expenses where month_key<>to_char(paid_on,'YYYY-MM');
select count(*) as row_count,sum(amount) as total_inr from expenses;
