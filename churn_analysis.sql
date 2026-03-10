-- ============================================================
-- SaaS Customer Churn & Revenue Analysis - SQL Scripts
-- ============================================================

-- ============================================================
-- 1. OVERALL CHURN RATE
-- ============================================================
SELECT
    COUNT(*) AS total_customers,
    SUM(churned) AS churned_customers,
    ROUND(100.0 * SUM(churned) / COUNT(*), 2) AS churn_rate_pct,
    COUNT(*) - SUM(churned) AS retained_customers,
    ROUND(100.0 * (COUNT(*) - SUM(churned)) / COUNT(*), 2) AS retention_rate_pct
FROM subscriptions;

-- ============================================================
-- 2. CHURN BY PLAN TYPE
-- ============================================================
SELECT
    c.plan_type,
    COUNT(*) AS total_customers,
    SUM(s.churned) AS churned_customers,
    ROUND(100.0 * SUM(s.churned) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(AVG(s.monthly_fee), 2) AS avg_monthly_fee,
    SUM(s.monthly_fee) AS total_mrr,
    SUM(CASE WHEN s.churned = 1 THEN s.monthly_fee ELSE 0 END) AS mrr_lost
FROM customers c
JOIN subscriptions s ON c.customer_id = s.customer_id
GROUP BY c.plan_type
ORDER BY churn_rate_pct DESC;

-- ============================================================
-- 3. CHURN BY REGION
-- ============================================================
SELECT
    c.region,
    COUNT(*) AS total_customers,
    SUM(s.churned) AS churned_customers,
    ROUND(100.0 * SUM(s.churned) / COUNT(*), 2) AS churn_rate_pct,
    SUM(s.monthly_fee) AS total_mrr,
    SUM(CASE WHEN s.churned = 1 THEN s.monthly_fee ELSE 0 END) AS mrr_at_risk
FROM customers c
JOIN subscriptions s ON c.customer_id = s.customer_id
GROUP BY c.region
ORDER BY churn_rate_pct DESC;

-- ============================================================
-- 4. CHURN BY CONTRACT TYPE (Monthly vs Annual)
-- ============================================================
SELECT
    s.contract_type,
    COUNT(*) AS total_customers,
    SUM(s.churned) AS churned_customers,
    ROUND(100.0 * SUM(s.churned) / COUNT(*), 2) AS churn_rate_pct,
    SUM(s.monthly_fee) AS total_mrr,
    ROUND(AVG(s.monthly_fee), 2) AS avg_fee
FROM subscriptions s
GROUP BY s.contract_type
ORDER BY churn_rate_pct DESC;

-- ============================================================
-- 5. MONTHLY RECURRING REVENUE (MRR)
-- ============================================================
SELECT
    c.plan_type,
    s.contract_type,
    COUNT(*) AS active_customers,
    SUM(s.monthly_fee) AS mrr,
    ROUND(100.0 * SUM(s.monthly_fee) / SUM(SUM(s.monthly_fee)) OVER (), 2) AS mrr_share_pct
FROM customers c
JOIN subscriptions s ON c.customer_id = s.customer_id
WHERE s.churned = 0
GROUP BY c.plan_type, s.contract_type
ORDER BY mrr DESC;

-- Total MRR
SELECT
    SUM(CASE WHEN churned = 0 THEN monthly_fee ELSE 0 END) AS current_mrr,
    SUM(CASE WHEN churned = 1 THEN monthly_fee ELSE 0 END) AS revenue_lost_to_churn,
    SUM(monthly_fee) AS total_potential_mrr,
    ROUND(100.0 * SUM(CASE WHEN churned = 1 THEN monthly_fee ELSE 0 END) / SUM(monthly_fee), 2) AS revenue_loss_pct
FROM subscriptions;

-- ============================================================
-- 6. CUSTOMER LIFETIME VALUE (CLV)
-- ============================================================
-- CLV = Avg Monthly Revenue / Churn Rate
-- CLV by acquisition channel
SELECT
    c.acquisition_channel,
    COUNT(*) AS total_customers,
    ROUND(AVG(s.monthly_fee), 2) AS avg_monthly_revenue,
    ROUND(100.0 * SUM(s.churned) / COUNT(*), 2) AS churn_rate_pct,
    -- CLV = (Avg Monthly Revenue / Monthly Churn Rate)
    ROUND(AVG(s.monthly_fee) / NULLIF(SUM(s.churned) * 1.0 / COUNT(*), 0), 2) AS avg_clv,
    -- Total CLV by channel
    ROUND(SUM(s.monthly_fee) / NULLIF(SUM(s.churned) * 1.0 / COUNT(*), 0), 2) AS total_channel_clv
FROM customers c
JOIN subscriptions s ON c.customer_id = s.customer_id
GROUP BY c.acquisition_channel
ORDER BY avg_clv DESC;

-- ============================================================
-- 7. USER ACTIVITY vs CHURN CORRELATION
-- ============================================================
SELECT
    CASE
        WHEN u.login_frequency <= 3  THEN '1. Very Low (1-3)'
        WHEN u.login_frequency <= 7  THEN '2. Low (4-7)'
        WHEN u.login_frequency <= 14 THEN '3. Medium (8-14)'
        WHEN u.login_frequency <= 20 THEN '4. High (15-20)'
        ELSE '5. Very High (21+)'
    END AS login_frequency_bucket,
    COUNT(*) AS total_customers,
    SUM(s.churned) AS churned_customers,
    ROUND(100.0 * SUM(s.churned) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(AVG(u.feature_usage_count), 1) AS avg_feature_usage,
    ROUND(AVG(u.support_tickets), 1) AS avg_support_tickets
FROM usage_metrics u
JOIN subscriptions s ON u.customer_id = s.customer_id
GROUP BY login_frequency_bucket
ORDER BY login_frequency_bucket;

-- ============================================================
-- 8. HIGH-RISK CUSTOMER SEGMENTS (Support Tickets Analysis)
-- ============================================================
SELECT
    CASE
        WHEN u.support_tickets = 0 THEN '0 Tickets'
        WHEN u.support_tickets = 1 THEN '1 Ticket'
        WHEN u.support_tickets <= 3 THEN '2-3 Tickets'
        WHEN u.support_tickets <= 5 THEN '4-5 Tickets'
        ELSE '6+ Tickets (High Risk)'
    END AS support_tier,
    COUNT(*) AS total_customers,
    SUM(s.churned) AS churned,
    ROUND(100.0 * SUM(s.churned) / COUNT(*), 2) AS churn_rate_pct,
    SUM(s.monthly_fee) AS total_mrr,
    SUM(CASE WHEN s.churned = 1 THEN s.monthly_fee ELSE 0 END) AS revenue_at_risk
FROM usage_metrics u
JOIN subscriptions s ON u.customer_id = s.customer_id
GROUP BY support_tier
ORDER BY churn_rate_pct DESC;

-- ============================================================
-- 9. WINDOW FUNCTIONS - RANK SEGMENTS BY REVENUE IMPACT
-- ============================================================
WITH segment_metrics AS (
    SELECT
        c.plan_type,
        c.region,
        COUNT(*) AS customers,
        SUM(s.monthly_fee) AS total_mrr,
        SUM(s.churned) AS churned_count,
        ROUND(100.0 * SUM(s.churned) / COUNT(*), 2) AS churn_rate_pct,
        SUM(CASE WHEN s.churned = 1 THEN s.monthly_fee ELSE 0 END) AS revenue_lost
    FROM customers c
    JOIN subscriptions s ON c.customer_id = s.customer_id
    GROUP BY c.plan_type, c.region
),
ranked AS (
    SELECT
        *,
        RANK() OVER (ORDER BY revenue_lost DESC) AS revenue_impact_rank,
        RANK() OVER (ORDER BY churn_rate_pct DESC) AS churn_risk_rank,
        ROUND(100.0 * total_mrr / SUM(total_mrr) OVER (), 2) AS mrr_share_pct,
        ROUND(100.0 * revenue_lost / SUM(revenue_lost) OVER (), 2) AS lost_rev_share_pct
    FROM segment_metrics
)
SELECT
    plan_type,
    region,
    customers,
    total_mrr,
    churned_count,
    churn_rate_pct,
    revenue_lost,
    revenue_impact_rank,
    churn_risk_rank,
    mrr_share_pct,
    lost_rev_share_pct
FROM ranked
ORDER BY revenue_impact_rank
LIMIT 20;

-- ============================================================
-- 10. CHURN TREND OVER TIME (Monthly Cohort)
-- ============================================================
SELECT
    strftime('%Y-%m', c.signup_date) AS cohort_month,
    COUNT(*) AS cohort_size,
    SUM(s.churned) AS churned,
    ROUND(100.0 * SUM(s.churned) / COUNT(*), 2) AS churn_rate_pct,
    SUM(CASE WHEN s.churned = 0 THEN s.monthly_fee ELSE 0 END) AS active_mrr
FROM customers c
JOIN subscriptions s ON c.customer_id = s.customer_id
GROUP BY cohort_month
ORDER BY cohort_month;

-- ============================================================
-- 11. IDENTIFY LOW-USAGE HIGH-VALUE CUSTOMERS AT RISK
-- ============================================================
SELECT
    c.customer_id,
    c.plan_type,
    c.region,
    s.monthly_fee,
    s.contract_type,
    u.login_frequency,
    u.feature_usage_count,
    u.support_tickets,
    u.last_activity_date,
    CASE
        WHEN u.login_frequency <= 3 AND u.feature_usage_count <= 5 THEN 'Critical Risk'
        WHEN u.login_frequency <= 7 AND u.support_tickets >= 4 THEN 'High Risk'
        WHEN u.login_frequency <= 10 THEN 'Medium Risk'
        ELSE 'Low Risk'
    END AS risk_level,
    -- Risk score (higher = more at risk)
    ROUND(
        (10 - u.login_frequency) * 2.0 +
        (10 - LEAST(u.feature_usage_count, 10)) * 1.5 +
        u.support_tickets * 3.0, 1
    ) AS risk_score
FROM customers c
JOIN subscriptions s ON c.customer_id = s.customer_id
JOIN usage_metrics u ON c.customer_id = u.customer_id
WHERE s.churned = 0
ORDER BY risk_score DESC
LIMIT 50;
