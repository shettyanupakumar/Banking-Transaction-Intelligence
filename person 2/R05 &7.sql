
USE Banking_Transaction_System;

-- R05: Repeated Failed Attempts Followed by Success

WITH R05_Detection AS (
    SELECT
        s.transaction_id,
        s.account_id,
        s.transaction_timestamp,
        (
            SELECT COUNT(*)
            FROM Transactions f
            WHERE f.account_id = s.account_id
              AND f.transaction_status = 'Failed'
              AND f.transaction_timestamp < s.transaction_timestamp
              AND f.transaction_timestamp >=
                  DATE_SUB(s.transaction_timestamp, INTERVAL 24 HOUR)
        ) AS failed_count
    FROM Transactions s
    WHERE s.transaction_status = 'Success'
)
SELECT
    transaction_id,
    account_id,
    NULL AS transaction_amount,
    'R05' AS detection_rule,
    'High' AS risk_category,
    CONCAT(
        'Successful transaction after ',
        failed_count,
        ' failed attempts within 24 hours'
    ) AS reason
FROM R05_Detection
WHERE failed_count >= 3;


-- R07: Unusually High Debit Activity

WITH R07_Baseline AS (
    SELECT
        account_id,
        AVG(transaction_amount) AS avg_debit
    FROM Transactions
    WHERE transaction_type = 'Debit'
      AND transaction_status = 'Success'
    GROUP BY account_id
)
SELECT
    t.transaction_id,
    t.account_id,
    t.transaction_amount,
    'R07' AS detection_rule,
    'Medium' AS risk_category,
    CONCAT(
        'Debit exceeds 3x account average (average=',
        ROUND(b.avg_debit, 2),
        ')'
    ) AS reason
FROM Transactions t
JOIN R07_Baseline b
    ON t.account_id = b.account_id
WHERE t.transaction_type = 'Debit'
  AND t.transaction_status = 'Success'
  AND t.transaction_amount > 3 * b.avg_debit;
